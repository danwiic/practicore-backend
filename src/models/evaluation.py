import uuid
import enum
from sqlalchemy import (
    Column,
    String,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    Enum as SAEnum,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class EvaluationType(str, enum.Enum):
    midterm = "midterm"
    final = "final"


class Evaluation(Base, TimestampMixin):
    __tablename__ = "evaluations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    internship_id = Column(
        UUID(as_uuid=True), ForeignKey("internships.id"), nullable=False
    )
    evaluated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    type = Column(SAEnum(EvaluationType), nullable=False)
    score = Column(Numeric(5, 2), nullable=True)
    remarks = Column(Text, nullable=True)
    submitted_at = Column(DateTime(timezone=True), nullable=True)

    internship = relationship("Internship", back_populates="evaluations")
    evaluator = relationship("User", foreign_keys=[evaluated_by])
