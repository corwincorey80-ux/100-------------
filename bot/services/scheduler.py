from __future__ import annotations

import logging
from zoneinfo import ZoneInfo

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from bot.config import Settings
from bot.database import Database, UserStatus, today_iso
from bot.responses import MAX_DAYS
from bot.services.daily import send_daily_question

logger = logging.getLogger(__name__)


async def _daily_job(bot: Bot, db: Database) -> None:
    today = today_iso()
    users = await db.get_active_users()

    for user in users:
        if user.current_day >= MAX_DAYS:
            continue
        if user.last_question_date == today:
            continue
        if user.awaiting_answer:
            continue

        new_day = user.current_day + 1
        await db.update_user(
            user.user_id,
            current_day=new_day,
            last_question_date=today,
            awaiting_answer=1,
        )
        user.current_day = new_day
        try:
            await send_daily_question(bot, user)
        except Exception:
            logger.exception("Не удалось отправить вопрос user_id=%s", user.user_id)


def setup_scheduler(bot: Bot, db: Database, settings: Settings) -> AsyncIOScheduler:
    tz = ZoneInfo(settings.timezone)
    scheduler = AsyncIOScheduler(timezone=tz)
    scheduler.add_job(
        _daily_job,
        trigger=CronTrigger(
            hour=settings.daily_hour,
            minute=settings.daily_minute,
            timezone=tz,
        ),
        kwargs={"bot": bot, "db": db},
        id="daily_questions",
        replace_existing=True,
    )
    return scheduler
