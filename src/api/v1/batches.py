from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.batch import Batch, BatchAssignment
from pydantic import BaseModel
from typing import Optional
import uuid

router = APIRouter(prefix="/batches", tags=["batches"])


class CreateBatchRequest(BaseModel):
    organization_id: uuid.UUID
    name: str
    semester: Optional[str] = None
    year: Optional[str] = None


class UpdateBatchRequest(BaseModel):
    name: Optional[str] = None
    semester: Optional[str] = None
    year: Optional[str] = None


class AssignUserRequest(BaseModel):
    user_id: str


@router.post("/")
async def create_batch(
    body: CreateBatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    batch = Batch(
        id=uuid.uuid4(),
        organization_id=body.organization_id,
        name=body.name,
        semester=body.semester,
        year=body.year,
    )
    db.add(batch)
    await db.commit()
    await db.refresh(batch)
    return batch


@router.get("/")
async def get_batches(
    organization_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Batch).where(Batch.organization_id == organization_id)
    )
    return result.scalars().all()


@router.get("/{batch_id}")
async def get_batch(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(Batch).where(Batch.id == batch_id))
    batch = result.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch


@router.patch("/{batch_id}")
async def update_batch(
    batch_id: uuid.UUID,
    body: UpdateBatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(Batch).where(Batch.id == batch_id))
    batch = result.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(batch, field, value)
    await db.commit()
    await db.refresh(batch)
    return batch


@router.delete("/{batch_id}")
async def delete_batch(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(Batch).where(Batch.id == batch_id))
    batch = result.scalar_one_or_none()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    await db.delete(batch)
    await db.commit()
    return {"detail": "Batch deleted"}


@router.post("/{batch_id}/assignments")
async def assign_user(
    batch_id: uuid.UUID,
    body: AssignUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    existing = await db.execute(
        select(BatchAssignment).where(
            BatchAssignment.batch_id == batch_id,
            BatchAssignment.user_id == body.user_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User already assigned to batch")
    assignment = BatchAssignment(
        id=uuid.uuid4(),
        batch_id=batch_id,
        user_id=body.user_id,
    )
    db.add(assignment)
    await db.commit()
    await db.refresh(assignment)
    return assignment


@router.get("/{batch_id}/assignments")
async def get_assignments(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(BatchAssignment).where(BatchAssignment.batch_id == batch_id)
    )
    return result.scalars().all()


@router.delete("/{batch_id}/assignments/{user_id}")
async def remove_assignment(
    batch_id: uuid.UUID,
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(BatchAssignment).where(
            BatchAssignment.batch_id == batch_id,
            BatchAssignment.user_id == user_id,
        )
    )
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await db.delete(assignment)
    await db.commit()
    return {"detail": "Assignment removed"}
