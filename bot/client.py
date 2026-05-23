from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramNetworkError

from bot.config import Settings

logger = logging.getLogger(__name__)


def create_bot(settings: Settings) -> Bot:
    session: AiohttpSession | None = None
    if settings.proxy_url:
        session = AiohttpSession(proxy=settings.proxy_url)
        logger.info("Используется прокси: %s", _mask_proxy(settings.proxy_url))

    return Bot(
        token=settings.bot_token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def _mask_proxy(url: str) -> str:
    """Скрывает пароль в URL прокси для логов."""
    if "@" not in url:
        return url
    scheme, rest = url.split("://", 1)
    creds, host = rest.rsplit("@", 1)
    if ":" in creds:
        user = creds.split(":", 1)[0]
        return f"{scheme}://{user}:***@{host}"
    return f"{scheme}://***@{host}"


async def verify_telegram_connection(bot: Bot) -> None:
    """Проверка связи с Telegram API до запуска polling."""
    try:
        me = await bot.get_me()
        logger.info("Подключение OK. Бот: @%s", me.username)
    except TelegramNetworkError as exc:
        raise ConnectionError(
            "Не удаётся подключиться к api.telegram.org.\n\n"
            "С вашей сети Telegram API недоступен (таймаут / блокировка).\n"
            "Что сделать:\n"
            "  1. Включите VPN, или\n"
            "  2. Укажите прокси в .env:\n"
            "     PROXY_URL=http://127.0.0.1:7890\n"
            "     PROXY_URL=socks5://127.0.0.1:1080\n"
            "     (адрес возьмите из настроек вашего VPN/прокси-клиента)\n\n"
            f"Техническая ошибка: {exc}"
        ) from exc
