from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.evaluation import Evaluation, EvaluationType
from src.models.internship import Internship
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


class CreateEvaluationRequest(BaseModel):
    internship_id: uuid.UUID
    type: EvaluationType
    score: Optional[float] = None
    remarks: Optional[str] = None


@router.post("/")
async def create_evaluation(
    body: CreateEvaluationRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["supervisor", "adviser", "school_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(
        select(Internship).where(
            Internship.id == body.internship_id,
            Internship.deleted_at.is_(None),
        )
    )
    internship = result.scalar_one_or_none()
    if not internship:
        raise HTTPException(status_code=404, detail="Internship not found")

    evaluation = Evaluation(
        id=uuid.uuid4(),
        internship_id=body.internship_id,
        evaluated_by=current_user["id"],
        type=body.type,
        score=body.score,
        remarks=body.remarks,
        submitted_at=datetime.now(),
    )
    db.add(evaluation)
    await db.commit()
    await db.refresh(evaluation)
    return evaluation


@router.get("/")
async def get_evaluations(
    internship_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = select(Evaluation)

    if internship_id:
        query = query.where(Evaluation.internship_id == internship_id)

    if current_user["role"] == "student":
        internship_result = await db.execute(
            select(Internship).where(
                Internship.student_id == current_user["id"],
                Internship.deleted_at.is_(None),
            )
        )
        internship_ids = [i.id for i in internship_result.scalars().all()]
        query = query.where(Evaluation.internship_id.in_(internship_ids))
    elif current_user["role"] == "supervisor":
        internship_result = await db.execute(
            select(Internship).where(
                Internship.supervisor_id == current_user["id"],
                Internship.deleted_at.is_(None),
            )
        )
        internship_ids = [i.id for i in internship_result.scalars().all()]
        query = query.where(Evaluation.internship_id.in_(internship_ids))

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{evaluation_id}")
async def get_evaluation(
    evaluation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(Evaluation).where(Evaluation.id == evaluation_id))
    evaluation = result.scalar_one_or_none()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return evaluation
