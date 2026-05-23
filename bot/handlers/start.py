from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.database import Database, UserStatus
from bot.states import GoalSetup

router = Router()


@router.message(CommandStart())
@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext, db: Database) -> None:
    if message.from_user is None:
        return

    user_id = message.from_user.id
    existing = await db.get_user(user_id)

    if existing and existing.status == UserStatus.ACTIVE:
        await message.answer(
            "У тебя уже есть активная цель на 100 дней.\n\n"
            f"🎯 Цель: {existing.goal_text}\n"
            f"✨ Ощущения при достижении: {existing.feelings_text}\n"
            f"📅 Текущий день: {existing.current_day}\n\n"
            "Дождись ежедневного вопроса или ответь на него, если он уже пришёл.\n"
            "Команды: /status — статус, /help — справка"
        )
        return

    if existing and existing.status in (UserStatus.COMPLETED, UserStatus.ABANDONED):
        await db.reset_user(user_id)

    await db.ensure_user(user_id)
    await db.update_user(user_id, status=UserStatus.SETUP_GOAL.value)
    await state.set_state(GoalSetup.waiting_goal)

    await message.answer(
        "👋 Добро пожаловать в «100 дней желаний»!\n\n"
        "Мы вместе пройдём до 100 дней (или до достижения цели), "
        "каждый день фиксируя шаги к мечте.\n\n"
        "📝 **Шаг 1.** Опиши подробно цель, которую хочешь достичь:\n"
        "— что именно ты хочешь получить?\n"
        "— как поймёшь, что цель достигнута?\n"
        "— почему это важно для тебя?",
        parse_mode="Markdown",
    )
