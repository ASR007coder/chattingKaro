
import os

from redis.asyncio import Redis


REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0",
)

redis_client = Redis.from_url(
    REDIS_URL,
    decode_responses=True,
)


async def check_redis_connection() -> bool:
    """Check whether Redis is reachable."""
    return await redis_client.ping()


async def close_redis_connection() -> None:
    """Close Redis connections gracefully."""
    await redis_client.aclose()
