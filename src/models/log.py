import uuid
import enum
from sqlalchemy import (
    Column,
    String,
    Date,
    Time,
    Numeric,
    Text,
    DateTime,
    ForeignKey,
    Enum as SAEnum,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin, SoftDeleteMixin


class LogStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class DailyLog(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "daily_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    internship_id = Column(
        UUID(as_uuid=True), ForeignKey("internships.id"), nullable=False
    )
    student_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    log_date = Column(Date, nullable=False)
    time_in = Column(Time, nullable=True)
    time_out = Column(Time, nullable=True)
    hours_rendered = Column(Numeric(4, 2), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SAEnum(LogStatus), default=LogStatus.pending, nullable=False)
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)

    internship = relationship("Internship", back_populates="daily_logs")
    student = relationship("User", foreign_keys=[student_id])
    approver = relationship("User", foreign_keys=[approved_by])
