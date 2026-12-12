from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class ReferenceCreateURLRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    source_url: str
    source_attribution: str = ""
    collection_name: str = "General"
    category: str = "web_app"
    tags: list[str] = Field(default_factory=list)
    notes: str = ""


class ReferenceCreateDescriptionRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description_text: str = Field(min_length=10)
    source_attribution: str = "manual"
    collection_name: str = "General"
    category: str = "web_app"
    tags: list[str] = Field(default_factory=list)
    notes: str = ""


class ReferenceUpdateRequest(BaseModel):
    title: Optional[str] = None
    collection_name: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[list[str]] = None
    notes: Optional[str] = None
    is_favorite: Optional[bool] = None


class DesignDNACorrectRequest(BaseModel):
    color_system: Optional[dict[str, Any]] = None
    typography_system: Optional[dict[str, Any]] = None
    layout_system: Optional[dict[str, Any]] = None
    spacing_system: Optional[dict[str, Any]] = None
    shape_and_elevation: Optional[dict[str, Any]] = None
    motion_system: Optional[dict[str, Any]] = None
    ux_patterns: Optional[dict[str, Any]] = None
    component_traits: Optional[dict[str, Any]] = None
    correction_note: str = ""


class DesignDNAResponse(BaseModel):
    id: str
    reference_id: str
    version: int
    color_system: dict[str, Any]
    typography_system: dict[str, Any]
    layout_system: dict[str, Any]
    spacing_system: dict[str, Any]
    shape_and_elevation: dict[str, Any]
    motion_system: dict[str, Any]
    ux_patterns: dict[str, Any]
    component_traits: dict[str, Any]
    observable_confidence: dict[str, Any]
    overall_confidence: float
    provenance: dict[str, Any]
    manual_corrections: dict[str, Any]


class ReferenceResponse(BaseModel):
    id: str
    user_id: str
    title: str
    source_type: str
    source_url: Optional[str]
    source_attribution: str
    collection_name: str
    category: str
    tags: list[str]
    notes: str
    is_favorite: bool
    processing_status: str
    processing_error: Optional[str]
    created_at: datetime
    dna: Optional[DesignDNAResponse] = None
