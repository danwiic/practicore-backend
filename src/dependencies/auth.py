from fastapi import Depends, HTTPException, Cookie, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from datetime import datetime, timezone
from src.core.config import settings
from src.core.database import get_db


async def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key


async def get_current_user(
    session_token: str = Cookie(None, alias="better-auth.session_token"),
    db: AsyncSession = Depends(get_db),
):
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = session_token.split(".")[0] if "." in session_token else session_token

    row = await db.execute(
        text("""
            SELECT u.* FROM "user" u
            JOIN session s ON s."userId" = u.id
            WHERE s.token = :token
            AND s."expiresAt" > :now
        """),
        {"token": token, "now": datetime.now(timezone.utc)},
    )
    user = row.mappings().first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    return user


async def require_role(*roles: str):
    async def role_checker(current_user=Depends(get_current_user)):
        if current_user["role"] not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user

    return role_checker
