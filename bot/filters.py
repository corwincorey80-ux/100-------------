from aiogram.filters import BaseFilter
from aiogram.types import Message

from bot.database import Database, UserStatus


class AwaitingDailyAnswerFilter(BaseFilter):
    async def __call__(self, message: Message, db: Database) -> bool:
        if message.from_user is None:
            return False
        user = await db.get_user(message.from_user.id)
        if user is None:
            return False
        return user.status == UserStatus.ACTIVE and user.awaiting_answer
