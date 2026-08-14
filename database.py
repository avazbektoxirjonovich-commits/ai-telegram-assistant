import aiosqlite
from datetime import datetime
from typing import Optional, List, Dict
from config import DB_PATH
from logger import log

class Database:
    def __init__(self):
        self.db_path = str(DB_PATH)

    async def init(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT,
                    last_name TEXT, language TEXT DEFAULT 'uz',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    last_seen TEXT DEFAULT CURRENT_TIMESTAMP)""")
            await db.execute("""CREATE TABLE IF NOT EXISTS user_memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    key TEXT, value TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id),
                    UNIQUE(user_id, key))""")
            await db.execute("""CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    role TEXT, message TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id))""")
            await db.execute("""CREATE TABLE IF NOT EXISTS plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    date TEXT, time TEXT, title TEXT, is_done INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id))""")
            await db.execute("""CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                    remind_at TEXT, text TEXT, is_sent INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id))""")
            await db.execute("""CREATE TABLE IF NOT EXISTS rate_limits (
                    user_id INTEGER PRIMARY KEY, count INTEGER DEFAULT 0,
                    window_start TEXT DEFAULT CURRENT_TIMESTAMP)""")
            await db.commit()
            log.info("✅ Database jadvallar tayyor")

    async def get_or_create_user(self, user_id: int, username: str = "", first_name: str = "", last_name: str = "") -> Dict:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                user = await cursor.fetchone()
            if user:
                await db.execute("UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = ?", (user_id,))
                await db.commit()
                return dict(user)
            else:
                await db.execute("INSERT INTO users (user_id, username, first_name, last_name) VALUES (?, ?, ?, ?)",
                    (user_id, username or "", first_name or "", last_name or ""))
                await db.commit()
                return {"user_id": user_id, "username": username, "first_name": first_name, "last_name": last_name}

    async def set_memory(self, user_id: int, key: str, value: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""INSERT INTO user_memory (user_id, key, value, updated_at)
                   VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                   ON CONFLICT(user_id, key) DO UPDATE SET
                   value = excluded.value, updated_at = CURRENT_TIMESTAMP""",
                (user_id, key, value))
            await db.commit()

    async def get_memory(self, user_id: int, key: str) -> Optional[str]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT value FROM user_memory WHERE user_id = ? AND key = ?", (user_id, key)) as cursor:
                row = await cursor.fetchone()
                return row[0] if row else None

    async def get_all_memory(self, user_id: int) -> Dict[str, str]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT key, value FROM user_memory WHERE user_id = ?", (user_id,)) as cursor:
                rows = await cursor.fetchall()
                return {row[0]: row[1] for row in rows}

    async def add_message(self, user_id: int, role: str, message: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("INSERT INTO chat_history (user_id, role, message) VALUES (?, ?, ?)", (user_id, role, message))
            await db.commit()

    async def get_recent_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT role, message FROM chat_history WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                (user_id, limit)) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in reversed(rows)]

    async def add_plan(self, user_id: int, date: str, time: str, title: str) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("INSERT INTO plans (user_id, date, time, title) VALUES (?, ?, ?, ?)", (user_id, date, time, title))
            await db.commit()
            return cursor.lastrowid

    async def get_plans(self, user_id: int, date: str) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM plans WHERE user_id = ? AND date = ? ORDER BY time ASC", (user_id, date)) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]

    async def mark_plan_done(self, plan_id: int, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE plans SET is_done = 1 WHERE id = ? AND user_id = ?", (plan_id, user_id))
            await db.commit()
            return True

    async def delete_plan(self, plan_id: int, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM plans WHERE id = ? AND user_id = ?", (plan_id, user_id))
            await db.commit()
            return True

    async def add_reminder(self, user_id: int, remind_at: str, text: str) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("INSERT INTO reminders (user_id, remind_at, text) VALUES (?, ?, ?)", (user_id, remind_at, text))
            await db.commit()
            return cursor.lastrowid

    async def get_pending_reminders(self) -> List[Dict]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            async with db.execute("SELECT * FROM reminders WHERE is_sent = 0 AND remind_at <= ?", (now,)) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]

    async def mark_reminder_sent(self, reminder_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE reminders SET is_sent = 1 WHERE id = ?", (reminder_id,))
            await db.commit()

    async def check_rate_limit(self, user_id: int, max_per_minute: int = 30) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            now = datetime.now()
            now_str = now.strftime("%Y-%m-%d %H:%M:%S")
            async with db.execute("SELECT count, window_start FROM rate_limits WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
            if not row:
                await db.execute("INSERT INTO rate_limits (user_id, count, window_start) VALUES (?, 1, ?)", (user_id, now_str))
                await db.commit()
                return True
            count, window_start = row
            window_dt = datetime.strptime(window_start, "%Y-%m-%d %H:%M:%S")
            diff_seconds = (now - window_dt).total_seconds()
            if diff_seconds > 60:
                await db.execute("UPDATE rate_limits SET count = 1, window_start = ? WHERE user_id = ?", (now_str, user_id))
                await db.commit()
                return True
            elif count < max_per_minute:
                await db.execute("UPDATE rate_limits SET count = count + 1 WHERE user_id = ?", (user_id,))
                await db.commit()
                return True
            else:
                return False

db = Database()