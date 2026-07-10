from typing import Any, AsyncGenerator
import redis.asyncio as redis
from redis.asyncio import Redis

from config import get_settings

settings = get_settings()

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    decode_responses=True
)


async def get_redis() -> AsyncGenerator[Redis, Any]:
    yield redis_client
