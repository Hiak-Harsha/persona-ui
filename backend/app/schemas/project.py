from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    slug: Optional[str] = None
    description: str = ""
    category: str = "saas"
    target_users: str = ""
    primary_use_cases: list[str] = Field(default_factory=list)
    functional_requirements: list[str] = Field(default_factory=list)
    tech_stack: str = "nextjs"
    device_targets: list[str] = Field(default_factory=lambda: ["desktop", "mobile"])
    accessibility_level: str = "WCAG_AA"
    data_density_requirement: str = "balanced"
    base_profile_id: Optional[str] = None


class ProjectOverrideRequest(BaseModel):
    project_overrides: dict[str, Any] = Field(default_factory=dict)
    component_overrides: dict[str, Any] = Field(default_factory=dict)


class ProjectResponse(BaseModel):
    id: str
    user_id: str
    name: str
    slug: str
    description: str
    category: str
    target_users: str
    primary_use_cases: list[str]
    functional_requirements: list[str]
    tech_stack: str
    device_targets: list[str]
    accessibility_level: str
    data_density_requirement: str
    context_brief: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class DesignGenerateRequest(BaseModel):
    project_id: str
    framework: str = "nextjs"  # nextjs | react | html
    reference_ids: list[str] = Field(default_factory=list)
    selected_candidate_id: Optional[str] = None
    change_note: str = "Generated design specification"


class DesignDirectionsRequest(BaseModel):
    project_id: str
    framework: str = "nextjs"
    reference_ids: list[str] = Field(default_factory=list)


class DesignRemixRequest(BaseModel):
    project_id: Optional[str] = None
    reference_ids: list[str] = Field(min_length=1)
    property_map: dict[str, str] = Field(
        default_factory=dict,
        description="Map of property (typography, navigation, layout, colors, motion) -> reference_id",
    )
    instruction: str = ""


class DesignEvaluateRequest(BaseModel):
    project_id: Optional[str] = None
    specification_id: Optional[str] = None
    contract_override: Optional[dict[str, Any]] = None


class ComponentCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    component_type: str
    description: str = ""
    variants: list[str] = Field(default_factory=lambda: ["default", "compact"])
    props_schema: dict[str, Any] = Field(default_factory=dict)
    interaction_contract: dict[str, Any] = Field(default_factory=dict)
    token_bindings: dict[str, Any] = Field(default_factory=dict)
    accessibility_contract: dict[str, Any] = Field(default_factory=dict)
    framework: str = "react"
    code_artifact: str = ""
