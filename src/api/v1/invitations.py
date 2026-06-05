from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.system import Invitation
from src.models.membership import Membership
from pydantic import BaseModel
from datetime import datetime, timezone, timedelta
import uuid
import secrets

router = APIRouter(prefix="/invitations", tags=["invitations"])


class CreateInvitationRequest(BaseModel):
    organization_id: uuid.UUID
    email: str
    role: str


@router.post("/")
async def create_invitation(
    body: CreateInvitationRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    token = secrets.token_urlsafe(32)
    invitation = Invitation(
        id=uuid.uuid4(),
        organization_id=body.organization_id,
        invited_by=current_user["id"],
        email=body.email,
        role=body.role,
        token=token,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )
    db.add(invitation)
    await db.commit()
    await db.refresh(invitation)
    return invitation


@router.get("/")
async def get_invitations(
    organization_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Invitation).where(Invitation.organization_id == organization_id)
    )
    return result.scalars().all()


@router.post("/accept")
async def accept_invitation(
    token: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(Invitation).where(Invitation.token == token))
    invitation = result.scalar_one_or_none()
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    if invitation.accepted_at:
        raise HTTPException(status_code=400, detail="Invitation already accepted")
    if invitation.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invitation expired")

    # add to org members
    existing = await db.execute(
        select(Membership).where(
            Membership.organization_id == invitation.organization_id,
            Membership.user_id == current_user["id"],
        )
    )
    if not existing.scalar_one_or_none():
        member = Membership(
            id=uuid.uuid4(),
            organization_id=invitation.organization_id,
            user_id=current_user["id"],
            role=invitation.role,
        )
        db.add(member)

    invitation.accepted_at = datetime.now(timezone.utc)
    await db.commit()
    return {"detail": "Invitation accepted"}


@router.delete("/{invitation_id}")
async def revoke_invitation(
    invitation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(Invitation).where(Invitation.id == invitation_id))
    invitation = result.scalar_one_or_none()
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    if invitation.accepted_at:
        raise HTTPException(
            status_code=400, detail="Cannot revoke an accepted invitation"
        )
    await db.delete(invitation)
    await db.commit()
    return {"detail": "Invitation revoked"}
