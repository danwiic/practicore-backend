from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/users", tags=["users"])


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None


class UpdateRoleRequest(BaseModel):
    role: str
    organization_id: Optional[str] = None


@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "role": current_user["role"],
        "organization_id": current_user["organization_id"],
    }


@router.patch("/me")
async def update_me(
    body: UpdateProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    updates = {}
    if body.name:
        updates["name"] = body.name

    if not updates:
        raise HTTPException(status_code=400, detail="Nothing to update")

    await db.execute(
        text('UPDATE "user" SET name = :name WHERE id = :id'),
        {"name": updates["name"], "id": current_user["id"]},
    )
    await db.commit()
    return {"message": "Profile updated"}


@router.get("/{user_id}")
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["platform_admin", "school_admin", "company_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    row = await db.execute(
        text('SELECT * FROM "user" WHERE id = :id'),
        {"id": user_id},
    )
    user = row.mappings().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}/role")
async def update_user_role(
    user_id: str,
    body: UpdateRoleRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["platform_admin", "school_admin", "company_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    await db.execute(
        text(
            'UPDATE "user" SET role = :role, organization_id = :org_id WHERE id = :id'
        ),
        {"role": body.role, "org_id": body.organization_id, "id": user_id},
    )
    await db.commit()
    return {"message": "Role updated"}
