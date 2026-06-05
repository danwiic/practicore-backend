from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.membership import Membership
from pydantic import BaseModel
from typing import Optional
import uuid

router = APIRouter(prefix="/organizations/{org_id}/members", tags=["members"])


class AddMemberRequest(BaseModel):
    user_id: str
    role: str  # admin | supervisor | student


class UpdateMemberRequest(BaseModel):
    role: str


@router.get("/")
async def get_members(
    org_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Membership).where(Membership.organization_id == org_id)
    )
    return result.scalars().all()


@router.post("/")
async def add_member(
    org_id: uuid.UUID,
    body: AddMemberRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    existing = await db.execute(
        select(Membership).where(
            Membership.organization_id == org_id,
            Membership.user_id == body.user_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User is already a member")
    member = Membership(
        id=uuid.uuid4(),
        organization_id=org_id,
        user_id=body.user_id,
        role=body.role,
    )
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


@router.patch("/{member_id}")
async def update_member(
    org_id: uuid.UUID,
    member_id: uuid.UUID,
    body: UpdateMemberRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Membership).where(
            Membership.id == member_id,
            Membership.organization_id == org_id,
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    member.role = body.role
    await db.commit()
    await db.refresh(member)
    return member


@router.delete("/{member_id}")
async def remove_member(
    org_id: uuid.UUID,
    member_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Membership).where(
            Membership.id == member_id,
            Membership.organization_id == org_id,
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    await db.delete(member)
    await db.commit()
    return {"detail": "Member removed"}
