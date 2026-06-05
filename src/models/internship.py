import uuid
import enum
from sqlalchemy import Column, DateTime, Numeric, ForeignKey, Enum as SAEnum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin, SoftDeleteMixin


class InternshipStatus(str, enum.Enum):
    active = "active"
    completed = "completed"
    dropped = "dropped"


class Internship(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "internships"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(Text, ForeignKey("user.id"), nullable=False)
    adviser_id = Column(Text, ForeignKey("user.id"), nullable=True)
    supervisor_id = Column(Text, ForeignKey("user.id"), nullable=True)
    school_org_id = Column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    company_org_id = Column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    required_hours = Column(Numeric(6, 2), nullable=False)
    completed_hours = Column(Numeric(6, 2), default=0, nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=True)
    target_end_date = Column(DateTime(timezone=True), nullable=True)
    actual_end_date = Column(DateTime(timezone=True), nullable=True)
    status = Column(
        SAEnum(InternshipStatus), default=InternshipStatus.active, nullable=False
    )

    school = relationship("Organization", foreign_keys=[school_org_id])
    company = relationship("Organization", foreign_keys=[company_org_id])
    daily_logs = relationship("DailyLog", back_populates="internship")
    documents = relationship("Document", back_populates="internship")
    evaluations = relationship("Evaluation", back_populates="internship")
