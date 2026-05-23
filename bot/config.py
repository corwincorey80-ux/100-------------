import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str
    timezone: str
    daily_hour: int
    daily_minute: int
    proxy_url: str | None
    ai_provider: str | None
    openai_api_key: str | None
    openai_model: str

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("BOT_TOKEN", "").strip()
        if not token:
            raise ValueError(
                "BOT_TOKEN не задан. Скопируйте .env.example в .env и укажите токен бота."
            )
        proxy = os.getenv("PROXY_URL", "").strip() or None

        return cls(
            bot_token=token,
            timezone=os.getenv("TIMEZONE", "Europe/Moscow"),
            daily_hour=int(os.getenv("DAILY_HOUR", "9")),
            daily_minute=int(os.getenv("DAILY_MINUTE", "0")),
            proxy_url=proxy,
            ai_provider=os.getenv("AI_PROVIDER") or None,
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        )
