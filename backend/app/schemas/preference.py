from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class ProfileCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=120)
    description: str = ""
    scope_level: str = "global"  # global | category | project
    project_category: Optional[str] = None
    parent_profile_id: Optional[str] = None
    is_default: bool = False


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_default: Optional[bool] = None
    is_shared: Optional[bool] = None


class ProfileResponse(BaseModel):
    id: str
    user_id: str
    name: str
    slug: str
    description: str
    scope_level: str
    project_category: Optional[str]
    parent_profile_id: Optional[str]
    is_default: bool
    is_shared: bool
    version: int
    created_at: datetime
    updated_at: datetime


class PreferenceUpsertRequest(BaseModel):
    dimension: str = Field(pattern="^(visual|ux|project_context)$")
    preference_key: str = Field(min_length=2, max_length=100)
    selected_value: Any
    strength: float = Field(default=0.75, ge=0.0, le=1.0)
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)
    category: str = Field(default="explicit", pattern="^(explicit|implicit|contextual|experimental|temporary)$")
    source: str = "manual"
    scope: str = "global"
    confirmation_status: str = "confirmed"
    explanation: str = ""
    evidence: list[str] = Field(default_factory=list)


class PairwiseComparisonRequest(BaseModel):
    profile_id: Optional[str] = None
    dimension: str = Field(pattern="^(visual|ux|project_context)$")
    preference_key: str
    winner_value: Any
    loser_value: Any
    context_category: Optional[str] = None
    notes: str = ""


class PreferenceFeedbackRequest(BaseModel):
    project_id: Optional[str] = None
    profile_id: Optional[str] = None
    dimension: str = "visual"
    preference_key: str
    old_value: Any = None
    new_value: Any
    reason: str = ""
    promote_to_global: bool = False


class PreferenceResponse(BaseModel):
    id: str
    profile_id: str
    dimension: str
    preference_key: str
    selected_value: Any
    strength: float
    confidence: float
    category: str
    source: str
    observation_count: int
    scope: str
    confirmation_status: str
    explanation: str
    evidence: list[Any]
    bt_score: float
    last_updated: datetime


class ProfileImportPreference(BaseModel):
    dimension: str = Field(pattern="^(visual|ux|project_context)$")
    preference_key: str
    selected_value: Any
    strength: float = Field(default=0.8, ge=0.0, le=1.0)
    confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    category: str = "explicit"
    explanation: str = ""


class ProfileImportRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=120)
    scope_level: str = "category"
    project_category: Optional[str] = None
    preferences: list[ProfileImportPreference] = Field(default_factory=list)
