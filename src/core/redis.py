import json
import redis.asyncio as aioredis
from src.core.config import settings

redis_client = aioredis.from_url(
    settings.REDIS_URL,
    encoding="utf-8",
    decode_responses=True,
    socket_keepalive=True,
    socket_connect_timeout=5,
    retry_on_timeout=True,
)

SESSION_PREFIX = "session:"
RATE_LIMIT_PREFIX = "ratelimit:"


async def get_redis() -> aioredis.Redis:
    return redis_client


async def close_redis():
    await redis_client.close()


async def cache_session(session_token: str, user_data: dict, ttl: int) -> None:
    key = f"{SESSION_PREFIX}{session_token}"
    await redis_client.setex(key, ttl, json.dumps(user_data, default=str))


async def get_cached_session(session_token: str) -> dict | None:
    key = f"{SESSION_PREFIX}{session_token}"
    raw = await redis_client.get(key)
    if raw is None:
        return None
    return json.loads(raw)


async def delete_cached_session(session_token: str) -> None:
    key = f"{SESSION_PREFIX}{session_token}"
    await redis_client.delete(key)


async def check_rate_limit(
    key: str, max_requests: int, window_seconds: int
) -> tuple[bool, int]:
    redis_key = f"{RATE_LIMIT_PREFIX}{key}"
    now = int((await redis_client.time())[0])
    window_start = now - window_seconds

    pipe = redis_client.pipeline()
    pipe.zremrangebyscore(redis_key, 0, window_start)
    pipe.zcard(redis_key)
    results = await pipe.execute()
    count = results[1]

    if count >= max_requests:
        return False, count

    pipe = redis_client.pipeline()
    pipe.zadd(redis_key, {str(now): now})
    pipe.expire(redis_key, window_seconds)
    await pipe.execute()
    return True, count + 1
