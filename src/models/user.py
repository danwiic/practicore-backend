import uuid
import enum
from sqlalchemy import Column, String, DateTime, Text, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin, SoftDeleteMixin


class UserRole(str, enum.Enum):
    student = "student"
    adviser = "adviser"
    school_admin = "school_admin"
    supervisor = "supervisor"
    company_admin = "company_admin"
    platform_admin = "platform_admin"


class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=True
    )
    role = Column(SAEnum(UserRole), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    email_verified_at = Column(DateTime(timezone=True), nullable=True)
    avatar_url = Column(Text, nullable=True)
    anonymized_at = Column(DateTime(timezone=True), nullable=True)

    organization = relationship("Organization", back_populates="users")
    student_profile = relationship(
        "StudentProfile", back_populates="user", uselist=False
    )

    internships_as_student = relationship(
        "Internship", foreign_keys="Internship.student_id", back_populates="student"
    )
    internships_as_adviser = relationship(
        "Internship", foreign_keys="Internship.adviser_id", back_populates="adviser"
    )
    internships_as_supervisor = relationship(
        "Internship",
        foreign_keys="Internship.supervisor_id",
        back_populates="supervisor",
    )


class StudentProfile(Base, TimestampMixin):
    __tablename__ = "student_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, unique=True
    )
    student_number = Column(String(100), nullable=True)
    course = Column(String(255), nullable=True)
    year_level = Column(String(50), nullable=True)
    contact_number = Column(String(50), nullable=True)

    user = relationship("User", back_populates="student_profile")
