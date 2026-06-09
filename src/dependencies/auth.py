from fastapi import Depends, HTTPException, Cookie, Header
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from datetime import datetime, timezone
from src.core.config import settings
from src.core.database import get_db
from src.core.redis import get_cached_session, cache_session, delete_cached_session


async def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key


async def get_current_user(
    request: Request,
    session_token: str = Cookie(None, alias="better-auth.session_token"),
    db: AsyncSession = Depends(get_db),
):
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = session_token.split(".")[0] if "." in session_token else session_token

    cached = await get_cached_session(token)
    if cached is not None:
        request.state.user = cached
        return cached

    row = await db.execute(
        text("""
            SELECT u.*, s."expiresAt" FROM "user" u
            JOIN session s ON s."userId" = u.id
            WHERE s.token = :token
            AND s."expiresAt" > :now
        """),
        {"token": token, "now": datetime.now(timezone.utc)},
    )
    user = row.mappings().first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    user_dict = dict(user)
    expires_at = user_dict.pop("expiresAt")
    ttl = max(int((expires_at - datetime.now(timezone.utc)).total_seconds()), 0)
    if ttl > 0:
        await cache_session(token, user_dict, ttl)

    request.state.user = user_dict
    return user_dict


async def require_role(*roles: str):
    async def role_checker(current_user=Depends(get_current_user)):
        if current_user["role"] not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user

    return role_checker
