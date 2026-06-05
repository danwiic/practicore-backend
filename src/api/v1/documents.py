from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.document import Document, DocumentType, DocumentStatus
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

router = APIRouter(prefix="/documents", tags=["documents"])


class CreateDocumentRequest(BaseModel):
    internship_id: uuid.UUID
    type: DocumentType
    file_url: str
    file_size_kb: Optional[int] = None
    mime_type: Optional[str] = None


class ReviewDocumentRequest(BaseModel):
    status: DocumentStatus


@router.post("/")
async def create_document(
    body: CreateDocumentRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    document = Document(
        id=uuid.uuid4(),
        internship_id=body.internship_id,
        uploaded_by=current_user["id"],
        type=body.type,
        file_url=body.file_url,
        file_size_kb=body.file_size_kb,
        mime_type=body.mime_type,
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document


@router.get("/")
async def get_documents(
    internship_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = select(Document).where(Document.deleted_at.is_(None))

    if internship_id:
        query = query.where(Document.internship_id == internship_id)

    if current_user["role"] == "student":
        query = query.where(Document.uploaded_by == current_user["id"])

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{document_id}")
async def get_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.deleted_at.is_(None),
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.post("/{document_id}/review")
async def review_document(
    document_id: uuid.UUID,
    body: ReviewDocumentRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["adviser", "school_admin", "company_admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.deleted_at.is_(None),
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    document.status = body.status
    await db.commit()
    await db.refresh(document)
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.deleted_at.is_(None),
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.uploaded_by != current_user["id"] and current_user["role"] not in [
        "platform_admin",
        "school_admin",
    ]:
        raise HTTPException(status_code=403, detail="Not authorized")

    document.deleted_at = datetime.now()
    await db.commit()
    return {"message": "Document deleted"}
