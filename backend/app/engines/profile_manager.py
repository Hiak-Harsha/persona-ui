from typing import Any, Optional
from sqlalchemy.orm import Session

from app.models.preference import DesignProfile, Preference, ProfileVersion
from app.models.project import ProjectProfile


def ensure_default_profile(db: Session, user_id: str) -> DesignProfile:
    """Create or return the user's Global Default Design Profile."""
    profile = (
        db.query(DesignProfile)
        .filter(DesignProfile.user_id == user_id, DesignProfile.scope_level == "global")
        .first()
    )
    if profile:
        return profile

    profile = DesignProfile(
        user_id=user_id,
        name="Personal Default",
        slug="personal-default",
        description="Global baseline design and UX preferences.",
        scope_level="global",
        is_default=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def snapshot_profile_version(db: Session, profile: DesignProfile, summary: str = "") -> ProfileVersion:
    prefs = [
        {
            "dimension": p.dimension,
            "preference_key": p.preference_key,
            "selected_value": p.selected_value,
            "strength": p.strength,
            "confidence": p.confidence,
            "category": p.category,
            "scope": p.scope,
        }
        for p in profile.preferences
    ]
    profile.version += 1
    pv = ProfileVersion(
        profile_id=profile.id,
        version_number=profile.version,
        snapshot={"name": profile.name, "preferences": prefs},
        change_summary=summary or f"Version {profile.version}",
    )
    db.add(pv)
    db.commit()
    db.refresh(pv)
    return pv


def resolve_effective_preferences(
    db: Session,
    user_id: str,
    project_category: Optional[str] = None,
    project_profile: Optional[ProjectProfile] = None,
) -> dict[str, Any]:
    """
    Deterministic 5-level inheritance:
    0. ORGANIZATION PROFILE (if any)
    1. USER GLOBAL PROFILE
    2. PROJECT CATEGORY PROFILE
    3. PROJECT-SPECIFIC OVERRIDES
    4. COMPONENT OVERRIDES
    """
    resolved: dict[str, dict[str, Any]] = {}

    # 0. Organization baseline profile (if user has an organization-scoped profile)
    org_prof = (
        db.query(DesignProfile)
        .filter(DesignProfile.user_id == user_id, DesignProfile.scope_level == "organization")
        .first()
    )
    if org_prof:
        for p in org_prof.preferences:
            if p.confirmation_status != "disabled":
                val = p.selected_value.get("value") if isinstance(p.selected_value, dict) else p.selected_value
                resolved[p.preference_key] = {
                    "value": val,
                    "dimension": p.dimension,
                    "confidence": p.confidence,
                    "strength": p.strength,
                    "source_layer": "organization_profile",
                    "explanation": p.explanation,
                }

    # 1. Global / base profile (respect project_profile.base_profile_id if set)
    global_prof = None
    if project_profile and project_profile.base_profile_id:
        global_prof = (
            db.query(DesignProfile)
            .filter(DesignProfile.id == project_profile.base_profile_id, DesignProfile.user_id == user_id)
            .first()
        )
    if global_prof is None:
        global_prof = (
            db.query(DesignProfile)
            .filter(DesignProfile.user_id == user_id, DesignProfile.scope_level == "global")
            .order_by(DesignProfile.is_default.desc())
            .first()
        )
    if global_prof:
        for p in global_prof.preferences:
            if p.confirmation_status != "disabled":
                val = p.selected_value.get("value") if isinstance(p.selected_value, dict) else p.selected_value
                resolved[p.preference_key] = {
                    "value": val,
                    "dimension": p.dimension,
                    "confidence": p.confidence,
                    "strength": p.strength,
                    "source_layer": "global_profile",
                    "explanation": p.explanation,
                }

    # 2. Category profile
    cat_prof = None
    if project_profile and project_profile.category_profile_id:
        cat_prof = db.query(DesignProfile).filter(DesignProfile.id == project_profile.category_profile_id).first()
    elif project_category:
        cat_prof = (
            db.query(DesignProfile)
            .filter(
                DesignProfile.user_id == user_id,
                DesignProfile.scope_level == "category",
                DesignProfile.project_category == project_category,
            )
            .first()
        )

    if cat_prof:
        for p in cat_prof.preferences:
            if p.confirmation_status != "disabled":
                val = p.selected_value.get("value") if isinstance(p.selected_value, dict) else p.selected_value
                resolved[p.preference_key] = {
                    "value": val,
                    "dimension": p.dimension,
                    "confidence": p.confidence,
                    "strength": p.strength,
                    "source_layer": "category_profile",
                    "explanation": p.explanation,
                }

    # 3. Project-specific overrides (never mutate global profile)
    if project_profile and project_profile.project_overrides:
        for key, val in project_profile.project_overrides.items():
            resolved[key] = {
                "value": val,
                "dimension": "project_context",
                "confidence": 1.0,
                "strength": 1.0,
                "source_layer": "project_override",
                "explanation": "Explicit project-level override.",
            }

    return {
        "preferences": resolved,
        "component_overrides": project_profile.component_overrides if project_profile else {},
        "hierarchy": {
            "global_profile_id": global_prof.id if global_prof else None,
            "category_profile_id": cat_prof.id if cat_prof else None,
            "project_profile_id": project_profile.id if project_profile else None,
        },
    }
