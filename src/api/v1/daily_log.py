from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.log import DailyLog, LogStatus
from src.models.internship import Internship
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date, time
import uuid

router = APIRouter(prefix="/daily-logs", tags=["daily-logs"])


class CreateLogRequest(BaseModel):
    internship_id: uuid.UUID
    log_date: date
    time_in: Optional[time] = None
    time_out: Optional[time] = None
    hours_rendered: float
    description: Optional[str] = None


class UpdateLogRequest(BaseModel):
    description: Optional[str] = None
    hours_rendered: Optional[float] = None


class ReviewLogRequest(BaseModel):
    status: LogStatus
    rejection_reason: Optional[str] = None


@router.post("/")
async def create_log(
    body: CreateLogRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Only students can submit logs")

    result = await db.execute(
        select(Internship).where(
            Internship.id == body.internship_id,
            Internship.student_id == current_user["id"],
            Internship.deleted_at.is_(None),
        )
    )
    internship = result.scalar_one_or_none()
    if not internship:
        raise HTTPException(status_code=404, detail="Internship not found")

    log = DailyLog(
        id=uuid.uuid4(),
        internship_id=body.internship_id,
        student_id=current_user["id"],
        log_date=body.log_date,
        time_in=body.time_in,
        time_out=body.time_out,
        hours_rendered=body.hours_rendered,
        description=body.description,
    )
    db.add(log)

    internship.completed_hours = float(internship.completed_hours) + body.hours_rendered
    await db.commit()
    await db.refresh(log)
    return log


@router.get("/")
async def get_logs(
    internship_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    role = current_user["role"]
    user_id = current_user["id"]

    query = select(DailyLog).where(DailyLog.deleted_at.is_(None))

    if internship_id:
        query = query.where(DailyLog.internship_id == internship_id)

    if role == "student":
        query = query.where(DailyLog.student_id == user_id)
    elif role == "supervisor":
        internship_result = await db.execute(
            select(Internship).where(
                Internship.supervisor_id == user_id,
                Internship.deleted_at.is_(None),
            )
        )
        internship_ids = [i.id for i in internship_result.scalars().all()]
        query = query.where(DailyLog.internship_id.in_(internship_ids))
    elif role == "adviser":
        internship_result = await db.execute(
            select(Internship).where(
                Internship.adviser_id == user_id,
                Internship.deleted_at.is_(None),
            )
        )
        internship_ids = [i.id for i in internship_result.scalars().all()]
        query = query.where(DailyLog.internship_id.in_(internship_ids))
    elif role not in ["platform_admin", "school_admin", "company_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(query.order_by(DailyLog.log_date.desc()))
    return result.scalars().all()


@router.get("/{log_id}")
async def get_log(
    log_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(DailyLog).where(
            DailyLog.id == log_id,
            DailyLog.deleted_at.is_(None),
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    if current_user["role"] == "student" and log.student_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    return log


@router.patch("/{log_id}")
async def update_log(
    log_id: uuid.UUID,
    body: UpdateLogRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(DailyLog).where(
            DailyLog.id == log_id,
            DailyLog.deleted_at.is_(None),
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    if log.student_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    if log.status != LogStatus.pending:
        raise HTTPException(status_code=400, detail="Can only edit pending logs")

    if body.description:
        log.description = body.description
    if body.hours_rendered:
        log.hours_rendered = body.hours_rendered

    await db.commit()
    await db.refresh(log)
    return log


@router.post("/{log_id}/review")
async def review_log(
    log_id: uuid.UUID,
    body: ReviewLogRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["supervisor", "adviser", "school_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(
        select(DailyLog).where(
            DailyLog.id == log_id,
            DailyLog.deleted_at.is_(None),
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    if log.status != LogStatus.pending:
        raise HTTPException(status_code=400, detail="Log already reviewed")

    log.status = body.status
    log.approved_by = current_user["id"]
    log.approved_at = datetime.now()
    if body.rejection_reason:
        log.rejection_reason = body.rejection_reason

    await db.commit()
    await db.refresh(log)
    return log


@router.delete("/{log_id}")
async def delete_log(
    log_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(DailyLog).where(
            DailyLog.id == log_id,
            DailyLog.deleted_at.is_(None),
        )
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    if log.student_id != current_user["id"] and current_user["role"] not in [
        "platform_admin",
        "school_admin",
    ]:
        raise HTTPException(status_code=403, detail="Not authorized")

    if log.status != LogStatus.pending:
        raise HTTPException(status_code=400, detail="Can only delete pending logs")

    log.deleted_at = datetime.now()
    await db.commit()
    return {"message": "Log deleted"}
