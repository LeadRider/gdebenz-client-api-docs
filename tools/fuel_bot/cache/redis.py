import redis.asyncio as redis

from config import (
    REDIS_HOST,
    REDIS_PORT,
    REDIS_DB,
    REDIS_PASSWORD,
)

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD,
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5,
    health_check_interval=30,
)

# Проверка подключения
async def ping() -> bool:
    try:
        return await redis_client.ping()
    except Exception:
        return False

# Получить значение
async def get(key: str):
    return await redis_client.get(key)

# Сохранить значение
async def set(key: str, value, ex: int | None = None):
    await redis_client.set(key, value, ex=ex)

# Удалить ключ
async def delete(key: str):
    await redis_client.delete(key)

# Проверить существование
async def exists(key: str) -> bool:
    return bool(await redis_client.exists(key))

# TTL
async def ttl(key: str) -> int:
    return await redis_client.ttl(key)

# Закрыть соединение
async def close():
    await redis_client.aclose()