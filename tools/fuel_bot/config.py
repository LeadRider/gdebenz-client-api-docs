import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN не найден в .env")

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_PATH = os.getenv("DATABASE_PATH", str(DATA_DIR / "fuel.db"))
DB_PATH = DATABASE_PATH

REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD") or None

OVERPASS_URL = os.getenv("OVERPASS_URL", "https://maps.mail.ru/osm/tools/overpass/api/interpreter")
SEARCH_RADIUS = int(os.getenv("SEARCH_RADIUS", 5000))
ROUTE_RADIUS_KM = float(os.getenv("ROUTE_RADIUS_KM", 5))
CACHE_TTL = int(os.getenv("CACHE_TTL", 300))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 20))

REQUEST_COOLDOWN_SECONDS = int(os.getenv("REQUEST_COOLDOWN_SECONDS", 3))

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8"
}

FUELPRICE_URL = "https://fuelprice.ru"
FUELPRICE_SITEMAP = f"{FUELPRICE_URL}/sitemap.xml"
BENZIN_URL = "https://benzin-price.ru"
OPENVAN_URL = "https://openvan.camp/fuel/prices"

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

EMOJI_OPEN = "🟢"
EMOJI_CLOSE = "🔴"
EMOJI_UNKNOWN = "⚪️"
EMOJI_FUEL = "⛽️"
EMOJI_QUEUE = "🚗"
EMOJI_LOCATION = "📍"
EMOJI_STAR = "⭐️"

QUEUE_TEXT = {0: "Нет", 1: "Маленькая", 2: "Средняя", 3: "Большая"}

FUELS = {
    "92": "АИ-92",
    "95": "АИ-95",
    "98": "АИ-98",
    "100": "АИ-100",
    "diesel": "ДТ",
}

CURRENCY = "₽"
MAX_STATIONS = int(os.getenv("MAX_STATIONS", 10))
PRICE_UPDATE_INTERVAL = int(os.getenv("PRICE_UPDATE_INTERVAL", 3600))
SITEMAP_UPDATE_INTERVAL = int(os.getenv("SITEMAP_UPDATE_INTERVAL", 86400))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
