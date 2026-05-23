"""
Заготовка для подключения ИИ-советника.

Когда будете готовы:
1. Укажите AI_PROVIDER=openai в .env
2. Задайте OPENAI_API_KEY
3. Реализуйте вызов в OpenAIAdvisor (или добавьте другой провайдер)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from bot.config import Settings


@dataclass
class GoalContext:
    goal_text: str
    feelings_text: str
    current_day: int
    today_answer: str | None = None


class AIAdvisor(ABC):
    @abstractmethod
    async def get_daily_motivation(self, context: GoalContext) -> str | None:
        """Короткая мотивация / совет на день. None — не использовать ИИ."""

    @abstractmethod
    async def get_response_to_answer(
        self, context: GoalContext, user_answer: str, is_positive: bool
    ) -> str | None:
        """Персональный ответ на отчёт пользователя. None — стандартные фразы."""


class StubAdvisor(AIAdvisor):
    async def get_daily_motivation(self, context: GoalContext) -> str | None:
        return None

    async def get_response_to_answer(
        self, context: GoalContext, user_answer: str, is_positive: bool
    ) -> str | None:
        return None


class OpenAIAdvisor(AIAdvisor):
    """Пример реализации — подключите openai SDK при необходимости."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def get_daily_motivation(self, context: GoalContext) -> str | None:
        # TODO: вызов OpenAI API
        return None

    async def get_response_to_answer(
        self, context: GoalContext, user_answer: str, is_positive: bool
    ) -> str | None:
        # TODO: вызов OpenAI API
        return None


def create_advisor(settings: Settings) -> AIAdvisor:
    if settings.ai_provider == "openai" and settings.openai_api_key:
        return OpenAIAdvisor(settings)
    return StubAdvisor()
