from __future__ import annotations

import aiosqlite
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("data/lexpilot.db")


async def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL,
                document_id INTEGER NOT NULL,
                page INTEGER,
                chunk_index INTEGER NOT NULL,
                text TEXT NOT NULL,
                FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE,
                FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER NOT NULL,
                case_id INTEGER,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        await db.commit()


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


async def create_case(user_id: int, name: str) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO cases (telegram_user_id, name, created_at) VALUES (?, ?, ?)",
            (user_id, name, now()),
        )
        await db.commit()
        return int(cur.lastrowid)


async def list_cases(user_id: int) -> list[tuple[int, str]]:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, name FROM cases WHERE telegram_user_id=? ORDER BY id DESC",
            (user_id,),
        )
        return await cur.fetchall()


async def get_case(user_id: int, case_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, name FROM cases WHERE id=? AND telegram_user_id=?",
            (case_id, user_id),
        )
        return await cur.fetchone()


async def add_document(case_id: int, name: str) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO documents (case_id, name, created_at) VALUES (?, ?, ?)",
            (case_id, name, now()),
        )
        await db.commit()
        return int(cur.lastrowid)


async def add_chunks(case_id: int, document_id: int, chunks: list[tuple[int | None, int, str]]):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executemany(
            """
            INSERT INTO chunks (case_id, document_id, page, chunk_index, text)
            VALUES (?, ?, ?, ?, ?)
            """,
            [(case_id, document_id, page, idx, text) for page, idx, text in chunks],
        )
        await db.commit()


async def get_chunks(case_id: int) -> list[tuple[int, str, int | None, int, str]]:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """
            SELECT c.id, d.name, c.page, c.chunk_index, c.text
            FROM chunks c
            JOIN documents d ON d.id=c.document_id
            WHERE c.case_id=?
            ORDER BY c.id
            """,
            (case_id,),
        )
        return await cur.fetchall()


async def add_message(user_id: int, case_id: int | None, role: str, content: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO messages (telegram_user_id, case_id, role, content, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, case_id, role, content, now()),
        )
        await db.commit()


async def recent_messages(user_id: int, case_id: int | None, limit: int = 8):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """
            SELECT role, content
            FROM messages
            WHERE telegram_user_id=? AND case_id IS ?
            ORDER BY id DESC LIMIT ?
            """,
            (user_id, case_id, limit),
        )
        rows = await cur.fetchall()
        return list(reversed(rows))
