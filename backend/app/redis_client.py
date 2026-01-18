import redis.asyncio as redis
from .config import get_settings

settings = get_settings()

redis_pool = redis.ConnectionPool.from_url(settings.redis_url)


async def get_redis():
    client = redis.Redis(connection_pool=redis_pool)
    try:
        yield client
    finally:
        await client.close()
