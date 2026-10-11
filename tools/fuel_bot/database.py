import aiosqlite
import sqlite3
from datetime import datetime
from config import DB_PATH

async def connect():
    return await aiosqlite.connect(DB_PATH)

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Создание таблиц
        await db.execute("""
        CREATE TABLE IF NOT EXISTS stations (
            id INTEGER PRIMARY KEY,
            name TEXT,
            address TEXT,
            lat REAL,
            lon REAL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station_id INTEGER,
            user_id INTEGER,   -- новая колонка
            fuel_type TEXT,
            price REAL,
            queue INTEGER,
            reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(station_id) REFERENCES stations(id)
        )
        """)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station_id INTEGER,
            user_id INTEGER,   -- тоже можно добавить, но пока необязательно
            rating INTEGER CHECK(rating BETWEEN 1 AND 5),
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(station_id) REFERENCES stations(id)
        )
        """)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            is_verified INTEGER DEFAULT 0,
            verified_at TIMESTAMP,
            city TEXT DEFAULT '',
            fuel_types TEXT DEFAULT '92,95,98,100,diesel',
            last_request TIMESTAMP
        )
        """)
        # Миграции для существующих БД (добавляем колонки, если их нет)
        try:
            await db.execute("ALTER TABLE reports ADD COLUMN user_id INTEGER")
        except sqlite3.OperationalError:
            pass
        try:
            await db.execute("ALTER TABLE reviews ADD COLUMN user_id INTEGER")
        except sqlite3.OperationalError:
            pass
        await db.commit()

# ---------- Основные функции (с учётом user_id) ----------
async def get_last_report(station_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT reported_at FROM reports WHERE station_id = ? ORDER BY reported_at DESC LIMIT 1",
            (station_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else None

async def get_rating(station_id: int) -> float:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT AVG(rating) FROM reviews WHERE station_id = ?",
            (station_id,)
        )
        row = await cursor.fetchone()
        return round(row[0], 1) if row and row[0] is not None else 0.0

async def save_station(data: dict):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT OR REPLACE INTO stations (id, name, address, lat, lon, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (data.get('id'), data.get('name'), data.get('address'),
             data.get('lat'), data.get('lon'))
        )
        await db.commit()

async def add_report(station_id: int, fuel_type: str, price: float, queue: int = 0, user_id: int = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO reports (station_id, user_id, fuel_type, price, queue, reported_at) VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
            (station_id, user_id, fuel_type, price, queue)
        )
        await db.commit()

async def vote(station_id: int, rating: int, comment: str = None, user_id: int = None):
    if not (1 <= rating <= 5):
        raise ValueError("Рейтинг должен быть от 1 до 5")
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO reviews (station_id, user_id, rating, comment, created_at) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)",
            (station_id, user_id, rating, comment)
        )
        await db.commit()

async def get_last_prices(station_id: int) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT fuel_type, price FROM reports
            WHERE station_id = ?
            ORDER BY reported_at DESC
            """,
            (station_id,)
        )
        rows = await cursor.fetchall()
        prices = {}
        for fuel_type, price in rows:
            if fuel_type not in prices:
                prices[fuel_type] = price
        return prices

# ---------- Новая функция: получить отчёты пользователя ----------
async def get_user_reports(user_id: int, limit: int = 20):
    """
    Возвращает список последних отчётов пользователя с названиями станций.
    Каждый отчёт: {station_name, fuel_type, price, queue, reported_at}
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT s.name, r.fuel_type, r.price, r.queue, r.reported_at
            FROM reports r
            JOIN stations s ON r.station_id = s.id
            WHERE r.user_id = ?
            ORDER BY r.reported_at DESC
            LIMIT ?
            """,
            (user_id, limit)
        )
        rows = await cursor.fetchall()
        reports = []
        for row in rows:
            reports.append({
                "station_name": row[0],
                "fuel_type": row[1],
                "price": row[2],
                "queue": row[3],
                "reported_at": row[4]
            })
        return reports

# ---------- Верификация ----------
async def is_user_verified(user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT is_verified FROM users WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        return row is not None and row[0] == 1

async def set_user_verified(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO users (user_id, is_verified, verified_at) VALUES (?, 1, CURRENT_TIMESTAMP)",
            (user_id,)
        )
        await db.commit()

# ---------- Настройки пользователя ----------
async def get_user_settings(user_id: int) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT city, fuel_types FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        if row:
            return {"city": row[0] or "", "fuel_types": row[1] or "92,95,98,100,diesel"}
        else:
            await db.execute(
                "INSERT INTO users (user_id, city, fuel_types) VALUES (?, '', '92,95,98,100,diesel')",
                (user_id,)
            )
            await db.commit()
            return {"city": "", "fuel_types": "92,95,98,100,diesel"}

async def update_user_settings(user_id: int, city: str = None, fuel_types: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        if city is not None and fuel_types is not None:
            await db.execute(
                "UPDATE users SET city = ?, fuel_types = ? WHERE user_id = ?",
                (city, fuel_types, user_id)
            )
        elif city is not None:
            await db.execute(
                "UPDATE users SET city = ? WHERE user_id = ?",
                (city, user_id)
            )
        elif fuel_types is not None:
            await db.execute(
                "UPDATE users SET fuel_types = ? WHERE user_id = ?",
                (fuel_types, user_id)
            )
        await db.commit()

# ---------- Антиспам ----------
async def update_last_request(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET last_request = CURRENT_TIMESTAMP WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()

async def can_make_request(user_id: int, cooldown_seconds: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT last_request FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        if not row or row[0] is None:
            return True
        try:
            last = datetime.fromisoformat(row[0])
        except (ValueError, TypeError):
            return True
        now = datetime.now()
        return (now - last).total_seconds() >= cooldown_seconds
