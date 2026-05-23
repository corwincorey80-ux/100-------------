from aiogram import F, Router
from aiogram.types import Message

from bot.database import Database
from bot.filters import AwaitingDailyAnswerFilter
from bot.keyboards import goal_action_keyboard
from bot.services.ai_provider import AIAdvisor
from bot.services.daily import process_daily_answer

router = Router()


@router.message(F.text, AwaitingDailyAnswerFilter())
async def handle_daily_answer(
    message: Message,
    db: Database,
    advisor: AIAdvisor,
) -> None:
    if message.from_user is None or not message.text:
        return

    user = await db.get_user(message.from_user.id)
    if user is None:
        return

    reply, show_buttons = await process_daily_answer(
        db, advisor, user, message.text.strip()
    )
    markup = goal_action_keyboard() if show_buttons else None
    await message.answer(reply, reply_markup=markup)
