from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class DesignReference(Base):
    __tablename__ = "design_references"
    __table_args__ = (Index("ix_ref_user_status", "user_id", "processing_status"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    # screenshot | url | description | figma | generated_project
    source_type: Mapped[str] = mapped_column(String(40), nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_attribution: Mapped[str] = mapped_column(String(255), default="")
    collection_name: Mapped[str] = mapped_column(String(120), default="General")
    category: Mapped[str] = mapped_column(String(64), default="web_app")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    notes: Mapped[str] = mapped_column(Text, default="")
    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False)
    # pending | processing | completed | failed | requires_review
    processing_status: Mapped[str] = mapped_column(String(32), default="pending")
    processing_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="references")
    assets: Mapped[list["ReferenceAsset"]] = relationship(
        back_populates="reference", cascade="all, delete-orphan"
    )
    dna: Mapped["DesignDNA | None"] = relationship(
        back_populates="reference", uselist=False, cascade="all, delete-orphan"
    )


class ReferenceAsset(Base):
    __tablename__ = "reference_assets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    reference_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("design_references.id", ondelete="CASCADE"), nullable=False, index=True
    )
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(80), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    reference: Mapped["DesignReference"] = relationship(back_populates="assets")


class DesignDNA(Base):
    __tablename__ = "design_dna"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    reference_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("design_references.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, default=1)
    color_system: Mapped[dict] = mapped_column(JSON, default=dict)
    typography_system: Mapped[dict] = mapped_column(JSON, default=dict)
    layout_system: Mapped[dict] = mapped_column(JSON, default=dict)
    spacing_system: Mapped[dict] = mapped_column(JSON, default=dict)
    shape_and_elevation: Mapped[dict] = mapped_column(JSON, default=dict)
    motion_system: Mapped[dict] = mapped_column(JSON, default=dict)
    ux_patterns: Mapped[dict] = mapped_column(JSON, default=dict)
    component_traits: Mapped[dict] = mapped_column(JSON, default=dict)
    observable_confidence: Mapped[dict] = mapped_column(JSON, default=dict)
    overall_confidence: Mapped[float] = mapped_column(Float, default=0.7)
    provenance: Mapped[dict] = mapped_column(JSON, default=dict)
    manual_corrections: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    reference: Mapped["DesignReference"] = relationship(back_populates="dna")
