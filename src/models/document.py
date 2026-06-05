import uuid
import enum
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    DateTime,
    Integer,
    ForeignKey,
    Enum as SAEnum,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin, SoftDeleteMixin


class DocumentType(str, enum.Enum):
    MOA = "MOA"
    endorsement = "endorsement"
    COC = "COC"
    eval_form = "eval_form"
    other = "other"


class DocumentStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"


class TemplateType(str, enum.Enum):
    MOA = "MOA"
    COC = "COC"
    DTR = "DTR"
    endorsement = "endorsement"


class TemplateOwnerType(str, enum.Enum):
    school = "school"
    company = "company"


class Document(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    internship_id = Column(
        UUID(as_uuid=True), ForeignKey("internships.id"), nullable=False
    )
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    type = Column(SAEnum(DocumentType), nullable=False)
    file_url = Column(Text, nullable=False)
    file_size_kb = Column(Integer, nullable=True)
    mime_type = Column(String(100), nullable=True)
    status = Column(
        SAEnum(DocumentStatus), default=DocumentStatus.pending, nullable=False
    )

    internship = relationship("Internship", back_populates="documents")
    uploader = relationship("User", foreign_keys=[uploaded_by])


class OrgTemplate(Base, TimestampMixin):
    __tablename__ = "org_templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    type = Column(SAEnum(TemplateType), nullable=False)
    owner_type = Column(SAEnum(TemplateOwnerType), nullable=False)
    label = Column(String(255), nullable=True)
    file_url = Column(Text, nullable=True)
    is_dynamic = Column(Boolean, default=False, nullable=False)
    field_map = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    organization = relationship("Organization", back_populates="templates")
