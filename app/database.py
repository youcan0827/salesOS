import aiosqlite
from datetime import datetime, timezone
from typing import Optional

DB_PATH = "salesos.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS days (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT UNIQUE,
                work_json TEXT,
                review_json TEXT,
                ai_output_json TEXT,
                created_at TEXT,
                updated_at TEXT
            )
        """)
        await db.commit()

async def get_day(date: str) -> Optional[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM days WHERE date = ?", (date,)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

async def upsert_day(date: str, work_json: str, review_json: str):
    now = datetime.now(timezone.utc).isoformat()
    existing = await get_day(date)
    async with aiosqlite.connect(DB_PATH) as db:
        if existing:
            await db.execute(
                "UPDATE days SET work_json=?, review_json=?, updated_at=? WHERE date=?",
                (work_json, review_json, now, date)
            )
        else:
            await db.execute(
                "INSERT INTO days (date, work_json, review_json, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (date, work_json, review_json, now, now)
            )
        await db.commit()

async def update_ai_output(date: str, ai_output_json: str):
    now = datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE days SET ai_output_json=?, updated_at=? WHERE date=?",
            (ai_output_json, now, date)
        )
        await db.commit()

async def list_days() -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM days ORDER BY date DESC") as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]
