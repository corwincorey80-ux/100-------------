import asyncio
import logging
import sys

from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from bot.client import create_bot, verify_telegram_connection
from bot.config import Settings
from bot.database import Database
from bot.handlers import get_root_router
from bot.middlewares import InjectMiddleware
from bot.services.ai_provider import create_advisor
from bot.services.scheduler import setup_scheduler


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )

    settings = Settings.from_env()
    db = Database()
    await db.connect()

    advisor = create_advisor(settings)
    bot = create_bot(settings)

    try:
        await verify_telegram_connection(bot)
    except ConnectionError as exc:
        logging.error("%s", exc)
        await bot.session.close()
        sys.exit(1)

    dp = Dispatcher(storage=MemoryStorage())
    dp.update.middleware(InjectMiddleware(db, advisor))
    dp.include_router(get_root_router())

    scheduler = setup_scheduler(bot, db, settings)
    scheduler.start()

    logging.info(
        "Бот запущен. Ежедневные вопросы в %02d:%02d (%s)",
        settings.daily_hour,
        settings.daily_minute,
        settings.timezone,
    )

    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
