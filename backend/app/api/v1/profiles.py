from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, record_audit
from app.engines.profile_manager import ensure_default_profile, snapshot_profile_version
from app.models.preference import DesignProfile, Preference, ProfileVersion
from app.models.user import User
from app.schemas.preference import (
    PreferenceResponse,
    ProfileCreateRequest,
    ProfileImportRequest,
    ProfileResponse,
    ProfileUpdateRequest,
)

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("/me", response_model=ProfileResponse)
def get_my_default_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ensure_default_profile(db, current_user.id)


@router.get("/me/preferences", response_model=list[PreferenceResponse])
def get_my_default_preferences(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = ensure_default_profile(db, current_user.id)
    return db.query(Preference).filter(Preference.profile_id == profile.id).all()


@router.get("", response_model=list[ProfileResponse])
def list_profiles(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_default_profile(db, current_user.id)
    return db.query(DesignProfile).filter(DesignProfile.user_id == current_user.id).all()


@router.post("", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(
    payload: ProfileCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(DesignProfile)
        .filter(DesignProfile.user_id == current_user.id, DesignProfile.slug == payload.slug)
        .first()
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Profile slug already exists.")

    profile = DesignProfile(
        user_id=current_user.id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        scope_level=payload.scope_level,
        project_category=payload.project_category,
        parent_profile_id=payload.parent_profile_id,
        is_default=payload.is_default,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/{profile_id}", response_model=ProfileResponse)
def get_profile(profile_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    return profile


@router.patch("/{profile_id}", response_model=ProfileResponse)
def update_profile(
    profile_id: str,
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/clone", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def clone_profile(
    profile_id: str,
    new_slug: str,
    new_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    src = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not src:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source profile not found.")
    cloned = DesignProfile(
        user_id=current_user.id,
        name=new_name,
        slug=new_slug,
        description=src.description,
        scope_level=src.scope_level,
        project_category=src.project_category,
        parent_profile_id=src.id,
        is_default=False,
    )
    db.add(cloned)
    db.flush()
    for p in src.preferences:
        db.add(
            Preference(
                profile_id=cloned.id,
                dimension=p.dimension,
                preference_key=p.preference_key,
                selected_value=p.selected_value,
                strength=p.strength,
                confidence=p.confidence,
                category=p.category,
                source="clone",
                observation_count=p.observation_count,
                scope=cloned.scope_level,
                confirmation_status=p.confirmation_status,
                explanation=p.explanation,
                evidence=p.evidence,
                bt_score=p.bt_score,
            )
        )
    db.commit()
    db.refresh(cloned)
    return cloned


@router.post("/{profile_id}/snapshot")
def create_profile_snapshot(
    profile_id: str,
    summary: str = "Manual snapshot",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    pv = snapshot_profile_version(db, profile, summary)
    return {"version_id": pv.id, "version_number": pv.version_number, "change_summary": pv.change_summary}


@router.get("/{profile_id}/export")
def export_profile(profile_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    return {
        "name": profile.name,
        "slug": profile.slug,
        "scope_level": profile.scope_level,
        "project_category": profile.project_category,
        "version": profile.version,
        "preferences": [
            {
                "dimension": p.dimension,
                "preference_key": p.preference_key,
                "selected_value": p.selected_value,
                "strength": p.strength,
                "confidence": p.confidence,
                "category": p.category,
                "explanation": p.explanation,
            }
            for p in profile.preferences
        ],
    }


@router.post("/import", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def import_profile(
    payload: ProfileImportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    slug = payload.slug
    if db.query(DesignProfile).filter(DesignProfile.user_id == current_user.id, DesignProfile.slug == slug).first():
        slug = f"{slug}-imported"

    profile = DesignProfile(
        user_id=current_user.id,
        name=payload.name,
        slug=slug,
        description="Imported from portable .persona.json profile",
        scope_level=payload.scope_level,
        project_category=payload.project_category,
        is_default=False,
    )
    db.add(profile)
    db.flush()

    for pref in payload.preferences:
        val = pref.selected_value if isinstance(pref.selected_value, dict) else {"value": pref.selected_value}
        db.add(
            Preference(
                profile_id=profile.id,
                dimension=pref.dimension,
                preference_key=pref.preference_key,
                selected_value=val,
                strength=pref.strength,
                confidence=pref.confidence,
                category=pref.category,
                source="import",
                scope=payload.scope_level,
                confirmation_status="confirmed",
                explanation=pref.explanation or "Imported from .persona.json",
            )
        )
    db.commit()
    db.refresh(profile)
    return profile


@router.delete("/{profile_id}", status_code=status.HTTP_200_OK)
def delete_profile(profile_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    db.delete(profile)
    db.commit()
    record_audit(db, current_user.id, "profile.delete", "design_profile", profile_id)
    return {"deleted": True, "profile_id": profile_id}
