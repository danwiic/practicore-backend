from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.internship import Internship, InternshipStatus
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

router = APIRouter(prefix="/internships", tags=["internships"])


class CreateInternshipRequest(BaseModel):
    student_id: str
    adviser_id: Optional[str] = None
    supervisor_id: Optional[str] = None
    school_org_id: uuid.UUID
    company_org_id: uuid.UUID
    required_hours: float
    start_date: Optional[datetime] = None
    target_end_date: Optional[datetime] = None


class UpdateInternshipRequest(BaseModel):
    status: Optional[InternshipStatus] = None
    actual_end_date: Optional[datetime] = None
    adviser_id: Optional[str] = None
    supervisor_id: Optional[str] = None


@router.post("/")
async def create_internship(
    body: CreateInternshipRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["platform_admin", "school_admin", "adviser"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    internship = Internship(
        id=uuid.uuid4(),
        student_id=body.student_id,
        adviser_id=body.adviser_id,
        supervisor_id=body.supervisor_id,
        school_org_id=body.school_org_id,
        company_org_id=body.company_org_id,
        required_hours=body.required_hours,
        start_date=body.start_date,
        target_end_date=body.target_end_date,
    )
    db.add(internship)
    await db.commit()
    await db.refresh(internship)
    return internship


@router.get("/")
async def get_internships(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    role = current_user["role"]
    user_id = current_user["id"]

    if role == "platform_admin":
        result = await db.execute(
            select(Internship).where(Internship.deleted_at.is_(None))
        )
    elif role in ["school_admin", "company_admin"]:
        result = await db.execute(
            select(Internship).where(
                Internship.deleted_at.is_(None),
                Internship.school_org_id == current_user["organization_id"]
                if role == "school_admin"
                else Internship.company_org_id == current_user["organization_id"],
            )
        )
    elif role == "adviser":
        result = await db.execute(
            select(Internship).where(
                Internship.deleted_at.is_(None),
                Internship.adviser_id == user_id,
            )
        )
    elif role == "supervisor":
        result = await db.execute(
            select(Internship).where(
                Internship.deleted_at.is_(None),
                Internship.supervisor_id == user_id,
            )
        )
    elif role == "student":
        result = await db.execute(
            select(Internship).where(
                Internship.deleted_at.is_(None),
                Internship.student_id == user_id,
            )
        )
    else:
        raise HTTPException(status_code=403, detail="Not authorized")

    return result.scalars().all()


@router.get("/{internship_id}")
async def get_internship(
    internship_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Internship).where(
            Internship.id == internship_id,
            Internship.deleted_at.is_(None),
        )
    )
    internship = result.scalar_one_or_none()
    if not internship:
        raise HTTPException(status_code=404, detail="Internship not found")

    role = current_user["role"]
    user_id = current_user["id"]

    if role == "platform_admin":
        pass
    elif role == "student" and internship.student_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    elif role == "adviser" and internship.adviser_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    elif role == "supervisor" and internship.supervisor_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return internship


@router.patch("/{internship_id}")
async def update_internship(
    internship_id: uuid.UUID,
    body: UpdateInternshipRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["platform_admin", "school_admin", "adviser"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(
        select(Internship).where(
            Internship.id == internship_id,
            Internship.deleted_at.is_(None),
        )
    )
    internship = result.scalar_one_or_none()
    if not internship:
        raise HTTPException(status_code=404, detail="Internship not found")

    if body.status:
        internship.status = body.status
    if body.actual_end_date:
        internship.actual_end_date = body.actual_end_date
    if body.adviser_id:
        internship.adviser_id = body.adviser_id
    if body.supervisor_id:
        internship.supervisor_id = body.supervisor_id

    await db.commit()
    await db.refresh(internship)
    return internship


@router.delete("/{internship_id}")
async def delete_internship(
    internship_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["platform_admin", "school_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(
        select(Internship).where(
            Internship.id == internship_id,
            Internship.deleted_at.is_(None),
        )
    )
    internship = result.scalar_one_or_none()
    if not internship:
        raise HTTPException(status_code=404, detail="Internship not found")

    internship.deleted_at = datetime.now()
    await db.commit()
    return {"message": "Internship deleted"}
