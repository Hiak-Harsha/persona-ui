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
        "preference_key": "surface_philosophy",
        "prompt": "Which surface & color philosophy feels most authentic for your work?",
        "options": [
            {"value": "alabaster_vermilion", "label": "Warm Alabaster + Vermilion", "subtitle": "Swiss editorial paper (#F6F5F1) & crisp ink", "preview": {"bg": "#f6f5f1", "surface": "#ffffff", "fg": "#141413", "accent": "#d9480f"}},
            {"value": "obsidian_ice", "label": "Obsidian Hairline + Ice", "subtitle": "Precision dark canvas (#0E0F12) & subtle borders", "preview": {"bg": "#0e0f12", "surface": "#16181d", "fg": "#f3f4f6", "accent": "#38bdf8"}},
            {"value": "stark_monochrome", "label": "Stark Monochrome", "subtitle": "Pure black/white contrast, zero color noise", "preview": {"bg": "#000000", "surface": "#0a0a0a", "fg": "#ededed", "accent": "#ffffff"}},
            {"value": "nordic_sage", "label": "Nordic Sage & Forest", "subtitle": "Calm botanical slate (#EEF1EE) & deep green", "preview": {"bg": "#eef1ee", "surface": "#f9faf8", "fg": "#162620", "accent": "#2d6a4f"}},
        ],
    },
    {
        "dimension": "visual",
        "preference_key": "layout_architecture",
        "prompt": "Which spatial layout architecture fits your mental model best?",
        "options": [
            {"value": "split_inspector", "label": "Split-Pane Inspector", "subtitle": "Master list + sticky detail pane", "preview": {"layout": "split"}},
            {"value": "bento_editorial", "label": "Bento Asymmetric Grid", "subtitle": "Weighted modular cells with clear hierarchy", "preview": {"layout": "bento"}},
            {"value": "focused_canvas", "label": "Focused 68ch Canvas", "subtitle": "Distraction-free single-column reading/writing", "preview": {"layout": "canvas"}},
            {"value": "ide_workbench", "label": "Multi-Pane Workbench", "subtitle": "Collapsible tree + tabbed center + telemetry", "preview": {"layout": "workbench"}},
        ],
    },
    {
        "dimension": "visual",
        "preference_key": "typography_style",
        "prompt": "Which typographic voice and pairing resonates most?",
        "options": [
            {"value": "editorial_serif", "label": "Editorial Serif + Sans", "subtitle": "Instrument Serif display + Inter body", "preview": {"font": "Instrument Serif"}},
            {"value": "geometric_sans", "label": "Crisp Geometric Sans", "subtitle": "Inter / Geist tight-tracked clarity", "preview": {"font": "Inter"}},
            {"value": "technical_mono", "label": "Technical Sans + Tabular Mono", "subtitle": "JetBrains Mono metrics & code-first hierarchy", "preview": {"font": "JetBrains Mono"}},
        ],
    },
    {
        "dimension": "ux",
        "preference_key": "navigation_style",
        "prompt": "Which primary navigation paradigm do you prefer?",
        "options": [
            {"value": "sidebar", "label": "Compact Rail + ⌘K", "subtitle": "Indexed left rail with instant palette", "preview": {"nav": "rail"}},
            {"value": "command_palette", "label": "Command-First Launcher", "subtitle": "Zero persistent chrome, ⌘K everything", "preview": {"nav": "cmdk"}},
            {"value": "top_bar", "label": "Editorial Masthead", "subtitle": "Clean horizontal top bar + breadcrumbs", "preview": {"nav": "topbar"}},
            {"value": "minimal", "label": "Quiet Minimal Nav", "subtitle": "Single-row links, maximum content area", "preview": {"nav": "minimal"}},
        ],
    },
    {
        "dimension": "ux",
        "preference_key": "ux_micro_experience",
        "prompt": "How should editing, details, and workflows feel in daily use?",
        "options": [
            {"value": "inline_editing", "label": "Inline Direct Edit + Undo", "subtitle": "Click-to-edit cells with optimistic undo toast", "preview": {"ux": "inline"}},
            {"value": "progressive_drawer", "label": "Slide-Over Inspector Drawer", "subtitle": "Keep list context visible while editing details", "preview": {"ux": "drawer"}},
            {"value": "keyboard_first", "label": "Keyboard-First (j/k, ⌘K, /)", "subtitle": "Full navigation & actions without touching mouse", "preview": {"ux": "kbd"}},
            {"value": "guided_flow", "label": "Guided Stepper + Live Validation", "subtitle": "Clear progressive steps with real-time checks", "preview": {"ux": "stepper"}},
        ],
    },
    {
        "dimension": "ux",
        "preference_key": "data_display_grammar",
        "prompt": "How should data, metrics, and status be presented?",
        "options": [
            {"value": "tabular_ledger", "label": "High-Density Tabular Ledger", "subtitle": "Hairline rows, tabular-nums, inline filters", "preview": {"data": "table"}},
            {"value": "narrative_callouts", "label": "Narrative Callouts + Evidence", "subtitle": "Big editorial figures with plain-English rationale", "preview": {"data": "narrative"}},
            {"value": "spatial_board", "label": "Spatial Status Board", "subtitle": "Grouped workflow columns with quick drag/triage", "preview": {"data": "board"}},
        ],
    },
    {
        "dimension": "visual",
        "preference_key": "motion_intensity",
        "prompt": "How should motion and transitions behave?",
        "options": [
            {"value": "instant_0ms", "label": "Zero / Instant (0–90ms)", "subtitle": "Pure speed, zero distraction", "preview": {"motion": "instant"}},
            {"value": "crisp_150ms", "label": "Crisp Swiss Ease (150ms)", "subtitle": "Subtle decelerating micro-transitions", "preview": {"motion": "crisp"}},
            {"value": "expressive_spring", "label": "Expressive Spring Physics", "subtitle": "Tactile overshoot for creative/portfolio feel", "preview": {"motion": "spring"}},
        ],
    },
    {
        "dimension": "ux",
        "preference_key": "accessibility_contrast_priority",
        "prompt": "How should accessibility contrast & focus indicators be tuned?",
        "options": [
            {"value": "wcag_aaa_high_contrast", "label": "WCAG AAA + 2px Focus Ring", "subtitle": "7:1+ contrast and unmistakable keyboard focus", "preview": {"a11y": "AAA"}},
            {"value": "wcag_aa_balanced", "label": "WCAG AA Balanced (4.5:1+)", "subtitle": "Standard AA contrast with subtle focus cues", "preview": {"a11y": "AA"}},
        ],
    },
    {
        "dimension": "ux",
        "preference_key": "loading_experience",
        "prompt": "Which loading & empty-state experience feels best?",
        "options": [
            {"value": "structural_skeleton", "label": "Layout-Matched Skeleton", "subtitle": "Preserves spatial stability while fetching", "preview": {"load": "skeleton"}},
            {"value": "minimal_top_bar", "label": "Thin Top Progress Line", "subtitle": "Zero layout shift, quiet progress indicator", "preview": {"load": "bar"}},
            {"value": "guided_checklist", "label": "Guided Starter Checklist", "subtitle": "Actionable onboarding steps on empty screens", "preview": {"load": "checklist"}},
        ],
    },
]


def _bradley_terry_update(winner_score: float, loser_score: float, k: float = 0.35) -> tuple[float, float]:
    """Update latent Bradley-Terry strength scores after a pairwise comparison."""
    p_win = winner_score / max(winner_score + loser_score, 1e-6)
    delta = k * (1.0 - p_win)
    new_winner = min(5.0, winner_score * math.exp(delta))
    new_loser = max(0.2, loser_score * math.exp(-delta))
    return round(new_winner, 4), round(new_loser, 4)


def _get_dimension_options(preference_key: str) -> list[str]:
    for item in TRAINING_DIMENSIONS:
        if item["preference_key"] == preference_key:
            return [opt["value"] for opt in item.get("options", [])]
    return []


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
    """Record a pairwise comparison and update per-option Bradley-Terry scores, strength, and confidence."""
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

    known_opts = _get_dimension_options(preference_key)
    if pref is None:
        scores: dict[str, float] = {opt: 1.0 for opt in known_opts}
        w_score = scores.get(str(winner_value), 1.0)
        l_score = scores.get(str(loser_value), 1.0)
        new_w, new_l = _bradley_terry_update(w_score, l_score)
        scores[str(winner_value)] = new_w
        if str(loser_value) != str(winner_value):
            scores[str(loser_value)] = new_l
        pref = Preference(
            profile_id=profile.id,
            dimension=dimension,
            preference_key=preference_key,
            selected_value={"value": winner_value, "scores": scores},
            strength=0.62,
            confidence=0.52,
            category="contextual" if context_category else "explicit",
            source="pairwise",
            observation_count=1,
            scope=profile.scope_level,
            confirmation_status="confirmed",
            explanation=f"Selected '{winner_value}' over '{loser_value}' in pairwise comparison.",
            evidence=[f"Pairwise #1: {winner_value} > {loser_value}"],
            bt_score=new_w,
        )
        db.add(pref)
    else:
        existing_scores = {}
        if isinstance(pref.selected_value, dict):
            existing_scores = dict(pref.selected_value.get("scores") or {})
            prev_val = pref.selected_value.get("value")
        else:
            prev_val = pref.selected_value
        for opt in known_opts:
            existing_scores.setdefault(opt, 1.0)
        if prev_val is not None and str(prev_val) not in existing_scores:
            existing_scores[str(prev_val)] = float(pref.bt_score or 1.0)

        w_key = str(winner_value)
        l_key = str(loser_value)
        new_w, new_l = _bradley_terry_update(
            float(existing_scores.get(w_key, 1.0)),
            float(existing_scores.get(l_key, 1.0)),
        )
        existing_scores[w_key] = new_w
        if l_key != w_key:
            existing_scores[l_key] = new_l

        ranked = sorted(existing_scores.items(), key=lambda kv: kv[1], reverse=True)
        leader_val, leader_score = ranked[0]
        runner_up_score = ranked[1][1] if len(ranked) > 1 else 1.0
        margin = max(0.0, leader_score - runner_up_score)
        total_obs = pref.observation_count + 1

        # Uncertainty-aware confidence: grows with observations and clear score separation
        computed_conf = min(0.98, 0.35 + 0.12 * min(total_obs, 4) + 0.18 * min(margin, 1.0))
        computed_strength = min(1.0, 0.50 + 0.25 * min(leader_score / max(leader_score + runner_up_score, 1e-6), 1.0) + 0.05 * min(total_obs, 5))

        pref.selected_value = {"value": leader_val, "scores": existing_scores}
        pref.bt_score = round(leader_score, 4)
        pref.strength = round(computed_strength, 3)
        pref.confidence = round(computed_conf, 3)
        pref.observation_count = total_obs
        pref.source = "pairwise"
        evidence = list(pref.evidence or [])
        evidence.append(f"Pairwise #{total_obs}: {winner_value} > {loser_value}")
        pref.evidence = evidence[-10:]
        pref.explanation = (
            f"Learned from {total_obs} observation(s); "
            f"'{leader_val}' leads with Bradley-Terry score {pref.bt_score} (margin {round(margin, 2)})."
        )

    db.commit()
    db.refresh(pref)
    return pref


def get_next_training_pair(db: Session, profile_id: str) -> dict[str, Any]:
    """Select the most informative next comparison by prioritizing low-confidence dimensions and closest contenders."""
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
    opts = selected.get("options", [])
    pref = existing.get(selected["preference_key"])

    opt_a = opts[0] if len(opts) > 0 else None
    opt_b = opts[1] if len(opts) > 1 else None
    if pref and len(opts) >= 3:
        scores = pref.selected_value.get("scores", {}) if isinstance(pref.selected_value, dict) else {}
        # Pair the current leader against the strongest un-separated or least-tested challenger
        obs_count = pref.observation_count or 0
        sorted_opts = sorted(opts, key=lambda o: float(scores.get(o["value"], 1.0)), reverse=True)
        opt_a = sorted_opts[0]
        challenger_idx = 1 + (obs_count % (len(sorted_opts) - 1))
        opt_b = sorted_opts[challenger_idx]

    return {
        **selected,
        "option_a": opt_a,
        "option_b": opt_b,
        "current_confidence": round(lowest_conf if lowest_conf <= 1.0 else 0.0, 2),
        "reason": (
            "No observations recorded yet for this dimension."
            if lowest_conf == 0.0
            else f"Current confidence is {round(lowest_conf, 2)}; comparing top contender against challenger to reduce uncertainty."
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

    # Check if this same correction (matching preference_key & new_value) has appeared across >= 2 distinct contexts/projects
    matching_rows = (
        db.query(PreferenceFeedback)
        .filter(
            PreferenceFeedback.user_id == user_id,
            PreferenceFeedback.preference_key == preference_key,
            PreferenceFeedback.promoted_to_global.is_(False),
        )
        .all()
    )
    same_value_rows = [
        r for r in matching_rows if (r.new_value or {}).get("value") == new_value
    ]
    distinct_contexts = {r.project_id or r.id for r in same_value_rows}
    db.commit()

    suggest_promotion = (not promote_to_global) and (len(distinct_contexts) >= 2)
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
