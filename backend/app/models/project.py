from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    # developer_tool | ai_research | portfolio | saas | analytics | productivity | ecommerce | marketing | mobile
    category: Mapped[str] = mapped_column(String(64), nullable=False, default="saas")
    target_users: Mapped[str] = mapped_column(Text, default="")
    primary_use_cases: Mapped[list] = mapped_column(JSON, default=list)
    functional_requirements: Mapped[list] = mapped_column(JSON, default=list)
    tech_stack: Mapped[str] = mapped_column(String(80), default="nextjs")
    device_targets: Mapped[list] = mapped_column(JSON, default=lambda: ["desktop", "mobile"])
    accessibility_level: Mapped[str] = mapped_column(String(32), default="WCAG_AA")
    data_density_requirement: Mapped[str] = mapped_column(String(32), default="balanced")
    context_brief: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="projects")
    project_profile: Mapped["ProjectProfile | None"] = relationship(
        back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    specifications: Mapped[list["DesignSpecification"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class ProjectProfile(Base):
    __tablename__ = "project_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    base_profile_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("design_profiles.id", ondelete="SET NULL"), nullable=True
    )
    category_profile_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("design_profiles.id", ondelete="SET NULL"), nullable=True
    )
    project_overrides: Mapped[dict] = mapped_column(JSON, default=dict)
    component_overrides: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    project: Mapped["Project"] = relationship(back_populates="project_profile")


class DesignSpecification(Base):
    __tablename__ = "design_specifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version: Mapped[int] = mapped_column(Integer, default=1)
    framework: Mapped[str] = mapped_column(String(40), default="nextjs")
    contract_json: Mapped[dict] = mapped_column(JSON, default=dict)
    tokens_json: Mapped[dict] = mapped_column(JSON, default=dict)
    css_variables: Mapped[str] = mapped_column(Text, default="")
    tailwind_config: Mapped[str] = mapped_column(Text, default="")
    ux_spec_json: Mapped[dict] = mapped_column(JSON, default=dict)
    provenance: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    project: Mapped["Project"] = relationship(back_populates="specifications")
    versions: Mapped[list["DesignVersion"]] = relationship(
        back_populates="specification", cascade="all, delete-orphan"
    )


class DesignVersion(Base):
    __tablename__ = "design_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    specification_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("design_specifications.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    change_note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    specification: Mapped["DesignSpecification"] = relationship(back_populates="versions")


class RemixOperation(Base):
    __tablename__ = "remix_operations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    source_reference_ids: Mapped[list] = mapped_column(JSON, default=list)
    instruction: Mapped[str] = mapped_column(Text, default="")
    operations_applied: Mapped[dict] = mapped_column(JSON, default=dict)
    conflicts_detected: Mapped[list] = mapped_column(JSON, default=list)
    resulting_spec: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
