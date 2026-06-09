from fastapi import Request, HTTPException
from src.core.redis import check_rate_limit


async def rate_limit(max_requests: int = 60, window_seconds: int = 60):
    async def limiter(request: Request):
        user = getattr(request.state, "user", None)
        user_id = user["id"] if user else request.client.host
        key = f"{request.url.path}:{user_id}"
        allowed, count = await check_rate_limit(key, max_requests, window_seconds)
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
            )
        return count

    return limiter
