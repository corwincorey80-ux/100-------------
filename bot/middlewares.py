from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from bot.database import Database
from bot.services.ai_provider import AIAdvisor


class InjectMiddleware(BaseMiddleware):
    def __init__(self, db: Database, advisor: AIAdvisor) -> None:
        self.db = db
        self.advisor = advisor

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["db"] = self.db
        data["advisor"] = self.advisor
        return await handler(event, data)
