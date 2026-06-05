from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.core.database import get_db
from src.dependencies.auth import get_current_user
from src.models.organization import Organization, SchoolProfile, CompanyProfile
from src.models.student_profile import StudentProfile
from pydantic import BaseModel
from typing import Optional
import uuid

router = APIRouter(prefix="/profiles", tags=["profiles"])


class UpdateSchoolProfileRequest(BaseModel):
    address: Optional[str] = None
    contact_email: Optional[str] = None


class UpdateCompanyProfileRequest(BaseModel):
    address: Optional[str] = None
    industry: Optional[str] = None
    signatory_name: Optional[str] = None
    signatory_position: Optional[str] = None


class UpdateStudentProfileRequest(BaseModel):
    student_number: Optional[str] = None
    course: Optional[str] = None
    year_level: Optional[str] = None
    contact_number: Optional[str] = None


@router.get("/school/{org_id}")
async def get_school_profile(
    org_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(SchoolProfile).where(SchoolProfile.organization_id == org_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="School profile not found")
    return profile


@router.patch("/school/{org_id}")
async def update_school_profile(
    org_id: uuid.UUID,
    body: UpdateSchoolProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(SchoolProfile).where(SchoolProfile.organization_id == org_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="School profile not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/company/{org_id}")
async def get_company_profile(
    org_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(CompanyProfile).where(CompanyProfile.organization_id == org_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")
    return profile


@router.patch("/company/{org_id}")
async def update_company_profile(
    org_id: uuid.UUID,
    body: UpdateCompanyProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(CompanyProfile).where(CompanyProfile.organization_id == org_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Company profile not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/student/me")
async def get_my_student_profile(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(StudentProfile).where(StudentProfile.user_id == current_user["id"])
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return profile


@router.patch("/student/me")
async def update_my_student_profile(
    body: UpdateStudentProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(StudentProfile).where(StudentProfile.user_id == current_user["id"])
    )
    profile = result.scalar_one_or_none()
    if not profile:
        # auto-create if not exists
        profile = StudentProfile(id=uuid.uuid4(), user_id=current_user["id"])
        db.add(profile)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    await db.commit()
    await db.refresh(profile)
    return profile
