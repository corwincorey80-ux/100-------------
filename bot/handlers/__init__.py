from aiogram import Router

from bot.handlers.callbacks import router as callbacks_router
from bot.handlers.setup import router as setup_router
from bot.handlers.start import router as start_router
from bot.handlers.daily_answer import router as daily_router


def get_root_router() -> Router:
    root = Router()
    root.include_router(start_router)
    root.include_router(setup_router)
    root.include_router(daily_router)
    root.include_router(callbacks_router)
    return root
