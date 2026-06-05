import uuid
from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from .base import Base, TimestampMixin


class StudentProfile(Base, TimestampMixin):
    __tablename__ = "student_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(Text, ForeignKey("user.id"), nullable=False, unique=True)
    student_number = Column(String(100), nullable=True)
    course = Column(String(255), nullable=True)
    year_level = Column(String(50), nullable=True)
    contact_number = Column(String(50), nullable=True)
