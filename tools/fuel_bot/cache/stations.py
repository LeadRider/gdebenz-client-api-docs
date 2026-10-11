import json

from cache.redis import redis_client
from config import CACHE_TTL


# ==========================================
# Ключи
# ==========================================

def stations_key(lat: float, lon: float) -> str:
    return f"stations:{round(float(lat), 3)}:{round(float(lon), 3)}"


def price_key(url: str) -> str:
    return f"price:{url}"


# ==========================================
# Кэш списка АЗС
# ==========================================

async def get_cached(lat: float, lon: float):
    try:
        data = await redis_client.get(stations_key(lat, lon))

        if not data:
            return None

        if isinstance(data, bytes):
            data = data.decode("utf-8")

        return json.loads(data)

    except Exception:
        return None


async def set_cached(lat: float, lon: float, stations: list):
    try:
        payload = json.dumps(
            stations,
            ensure_ascii=False,
            separators=(",", ":")
        )

        await redis_client.setex(
            stations_key(lat, lon),
            CACHE_TTL,
            payload
        )

    except Exception:
        pass


async def clear_cached(lat: float, lon: float):
    try:
        await redis_client.delete(stations_key(lat, lon))
    except Exception:
        pass


# ==========================================
# Кэш цен FuelPrice
# ==========================================

async def get_cached_price(url: str):
    try:
        data = await redis_client.get(price_key(url))

        if not data:
            return None

        if isinstance(data, bytes):
            data = data.decode("utf-8")

        return json.loads(data)

    except Exception:
        return None


async def set_cached_price(url: str, prices: dict):
    try:
        payload = json.dumps(
            prices,
            ensure_ascii=False,
            separators=(",", ":")
        )

        await redis_client.setex(
            price_key(url),
            CACHE_TTL,
            payload
        )

    except Exception:
        pass


async def clear_cached_price(url: str):
    try:
        await redis_client.delete(price_key(url))
    except Exception:
        pass
