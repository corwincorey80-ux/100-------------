from __future__ import annotations

import random

from aiogram import Bot

from bot.answer_checker import is_negative_answer
from bot.database import Database, UserRecord, UserStatus, today_iso
from bot.keyboards import goal_action_keyboard
from bot.responses import (
    MAX_DAYS,
    NEGATIVE_REPLIES,
    POSITIVE_REPLIES,
)
from bot.services.ai_provider import AIAdvisor, GoalContext


def build_daily_question(day: int) -> str:
    return (
        f"📅 День {day}\n\n"
        f"Что сегодня сделано для достижения цели?"
    )


async def send_daily_question(bot: Bot, user: UserRecord) -> None:
    text = build_daily_question(user.current_day)
    reply_markup = goal_action_keyboard() if user.current_day >= 5 else None
    await bot.send_message(user.user_id, text, reply_markup=reply_markup)


async def process_daily_answer(
    db: Database,
    advisor: AIAdvisor,
    user: UserRecord,
    answer_text: str,
) -> tuple[str, bool]:
    """Возвращает текст ответа бота и флаг — показывать ли кнопки цели."""
    positive = not is_negative_answer(answer_text)
    context = GoalContext(
        goal_text=user.goal_text or "",
        feelings_text=user.feelings_text or "",
        current_day=user.current_day,
        today_answer=answer_text,
    )

    ai_reply = await advisor.get_response_to_answer(
        context, answer_text, positive
    )
    if ai_reply:
        reply = ai_reply
    else:
        pool = POSITIVE_REPLIES if positive else NEGATIVE_REPLIES
        reply = random.choice(pool)

    await db.update_user(user.user_id, awaiting_answer=0)
    show_buttons = user.current_day >= 5
    return reply, show_buttons
