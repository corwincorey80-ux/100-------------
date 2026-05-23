from __future__ import annotations

import os
import aiosqlite
from dataclasses import dataclass
from datetime import date
from enum import Enum
from pathlib import Path


def _data_dir() -> Path:
    """Локально — папка data в проекте; на Amvera — постоянное хранилище /data."""
    if env_dir := os.getenv("DATA_DIR"):
        return Path(env_dir)
    amvera_storage = Path("/data")
    if amvera_storage.is_dir():
        return amvera_storage
    return Path(__file__).resolve().parent.parent / "data"


DB_PATH = _data_dir() / "bot.db"


class UserStatus(str, Enum):
    SETUP_GOAL = "setup_goal"
    SETUP_FEELINGS = "setup_feelings"
    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


@dataclass
class UserRecord:
    user_id: int
    status: UserStatus
    goal_text: str | None
    feelings_text: str | None
    current_day: int
    started_at: str | None
    last_question_date: str | None
    awaiting_answer: bool


class Database:
    def __init__(self, path: Path = DB_PATH) -> None:
        self.path = path

    async def connect(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    status TEXT NOT NULL DEFAULT 'setup_goal',
                    goal_text TEXT,
                    feelings_text TEXT,
                    current_day INTEGER NOT NULL DEFAULT 0,
                    started_at TEXT,
                    last_question_date TEXT,
                    awaiting_answer INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            await db.commit()

    async def get_user(self, user_id: int) -> UserRecord | None:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            )
            row = await cursor.fetchone()
            if row is None:
                return None
            return _row_to_record(row)

    async def ensure_user(self, user_id: int) -> UserRecord:
        user = await self.get_user(user_id)
        if user is not None:
            return user
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, status, awaiting_answer)
                VALUES (?, ?, 0)
                """,
                (user_id, UserStatus.SETUP_GOAL.value),
            )
            await db.commit()
        return (await self.get_user(user_id))  # type: ignore[return-value]

    async def update_user(self, user_id: int, **fields: object) -> None:
        if not fields:
            return
        columns = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [user_id]
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                f"UPDATE users SET {columns} WHERE user_id = ?",
                values,
            )
            await db.commit()

    async def reset_user(self, user_id: int) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            await db.commit()

    async def get_active_users(self) -> list[UserRecord]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT * FROM users
                WHERE status = ?
                """,
                (UserStatus.ACTIVE.value,),
            )
            rows = await cursor.fetchall()
            return [_row_to_record(r) for r in rows]


def _row_to_record(row: aiosqlite.Row) -> UserRecord:
    return UserRecord(
        user_id=row["user_id"],
        status=UserStatus(row["status"]),
        goal_text=row["goal_text"],
        feelings_text=row["feelings_text"],
        current_day=row["current_day"],
        started_at=row["started_at"],
        last_question_date=row["last_question_date"],
        awaiting_answer=bool(row["awaiting_answer"]),
    )


def today_iso() -> str:
    return date.today().isoformat()
