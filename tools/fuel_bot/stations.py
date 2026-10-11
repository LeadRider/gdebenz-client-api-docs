import json

from config import CACHE_TTL
from cache.redis import redis_client


# =====================================
# Ключ Redis
# =====================================

def station_key(lat: float, lon: float) -> str:
    return f"stations:{round(float(lat), 3)}:{round(float(lon), 3)}"


# =====================================
# Получить станции
# =====================================

async def get_cached(lat: float, lon: float):
    try:
        data = await redis_client.get(station_key(lat, lon))

        if not data:
            return None

        if isinstance(data, bytes):
            data = data.decode("utf-8")

        return json.loads(data)

    except Exception:
        return None


# =====================================
# Сохранить станции
# =====================================

async def set_cached(
    lat: float,
    lon: float,
    stations: list[dict],
):
    try:
        await redis_client.setex(
            station_key(lat, lon),
            CACHE_TTL,
            json.dumps(
                stations,
                ensure_ascii=False,
                separators=(",", ":"),
            ),
        )
        return True

    except Exception:
        return False


# =====================================
# Удалить кеш
# =====================================

async def delete_cached(lat: float, lon: float):
    try:
        await redis_client.delete(station_key(lat, lon))
        return True
    except Exception:
        return False


# =====================================
# Проверить наличие кеша
# =====================================

async def exists(lat: float, lon: float) -> bool:
    try:
        return bool(await redis_client.exists(station_key(lat, lon)))
    except Exception:
        return False


# =====================================
# Получить TTL
# =====================================

async def get_ttl(lat: float, lon: float) -> int:
    try:
        return await redis_client.ttl(station_key(lat, lon))
    except Exception:
        return -1


# =====================================
# Обновить TTL
# =====================================

async def refresh(
    lat: float,
    lon: float,
):
    try:
        await redis_client.expire(
            station_key(lat, lon),
            CACHE_TTL,
        )
        return True

    except Exception:
        return False


# =====================================
# Очистить весь кеш станций
# =====================================

async def clear():
    try:
        cursor = 0

        while True:
            cursor, keys = await redis_client.scan(
                cursor=cursor,
                match="stations:*",
                count=100,
            )

            if keys:
                await redis_client.delete(*keys)

            if cursor == 0:
                break

        return True

    except Exception:
        return False