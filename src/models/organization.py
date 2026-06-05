import uuid
import enum
from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    Boolean,
    DateTime,
    Text,
    Enum as SAEnum,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin, SoftDeleteMixin


class OrgType(str, enum.Enum):
    school = "school"
    company = "company"


class Organization(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    type = Column(SAEnum(OrgType), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    logo_url = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    school_profile = relationship(
        "SchoolProfile", back_populates="organization", uselist=False
    )
    company_profile = relationship(
        "CompanyProfile", back_populates="organization", uselist=False
    )
    templates = relationship("OrgTemplate", back_populates="organization")


class SchoolProfile(Base, TimestampMixin):
    __tablename__ = "school_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False, unique=True
    )
    address = Column(Text, nullable=True)
    contact_email = Column(String(255), nullable=True)
    subscription_tier = Column(String(50), nullable=True)
    subscribed_until = Column(DateTime(timezone=True), nullable=True)

    organization = relationship("Organization", back_populates="school_profile")


class CompanyProfile(Base, TimestampMixin):
    __tablename__ = "company_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False, unique=True
    )
    address = Column(Text, nullable=True)
    industry = Column(String(100), nullable=True)
    signatory_name = Column(String(255), nullable=True)
    signatory_position = Column(String(255), nullable=True)
    subscription_tier = Column(String(50), nullable=True)
    subscribed_until = Column(DateTime(timezone=True), nullable=True)

    organization = relationship("Organization", back_populates="company_profile")
