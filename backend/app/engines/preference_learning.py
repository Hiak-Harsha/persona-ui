import math
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.models.preference import (
    DesignProfile,
    Preference,
    PreferenceFeedback,
    PreferenceObservation,
)

TRAINING_DIMENSIONS = [
    {
        "dimension": "visual",
        "preference_key": "theme_mode",
        "prompt": "Which base surface polarity do you prefer for your primary workspace?",
        "option_a": {"value": "dark", "label": "Dark Workspace", "preview": {"bg": "#0e1116", "fg": "#f1f5f9", "accent": "#38bdf8"}},
        "option_b": {"value": "light", "label": "Light Paper", "preview": {"bg": "#f8fafc", "fg": "#0f172a", "accent": "#2563eb"}},
    },
    {
        "dimension": "visual",
        "preference_key": "information_density",
        "prompt": "How much information density feels right for analytical & work views?",
        "option_a": {"value": "compact", "label": "Compact & Dense", "preview": {"gap": "6px", "padding": "8px", "rows": 8}},
        "option_b": {"value": "spacious", "label": "Spacious & Editorial", "preview": {"gap": "18px", "padding": "20px", "rows": 4}},
    },
    {
        "dimension": "visual",
        "preference_key": "typography_style",
        "prompt": "Which typographic voice resonates more strongly?",
        "option_a": {"value": "geometric_sans", "label": "Crisp Geometric Sans", "preview": {"font": "Inter", "weight": 600}},
        "option_b": {"value": "editorial_serif", "label": "Editorial Serif + Sans", "preview": {"font": "Newsreader", "weight": 500}},
    },
    {
        "dimension": "ux",
        "preference_key": "navigation_style",
        "prompt": "Which primary navigation model do you prefer?",
        "option_a": {"value": "sidebar", "label": "Persistent Compact Sidebar", "preview": {"layout": "left_rail"}},
        "option_b": {"value": "command_palette", "label": "Minimal Top Bar + Command Palette", "preview": {"layout": "top_cmdk"}},
    },
    {
        "dimension": "ux",
        "preference_key": "editing_pattern",
        "prompt": "When editing structured records, which interaction do you prefer?",
        "option_a": {"value": "inline_editing", "label": "Inline Direct Editing", "preview": {"mode": "inline"}},
        "option_b": {"value": "modal_dialog", "label": "Focused Modal Dialog", "preview": {"mode": "modal"}},
    },
    {
        "dimension": "visual",
        "preference_key": "border_radius",
        "prompt": "Which component corner geometry do you prefer?",
        "option_a": {"value": "sharp_4px", "label": "Precision 4px", "preview": {"radius": "4px"}},
        "option_b": {"value": "soft_12px", "label": "Soft 12px", "preview": {"radius": "12px"}},
    },
    {
        "dimension": "ux",
        "preference_key": "keyboard_first_navigation",
        "prompt": "How should primary workflows prioritize keyboard vs. visual controls?",
        "option_a": {"value": "keyboard_first", "label": "Keyboard-First (⌘K, /, Shortcuts)", "preview": {"mode": "kbd"}},
        "option_b": {"value": "visual_discoverable", "label": "Visual & Discoverable Buttons", "preview": {"mode": "mouse"}},
    },
    {
        "dimension": "ux",
        "preference_key": "search_and_filtering",
        "prompt": "Which search and filtering experience do you prefer?",
        "option_a": {"value": "instant_inline_filter", "label": "Instant Inline Filter Bar", "preview": {"search": "inline"}},
        "option_b": {"value": "command_search_modal", "label": "Dedicated Search Overlay (⌘K)", "preview": {"search": "modal"}},
    },
    {
        "dimension": "ux",
        "preference_key": "feedback_and_undo",
        "prompt": "How should the interface handle destructive actions and confirmations?",
        "option_a": {"value": "optimistic_toast_undo", "label": "Optimistic Action + Undo Toast", "preview": {"feedback": "undo"}},
        "option_b": {"value": "explicit_confirm_modal", "label": "Explicit Confirmation Prompt", "preview": {"feedback": "confirm"}},
    },
    {
        "dimension": "ux",
        "preference_key": "loading_experience",
        "prompt": "Which loading state experience feels less distracting?",
        "option_a": {"value": "structural_skeleton", "label": "Layout-Matched Skeleton", "preview": {"loading": "skeleton"}},
        "option_b": {"value": "minimal_top_bar", "label": "Thin Top Progress Bar", "preview": {"loading": "bar"}},
    },
    {
        "dimension": "ux",
        "preference_key": "empty_state_style",
        "prompt": "What kind of empty state helps you most on a new screen?",
        "option_a": {"value": "guided_checklist", "label": "Guided Steps + Primary Action", "preview": {"empty": "guided"}},
        "option_b": {"value": "minimal_prompt", "label": "Quiet Single-Line Prompt + CTA", "preview": {"empty": "minimal"}},
    },
    {
        "dimension": "visual",
        "preference_key": "motion_intensity",
        "prompt": "How much motion and transition choreography do you want?",
        "option_a": {"value": "crisp_minimal_120ms", "label": "Crisp & Minimal (120ms)", "preview": {"motion": "120ms"}},
        "option_b": {"value": "expressive_spring", "label": "Expressive Choreographed Motion", "preview": {"motion": "spring"}},
    },
    {
        "dimension": "ux",
        "preference_key": "accessibility_contrast_priority",
        "prompt": "How should accessibility contrast & focus indicators be tuned?",
        "option_a": {"value": "wcag_aaa_high_contrast", "label": "WCAG AAA + High-Contrast Focus Ring", "preview": {"a11y": "AAA"}},
        "option_b": {"value": "wcag_aa_balanced", "label": "WCAG AA Balanced Contrast", "preview": {"a11y": "AA"}},
    },
    {
        "dimension": "ux",
        "preference_key": "form_validation_timing",
        "prompt": "When should form validation feedback appear?",
        "option_a": {"value": "realtime_inline", "label": "Real-Time Inline Field Validation", "preview": {"validation": "inline"}},
        "option_b": {"value": "on_submit_summary", "label": "On-Submit Error Summary", "preview": {"validation": "submit"}},
    },
    {
        "dimension": "ux",
        "preference_key": "information_organization",
        "prompt": "How should complex records and details be revealed?",
        "option_a": {"value": "progressive_drawer", "label": "Master List + Slide-Over Detail", "preview": {"org": "drawer"}},
        "option_b": {"value": "inline_accordion", "label": "Inline Expandable Sections", "preview": {"org": "accordion"}},
    },
]


def _bradley_terry_update(winner_score: float, loser_score: float, k: float = 0.35) -> tuple[float, float]:
    """Update latent Bradley-Terry strength scores after a pairwise comparison."""
    p_win = winner_score / max(winner_score + loser_score, 1e-6)
    delta = k * (1.0 - p_win)
    new_winner = min(5.0, winner_score * math.exp(delta))
    new_loser = max(0.2, loser_score * math.exp(-delta))
    return round(new_winner, 4), round(new_loser, 4)


def record_pairwise_comparison(
    db: Session,
    user_id: str,
    profile: DesignProfile,
    dimension: str,
    preference_key: str,
    winner_value: Any,
    loser_value: Any,
    context_category: Optional[str] = None,
    notes: str = "",
) -> Preference:
    """Record a pairwise comparison and update preference strength, confidence, and Bradley-Terry score."""
    obs = PreferenceObservation(
        user_id=user_id,
        profile_id=profile.id,
        observation_type="pairwise",
        dimension=dimension,
        preference_key=preference_key,
        winner_value={"value": winner_value},
        loser_value={"value": loser_value},
        context_category=context_category,
        notes=notes,
    )
    db.add(obs)

    pref = (
        db.query(Preference)
        .filter(
            Preference.profile_id == profile.id,
            Preference.dimension == dimension,
            Preference.preference_key == preference_key,
        )
        .first()
    )

    if pref is None:
        new_bt, _ = _bradley_terry_update(1.0, 1.0)
        pref = Preference(
            profile_id=profile.id,
            dimension=dimension,
            preference_key=preference_key,
            selected_value={"value": winner_value},
            strength=0.65,
            confidence=0.6,
            category="contextual" if context_category else "explicit",
            source="pairwise",
            observation_count=1,
            scope=profile.scope_level,
            confirmation_status="confirmed",
            explanation=f"Selected '{winner_value}' over '{loser_value}' in pairwise comparison.",
            evidence=[f"Pairwise #1: {winner_value} > {loser_value}"],
            bt_score=new_bt,
        )
        db.add(pref)
    else:
        current_val = pref.selected_value.get("value") if isinstance(pref.selected_value, dict) else pref.selected_value
        same_winner = current_val == winner_value
        if same_winner:
            new_bt, _ = _bradley_terry_update(pref.bt_score, 1.0)
            pref.bt_score = new_bt
            pref.strength = round(min(1.0, pref.strength + 0.08), 3)
            pref.confidence = round(min(0.99, pref.confidence + 0.1), 3)
        else:
            new_bt, _ = _bradley_terry_update(1.0, pref.bt_score)
            pref.bt_score = new_bt
            if new_bt >= 1.0:
                pref.selected_value = {"value": winner_value}
            pref.strength = round(max(0.35, pref.strength - 0.05), 3)
            pref.confidence = round(max(0.35, pref.confidence - 0.05), 3)

        pref.observation_count += 1
        pref.source = "pairwise"
        evidence = list(pref.evidence or [])
        evidence.append(f"Pairwise #{pref.observation_count}: {winner_value} > {loser_value}")
        pref.evidence = evidence[-10:]
        pref.explanation = (
            f"Learned from {pref.observation_count} observation(s); "
            f"'{pref.selected_value.get('value')}' leads with Bradley-Terry score {pref.bt_score}."
        )

    db.commit()
    db.refresh(pref)
    return pref


def get_next_training_pair(db: Session, profile_id: str) -> dict[str, Any]:
    """Select the most informative next comparison by prioritizing uncalibrated or low-confidence dimensions."""
    existing = {
        p.preference_key: p
        for p in db.query(Preference).filter(Preference.profile_id == profile_id).all()
    }

    best_candidate = None
    lowest_conf = 2.0
    for item in TRAINING_DIMENSIONS:
        pref = existing.get(item["preference_key"])
        conf = pref.confidence if pref else 0.0
        if conf < lowest_conf:
            lowest_conf = conf
            best_candidate = item

    selected = best_candidate or TRAINING_DIMENSIONS[0]
    return {
        **selected,
        "current_confidence": round(lowest_conf if lowest_conf <= 1.0 else 0.0, 2),
        "reason": (
            "No observations recorded yet for this dimension."
            if lowest_conf == 0.0
            else f"Current confidence is {round(lowest_conf, 2)}; refining preference stability."
        ),
    }


def record_correction_feedback(
    db: Session,
    user_id: str,
    preference_key: str,
    new_value: Any,
    old_value: Any = None,
    project_id: Optional[str] = None,
    profile_id: Optional[str] = None,
    dimension: str = "visual",
    reason: str = "",
    promote_to_global: bool = False,
) -> dict[str, Any]:
    """Record user correction feedback. Never mutates global profile unless explicitly requested."""
    fb = PreferenceFeedback(
        user_id=user_id,
        project_id=project_id,
        preference_key=preference_key,
        old_value={"value": old_value} if old_value is not None else None,
        new_value={"value": new_value},
        reason=reason,
        promoted_to_global=promote_to_global,
    )
    db.add(fb)
    db.flush()

    if profile_id:
        pref = (
            db.query(Preference)
            .filter(
                Preference.profile_id == profile_id,
                Preference.preference_key == preference_key,
            )
            .first()
        )
        if pref:
            pref.selected_value = {"value": new_value}
            pref.source = "correction"
            pref.category = "explicit" if promote_to_global else "implicit"
            pref.observation_count += 1
            pref.confidence = round(min(0.98, pref.confidence + 0.12), 3)
            pref.explanation = f"Updated via user correction: {reason or 'manual adjustment'}."
        else:
            pref = Preference(
                profile_id=profile_id,
                dimension=dimension,
                preference_key=preference_key,
                selected_value={"value": new_value},
                strength=0.75,
                confidence=0.75,
                category="explicit" if promote_to_global else "implicit",
                source="correction",
                observation_count=1,
                scope="global" if promote_to_global else "project",
                confirmation_status="confirmed" if promote_to_global else "pending",
                explanation=f"Inferred from correction: {reason or 'project adjustment'}.",
                evidence=[f"Correction: {old_value} -> {new_value}"],
            )
            db.add(pref)

    # Check if this same correction has appeared across >= 2 distinct projects
    similar_count = (
        db.query(PreferenceFeedback)
        .filter(
            PreferenceFeedback.user_id == user_id,
            PreferenceFeedback.preference_key == preference_key,
            PreferenceFeedback.promoted_to_global.is_(False),
        )
        .count()
    )
    db.commit()

    suggest_promotion = (not promote_to_global) and (similar_count >= 2)
    return {
        "feedback_id": fb.id,
        "suggest_global_promotion": suggest_promotion,
        "promotion_message": (
            f"You've adjusted '{preference_key}' to '{new_value}' across multiple projects. "
            "Would you like to promote this to your Global Profile?"
            if suggest_promotion
            else None
        ),
    }
