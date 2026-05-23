from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def goal_action_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Цель достигнута!!!",
                    callback_data="goal:achieved",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Отказаться от цели",
                    callback_data="goal:abandon",
                ),
            ],
        ]
    )
