from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.database import Database, UserStatus, today_iso
from bot.responses import MAX_DAYS
from bot.services.daily import send_daily_question
from bot.states import GoalSetup

router = Router()

MIN_GOAL_LENGTH = 10
MIN_FEELINGS_LENGTH = 10


@router.message(GoalSetup.waiting_goal, F.text)
async def receive_goal(message: Message, state: FSMContext, db: Database) -> None:
    if message.from_user is None or not message.text:
        return

    text = message.text.strip()
    if len(text) < MIN_GOAL_LENGTH:
        await message.answer(
            "Опиши цель чуть подробнее (хотя бы пару предложений), "
            "чтобы бот мог тебя поддерживать."
        )
        return

    await db.update_user(
        message.from_user.id,
        goal_text=text,
        status=UserStatus.SETUP_FEELINGS.value,
    )
    await state.set_state(GoalSetup.waiting_feelings)

    await message.answer(
        "📝 **Шаг 2.** Какие ощущения ты хочешь испытать, когда цель будет достигнута?\n\n"
        "Опиши эмоции, состояние тела, мысли — всё, что представляешь в момент победы.",
        parse_mode="Markdown",
    )


@router.message(GoalSetup.waiting_feelings, F.text)
async def receive_feelings(
    message: Message, state: FSMContext, db: Database
) -> None:
    if message.from_user is None or not message.text:
        return

    text = message.text.strip()
    if len(text) < MIN_FEELINGS_LENGTH:
        await message.answer(
            "Расскажи об ощущениях чуть подробнее — это поможет удерживать мотивацию."
        )
        return

    user_id = message.from_user.id
    today = today_iso()

    await db.update_user(
        user_id,
        feelings_text=text,
        status=UserStatus.ACTIVE.value,
        current_day=1,
        started_at=today,
        last_question_date=today,
        awaiting_answer=1,
    )
    await state.clear()

    user = await db.get_user(user_id)
    if user is None:
        return

    await message.answer(
        "✅ Цель сохранена! Начинаем путь на **100 дней**.\n\n"
        f"🎯 Твоя цель:\n{user.goal_text}\n\n"
        f"✨ Ощущения при достижении:\n{user.feelings_text}\n\n"
        f"Каждый день в заданное время (см. настройки бота) я буду спрашивать о прогрессе. "
        f"Сегодня — **день 1**. Вот первый вопрос:",
        parse_mode="Markdown",
    )
    await send_daily_question(message.bot, user)  # type: ignore[arg-type]


@router.message(Command("status"))
async def cmd_status(message: Message, db: Database) -> None:
    if message.from_user is None:
        return

    user = await db.get_user(message.from_user.id)
    if user is None or user.status not in (
        UserStatus.ACTIVE,
        UserStatus.SETUP_GOAL,
        UserStatus.SETUP_FEELINGS,
    ):
        await message.answer("Сначала запусти бота: /start")
        return

    if user.status != UserStatus.ACTIVE:
        await message.answer("Цель ещё настраивается. Продолжи ответы после /start")
        return

    await message.answer(
        f"📊 Статус\n\n"
        f"День: {user.current_day} из {MAX_DAYS}\n"
        f"Ожидается ответ сегодня: {'да' if user.awaiting_answer else 'нет'}\n\n"
        f"🎯 {user.goal_text}\n\n"
        f"✨ {user.feelings_text}"
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "🤖 **100 дней желаний**\n\n"
        "/start — описать новую цель\n"
        "/status — текущий день и цель\n"
        "/help — эта справка\n\n"
        "Каждый день бот спрашивает: что сделано для цели?\n"
        "Отвечай честно. С 5-го дня появятся кнопки «Цель достигнута» и «Отказаться от цели».",
        parse_mode="Markdown",
    )
