from aiogram import F, Router
from aiogram.types import CallbackQuery

from bot.database import Database, UserStatus
from bot.responses import GOAL_ACHIEVED_MESSAGE, GOAL_ABANDONED_MESSAGE

router = Router()


@router.callback_query(F.data == "goal:achieved")
async def on_goal_achieved(callback: CallbackQuery, db: Database) -> None:
    if callback.from_user is None:
        return

    user = await db.get_user(callback.from_user.id)
    if user is None or user.status != UserStatus.ACTIVE:
        await callback.answer("Нет активной цели", show_alert=True)
        return

    await db.update_user(
        callback.from_user.id,
        status=UserStatus.COMPLETED.value,
        awaiting_answer=0,
    )
    await callback.message.edit_reply_markup(reply_markup=None)  # type: ignore[union-attr]
    await callback.message.answer(GOAL_ACHIEVED_MESSAGE)  # type: ignore[union-attr]
    await callback.answer("Поздравляю!")


@router.callback_query(F.data == "goal:abandon")
async def on_goal_abandon(callback: CallbackQuery, db: Database) -> None:
    if callback.from_user is None:
        return

    user = await db.get_user(callback.from_user.id)
    if user is None or user.status != UserStatus.ACTIVE:
        await callback.answer("Нет активной цели", show_alert=True)
        return

    await db.update_user(
        callback.from_user.id,
        status=UserStatus.ABANDONED.value,
        awaiting_answer=0,
    )
    await callback.message.edit_reply_markup(reply_markup=None)  # type: ignore[union-attr]
    await callback.message.answer(GOAL_ABANDONED_MESSAGE)  # type: ignore[union-attr]
    await callback.answer()
