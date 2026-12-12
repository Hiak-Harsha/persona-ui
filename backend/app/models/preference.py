from datetime import datetime
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.user import new_uuid, utcnow


class DesignProfile(Base):
    __tablename__ = "design_profiles"
    __table_args__ = (
        UniqueConstraint("user_id", "slug", name="uq_profile_user_slug"),
        Index("ix_profile_user_scope", "user_id", "scope_level"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    # global | category | project
    scope_level: Mapped[str] = mapped_column(String(32), default="global")
    # e.g., developer_tool, ai_research, portfolio, saas
    project_category: Mapped[str | None] = mapped_column(String(64), nullable=True)
    parent_profile_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("design_profiles.id", ondelete="SET NULL"), nullable=True
    )
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=False)
    version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="profiles")
    preferences: Mapped[list["Preference"]] = relationship(
        back_populates="profile", cascade="all, delete-orphan"
    )
    versions: Mapped[list["ProfileVersion"]] = relationship(
        back_populates="profile", cascade="all, delete-orphan"
    )


class ProfileVersion(Base):
    __tablename__ = "profile_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("design_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    change_summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    profile: Mapped["DesignProfile"] = relationship(back_populates="versions")


class Preference(Base):
    __tablename__ = "preferences"
    __table_args__ = (
        UniqueConstraint("profile_id", "dimension", "preference_key", name="uq_pref_profile_dim_key"),
        Index("ix_pref_profile_dim", "profile_id", "dimension"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("design_profiles.id", ondelete="CASCADE"), nullable=False
    )
    # visual | ux | project_context
    dimension: Mapped[str] = mapped_column(String(40), nullable=False)
    preference_key: Mapped[str] = mapped_column(String(100), nullable=False)
    selected_value: Mapped[dict] = mapped_column(JSON, nullable=False)
    # 0.0 to 1.0
    strength: Mapped[float] = mapped_column(Float, default=0.5)
    # 0.0 to 1.0
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    # explicit | implicit | contextual | experimental | temporary
    category: Mapped[str] = mapped_column(String(32), default="explicit")
    # questionnaire | pairwise | reference | correction | manual
    source: Mapped[str] = mapped_column(String(40), default="manual")
    observation_count: Mapped[int] = mapped_column(Integer, default=1)
    scope: Mapped[str] = mapped_column(String(32), default="global")
    # confirmed | pending | rejected | disabled
    confirmation_status: Mapped[str] = mapped_column(String(32), default="confirmed")
    explanation: Mapped[str] = mapped_column(Text, default="")
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    # Bradley-Terry latent score for ranking competing values
    bt_score: Mapped[float] = mapped_column(Float, default=1.0)
    last_updated: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    profile: Mapped["DesignProfile"] = relationship(back_populates="preferences")


class PreferenceObservation(Base):
    __tablename__ = "preference_observations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("design_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # pairwise | rating | reference_select | correction | questionnaire
    observation_type: Mapped[str] = mapped_column(String(40), nullable=False)
    dimension: Mapped[str] = mapped_column(String(40), nullable=False)
    preference_key: Mapped[str] = mapped_column(String(100), nullable=False)
    winner_value: Mapped[dict] = mapped_column(JSON, nullable=False)
    loser_value: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    context_category: Mapped[str | None] = mapped_column(String(64), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PreferenceFeedback(Base):
    __tablename__ = "preference_feedback"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    preference_key: Mapped[str] = mapped_column(String(100), nullable=False)
    old_value: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    new_value: Mapped[dict] = mapped_column(JSON, nullable=False)
    reason: Mapped[str] = mapped_column(Text, default="")
    promoted_to_global: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
