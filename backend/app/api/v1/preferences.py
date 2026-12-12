from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.engines.preference_learning import (
    get_next_training_pair,
    record_correction_feedback,
    record_pairwise_comparison,
)
from app.engines.profile_manager import ensure_default_profile
from app.models.preference import DesignProfile, Preference
from app.models.user import User, UserSettings
from app.schemas.preference import (
    PairwiseComparisonRequest,
    PreferenceFeedbackRequest,
    PreferenceResponse,
    PreferenceUpsertRequest,
)

router = APIRouter(prefix="/preferences", tags=["preferences"])


@router.put("/profiles/{profile_id}", response_model=PreferenceResponse)
def upsert_preference(
    profile_id: str,
    payload: PreferenceUpsertRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")

    pref = (
        db.query(Preference)
        .filter(
            Preference.profile_id == profile.id,
            Preference.dimension == payload.dimension,
            Preference.preference_key == payload.preference_key,
        )
        .first()
    )
    val = payload.selected_value if isinstance(payload.selected_value, dict) else {"value": payload.selected_value}

    if pref is None:
        pref = Preference(
            profile_id=profile.id,
            dimension=payload.dimension,
            preference_key=payload.preference_key,
            selected_value=val,
            strength=payload.strength,
            confidence=payload.confidence,
            category=payload.category,
            source=payload.source,
            scope=payload.scope,
            confirmation_status=payload.confirmation_status,
            explanation=payload.explanation or "Explicitly configured by user.",
            evidence=payload.evidence,
        )
        db.add(pref)
    else:
        pref.selected_value = val
        pref.strength = payload.strength
        pref.confidence = payload.confidence
        pref.category = payload.category
        pref.source = payload.source
        pref.confirmation_status = payload.confirmation_status
        pref.explanation = payload.explanation or pref.explanation
        pref.observation_count += 1

    db.commit()
    db.refresh(pref)
    return pref


@router.get("/training/next")
def next_training_question(
    profile_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if profile_id:
        profile = db.query(DesignProfile).filter(DesignProfile.id == profile_id, DesignProfile.user_id == current_user.id).first()
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    else:
        profile = ensure_default_profile(db, current_user.id)
    return {"profile_id": profile.id, **get_next_training_pair(db, profile.id)}


@router.post("/training/compare", response_model=PreferenceResponse)
def submit_pairwise_comparison(
    payload: PairwiseComparisonRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.profile_id:
        profile = db.query(DesignProfile).filter(DesignProfile.id == payload.profile_id, DesignProfile.user_id == current_user.id).first()
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")
    else:
        profile = ensure_default_profile(db, current_user.id)

    return record_pairwise_comparison(
        db=db,
        user_id=current_user.id,
        profile=profile,
        dimension=payload.dimension,
        preference_key=payload.preference_key,
        winner_value=payload.winner_value,
        loser_value=payload.loser_value,
        context_category=payload.context_category,
        notes=payload.notes,
    )


@router.post("/feedback")
def submit_preference_feedback(
    payload: PreferenceFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if settings and not settings.behavioral_learning_consent and not payload.promote_to_global:
        return {
            "recorded": False,
            "reason": "Behavioral learning consent is disabled in user settings.",
        }

    target_profile_id = payload.profile_id
    if payload.promote_to_global and not target_profile_id:
        target_profile_id = ensure_default_profile(db, current_user.id).id

    result = record_correction_feedback(
        db=db,
        user_id=current_user.id,
        preference_key=payload.preference_key,
        new_value=payload.new_value,
        old_value=payload.old_value,
        project_id=payload.project_id,
        profile_id=target_profile_id,
        dimension=payload.dimension,
        reason=payload.reason,
        promote_to_global=payload.promote_to_global,
    )
    return {"recorded": True, **result}


@router.delete("/{preference_id}")
def delete_preference(
    preference_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = (
        db.query(Preference)
        .join(DesignProfile, Preference.profile_id == DesignProfile.id)
        .filter(Preference.id == preference_id, DesignProfile.user_id == current_user.id)
        .first()
    )
    if not pref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Preference not found.")
    db.delete(pref)
    db.commit()
    return {"deleted": True, "preference_id": preference_id}
