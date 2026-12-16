from typing import Any, Optional

from app.engines.quality_engine import wcag_contrast_ratio

SURFACE_PALETTES: dict[str, dict[str, str]] = {
    "alabaster_vermilion": {
        "theme_mode": "light",
        "bg": "#f6f5f1",
        "surface": "#ffffff",
        "surface_elevated": "#eeece6",
        "border": "#dcd9d0",
        "text_primary": "#141413",
        "text_secondary": "#5f5d57",
        "accent": "#b83b0a",
        "accent_fg": "#ffffff",
        "danger": "#b91c1c",
        "success": "#1b6e42",
    },
    "nordic_sage": {
        "theme_mode": "light",
        "bg": "#eef1ee",
        "surface": "#f9faf8",
        "surface_elevated": "#e3e8e3",
        "border": "#cdd5cd",
        "text_primary": "#162620",
        "text_secondary": "#465951",
        "accent": "#2d6a4f",
        "accent_fg": "#ffffff",
        "danger": "#b91c1c",
        "success": "#1b6e42",
    },
    "obsidian_ice": {
        "theme_mode": "dark",
        "bg": "#0e0f12",
        "surface": "#16181d",
        "surface_elevated": "#1e222a",
        "border": "#2a2f3a",
        "text_primary": "#f3f4f6",
        "text_secondary": "#9ca3af",
        "accent": "#38bdf8",
        "accent_fg": "#082f49",
        "danger": "#f87171",
        "success": "#34d399",
    },
    "stark_monochrome": {
        "theme_mode": "dark",
        "bg": "#000000",
        "surface": "#0a0a0a",
        "surface_elevated": "#141414",
        "border": "#262626",
        "text_primary": "#ededed",
        "text_secondary": "#a3a3a3",
        "accent": "#ffffff",
        "accent_fg": "#000000",
        "danger": "#f87171",
        "success": "#34d399",
    },
}


def _category_weights(category: str) -> dict[str, float]:
    if category in ("developer_tool", "analytics", "productivity"):
        return {
            "personal_preference_alignment": 0.22,
            "project_suitability": 0.24,
            "workflow_usability": 0.22,
            "accessibility": 0.14,
            "reference_grounding": 0.10,
            "engineering_feasibility": 0.08,
        }
    if category in ("portfolio", "marketing"):
        return {
            "personal_preference_alignment": 0.28,
            "project_suitability": 0.20,
            "workflow_usability": 0.14,
            "accessibility": 0.14,
            "reference_grounding": 0.16,
            "engineering_feasibility": 0.08,
        }
    return {
        "personal_preference_alignment": 0.24,
        "project_suitability": 0.22,
        "workflow_usability": 0.20,
        "accessibility": 0.16,
        "reference_grounding": 0.10,
        "engineering_feasibility": 0.08,
    }


def detect_design_conflicts(
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
    candidate: dict[str, Any],
) -> list[dict[str, str]]:
    """Detect conflicts between personal preferences, project context, usability, and accessibility."""
    prefs = resolved_preferences.get("preferences", {})
    decisions = context_brief.get("effective_decisions", {})
    conflicts: list[dict[str, str]] = []

    density = candidate.get("density", "balanced")
    typo = candidate.get("typography_style", "geometric_sans")
    nav = candidate.get("navigation", "sidebar")
    a11y_target = decisions.get("accessibility_target", "WCAG_AA")
    colors = candidate.get("colors", {})

    if density == "compact" and typo == "editorial_serif":
        conflicts.append(
            {
                "code": "DENSITY_TYPOGRAPHY_CONFLICT",
                "severity": "medium",
                "conflict": "Compact data density vs. editorial serif typography",
                "resolution": "Use geometric sans / tabular mono for dense tables and metrics; reserve editorial serif strictly for top-level page headings.",
            }
        )

    if nav == "minimal" and context_brief.get("category") in ("developer_tool", "analytics", "saas"):
        conflicts.append(
            {
                "code": "MINIMALISM_VS_DISCOVERABILITY",
                "severity": "medium",
                "conflict": "Minimal navigation vs. multi-workflow discoverability",
                "resolution": "Pair minimal chrome with a persistent Cmd/Ctrl+K command palette and visible keyboard shortcut hints.",
            }
        )

    bg = colors.get("bg", "#0e0f12")
    fg = colors.get("text_primary", "#f3f4f6")
    contrast = wcag_contrast_ratio(bg, fg)
    required = 7.0 if a11y_target == "WCAG_AAA" else 4.5
    if contrast < required:
        conflicts.append(
            {
                "code": "PREFERENCE_VS_ACCESSIBILITY_CONTRAST",
                "severity": "high",
                "conflict": f"Palette contrast ({contrast}:1) is below {a11y_target} threshold ({required}:1)",
                "resolution": f"Adjust text_primary or bg luminance so contrast reaches >= {required}:1 without changing hue family.",
            }
        )

    if prefs.get("motion_intensity", {}).get("value") == "expressive_spring":
        conflicts.append(
            {
                "code": "ANIMATION_VS_REDUCED_MOTION",
                "severity": "low",
                "conflict": "Expressive spring motion preference vs. prefers-reduced-motion accessibility",
                "resolution": "Wrap spring transitions in @media (prefers-reduced-motion: no-preference) and fall back to 0ms opacity transitions.",
            }
        )

    return conflicts


def _build_concrete_recommendations(
    project_name: str,
    project_category: str,
    candidate: dict[str, Any],
    conflicts: list[dict[str, str]],
    resolved_preferences: dict[str, Any],
    references_used: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Produce structured, evidence-grounded design & engineering recommendations (no generic fluff)."""
    prefs = resolved_preferences.get("preferences", {})
    ref_titles = [r.get("title", "Reference") for r in references_used[:3]]
    ref_summary = ", ".join(ref_titles) if ref_titles else "category usability baselines"
    density = candidate["density"]
    nav = candidate["navigation"]
    typo = candidate["typography_style"]

    recs: list[dict[str, Any]] = [
        {
            "id": f"{candidate['id']}-hierarchy",
            "title": f"Structure {project_name} around a {candidate['layout_strategy']} with {density} information density",
            "problem": "Generic dashboards distribute equal visual weight across top-level metric cards, obscuring the primary user workflow.",
            "location": "Primary workspace shell & overview entry route",
            "why_problem": "Equal-weight cards increase cognitive load and interaction cost before users reach their core task.",
            "evidence": f"Grounded in {ref_summary} and user preference profile ({candidate['preference_match_summary']}).",
            "proposed_change": (
                f"Organize the viewport into a compact summary strip, a dominant primary workspace ({candidate['layout_strategy']}), "
                f"and {nav} navigation with {candidate['spacing_unit_px']}px grid rhythm."
            ),
            "why_better": "Establishes unmistakable visual hierarchy while preserving scannable metrics.",
            "preferences_satisfied": [
                k for k in ("surface_philosophy", "layout_architecture", "navigation_style", "data_display_grammar") if k in prefs
            ],
            "requirements_satisfied": [project_category, f"density:{density}"],
            "trade_offs": (
                "Higher initial information density requires strict hairline borders and tabular numerals to avoid clutter."
                if density == "compact"
                else "More generous whitespace reduces above-the-fold row count."
            ),
            "implementation_steps": [
                f"Apply CSS grid with {candidate['spacing_unit_px']}px base spacing unit and {candidate['radius_px']}px container radius.",
                f"Mount {nav} navigation landmark with skip-to-content link and keyboard focus ring.",
                "Use tabular-nums on numeric columns and limit primary CTAs per view to <= 2.",
            ],
            "verification_criteria": "Verify zero horizontal overflow at 1280px and 375px, and <= 2 clicks to reach primary workflow.",
            "confidence": candidate["confidence"],
        },
        {
            "id": f"{candidate['id']}-typography-contrast",
            "title": f"Enforce {typo} hierarchy with verified {candidate['contrast_ratio']}:1 contrast",
            "problem": "Unconstrained font pairings and low-contrast muted text degrade scannability in real workflows.",
            "location": "Global typography scale & semantic color tokens",
            "why_problem": "Weak typographic contrast forces users to scan headings and body copy at similar visual weights.",
            "evidence": f"Measured primary contrast {candidate['contrast_ratio']}:1 against {candidate['accessibility_target']} target.",
            "proposed_change": (
                f"Pair {candidate['fonts']['heading']} headings (scale {candidate['scale_ratio']}) with "
                f"{candidate['fonts']['body']} body copy and {candidate['fonts']['mono']} for metrics/tokens."
            ),
            "why_better": "Separates editorial/section hierarchy from dense operational values.",
            "preferences_satisfied": [k for k in ("typography_style", "accessibility_contrast_priority") if k in prefs],
            "requirements_satisfied": [candidate["accessibility_target"]],
            "trade_offs": "Requires loading 2-3 font families cleanly with system fallbacks to prevent layout shift.",
            "implementation_steps": [
                "Bind --pui-font-heading, --pui-font-sans, and --pui-font-mono in root CSS variables.",
                "Apply font-variant-numeric: tabular-nums on tables, KPIs, and badges.",
            ],
            "verification_criteria": f"Automated WCAG check confirms >= {7.0 if candidate['accessibility_target'] == 'WCAG_AAA' else 4.5}:1 normal text contrast.",
            "confidence": "STRONG_EVIDENCE",
        },
    ]

    for idx, conflict in enumerate(conflicts):
        recs.append(
            {
                "id": f"{candidate['id']}-conflict-{idx}",
                "title": f"Resolve {conflict['conflict']}",
                "problem": conflict["conflict"],
                "location": "Cross-dimension design contract",
                "why_problem": "Unresolved preference-vs-context conflicts produce inconsistent or inaccessible UI.",
                "evidence": f"Detected by conflict rule {conflict['code']} (severity: {conflict['severity']}).",
                "proposed_change": conflict["resolution"],
                "why_better": "Preserves user taste while satisfying objective usability and accessibility.",
                "preferences_satisfied": [],
                "requirements_satisfied": [conflict["code"]],
                "trade_offs": "Constrains pure stylistic expression in favor of functional clarity.",
                "implementation_steps": [conflict["resolution"]],
                "verification_criteria": f"Re-run contract and rendered DOM audit to confirm {conflict['code']} is resolved.",
                "confidence": "STRONG_EVIDENCE" if conflict["severity"] == "high" else "CONTEXT_DEPENDENT",
            }
        )

    return recs


def generate_design_candidates(
    project_name: str,
    project_category: str,
    framework: str,
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
    references: Optional[list[dict[str, Any]]] = None,
    composed_dna: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Generate 3 distinct, ranked design directions with transparent multi-objective scores,
    conflict detection, trade-offs, and actionable engineering recommendations.
    """
    prefs = resolved_preferences.get("preferences", {})
    decisions = context_brief.get("effective_decisions", {})
    refs = references or []
    weights = _category_weights(project_category)

    surface_pref = prefs.get("surface_philosophy", {}).get("value")
    if surface_pref in SURFACE_PALETTES:
        base_palette = dict(SURFACE_PALETTES[surface_pref])
    elif decisions.get("theme_mode", "dark") == "dark":
        base_palette = dict(SURFACE_PALETTES["obsidian_ice"])
    else:
        base_palette = dict(SURFACE_PALETTES["alabaster_vermilion"])

    if composed_dna and composed_dna.get("colors"):
        dna_colors = composed_dna["colors"]
        if dna_colors.get("accent"):
            base_palette["accent"] = dna_colors["accent"]
        if dna_colors.get("background") and dna_colors.get("theme_mode") == base_palette["theme_mode"]:
            base_palette["bg"] = dna_colors["background"]

    alt_palette = dict(
        SURFACE_PALETTES["alabaster_vermilion"] if base_palette["theme_mode"] == "dark" else SURFACE_PALETTES["obsidian_ice"]
    )

    typo_pref = decisions.get("typography", "geometric_sans")
    a11y_target = decisions.get("accessibility_target", "WCAG_AA")

    def _font_bundle(style: str) -> dict[str, str]:
        if "serif" in style:
            return {
                "heading": "Instrument Serif, Newsreader, Georgia, serif",
                "body": "Inter, system-ui, sans-serif",
                "mono": "JetBrains Mono, ui-monospace, monospace",
            }
        if "mono" in style:
            return {
                "heading": "JetBrains Mono, ui-monospace, monospace",
                "body": "Inter, system-ui, sans-serif",
                "mono": "JetBrains Mono, ui-monospace, monospace",
            }
        return {
            "heading": "Inter, system-ui, sans-serif",
            "body": "Inter, system-ui, sans-serif",
            "mono": "JetBrains Mono, ui-monospace, monospace",
        }

    raw_candidates = [
        {
            "id": "direction_a_precision",
            "name": "Precision Analytical Workspace",
            "summary": "High-density structured interface with hairline borders, keyboard-first navigation, and tabular metrics.",
            "density": "compact",
            "layout_strategy": "ide_workbench" if project_category == "developer_tool" else "split_inspector",
            "navigation": "sidebar" if decisions.get("navigation") != "command_palette" else "command_palette",
            "typography_style": typo_pref if "serif" not in str(typo_pref) else "geometric_sans",
            "radius_px": 4,
            "spacing_unit_px": 4,
            "scale_ratio": 1.15,
            "colors": dict(base_palette),
            "accessibility_target": a11y_target,
            "trade_offs": "Maximizes visible data and keyboard speed; less editorial breathing room.",
        },
        {
            "id": "direction_b_balanced",
            "name": "Balanced Structured Studio",
            "summary": "Balanced density pairing your preferred surface palette with clear master-detail hierarchy and progressive disclosure.",
            "density": decisions.get("density", "balanced"),
            "layout_strategy": decisions.get("layout_strategy", "split_inspector"),
            "navigation": decisions.get("navigation", "sidebar"),
            "typography_style": typo_pref,
            "radius_px": 6,
            "spacing_unit_px": 8,
            "scale_ratio": 1.2,
            "colors": dict(base_palette),
            "accessibility_target": a11y_target,
            "trade_offs": "Strong all-around balance between scannability and approachability; fewer simultaneous columns than compact mode.",
        },
        {
            "id": "direction_c_editorial",
            "name": "Editorial Focused Canvas",
            "summary": "Calm, typography-led interface with generous spacing, top-bar navigation, and narrative callouts.",
            "density": "spacious",
            "layout_strategy": "focused_canvas",
            "navigation": "top_bar",
            "typography_style": "editorial_serif" if project_category in ("ai_research", "portfolio", "marketing") else typo_pref,
            "radius_px": 8,
            "spacing_unit_px": 8,
            "scale_ratio": 1.25,
            "colors": alt_palette,
            "accessibility_target": a11y_target,
            "trade_offs": "Reduces visual fatigue and elevates storytelling; lower simultaneous data density for power-user tables.",
        },
    ]

    evaluated: list[dict[str, Any]] = []
    for cand in raw_candidates:
        cand["fonts"] = _font_bundle(cand["typography_style"])
        contrast = wcag_contrast_ratio(cand["colors"]["bg"], cand["colors"]["text_primary"])
        cand["contrast_ratio"] = contrast

        # Score each dimension transparently (0-100)
        pref_matches = 0
        pref_checks = 0
        for key, target_val in [
            ("typography_style", cand["typography_style"]),
            ("navigation_style", cand["navigation"]),
        ]:
            if key in prefs:
                pref_checks += 1
                if prefs[key].get("value") == target_val:
                    pref_matches += 1
        if "surface_philosophy" in prefs:
            pref_checks += 1
            if cand["colors"]["theme_mode"] == base_palette["theme_mode"]:
                pref_matches += 1

        pref_score = 72.0 if pref_checks == 0 else round(55.0 + 45.0 * (pref_matches / pref_checks), 1)
        cand["preference_match_summary"] = (
            f"{pref_matches}/{pref_checks} trained dimensions aligned" if pref_checks else "baseline profile"
        )

        # Project suitability
        ideal_density = "compact" if project_category in ("developer_tool", "analytics", "productivity") else "spacious" if project_category in ("portfolio", "marketing", "ai_research") else "balanced"
        suit_score = 94.0 if cand["density"] == ideal_density else 82.0 if cand["density"] == "balanced" else 64.0

        # Workflow usability
        usability_score = 90.0 if cand["navigation"] in ("sidebar", "command_palette") and project_category in ("developer_tool", "analytics", "saas", "productivity") else 84.0

        # Accessibility
        req_contrast = 7.0 if a11y_target == "WCAG_AAA" else 4.5
        a11y_score = 96.0 if contrast >= 7.0 else 86.0 if contrast >= req_contrast else 55.0

        # Reference grounding
        ref_score = 88.0 if refs else 68.0

        # Engineering feasibility
        eng_score = 94.0 if framework in ("nextjs", "react", "html_css") else 86.0

        dim_scores = {
            "personal_preference_alignment": pref_score,
            "project_suitability": suit_score,
            "workflow_usability": usability_score,
            "accessibility": a11y_score,
            "reference_grounding": ref_score,
            "engineering_feasibility": eng_score,
        }
        overall = round(sum(dim_scores[k] * weights[k] for k in weights), 1)

        conflicts = detect_design_conflicts(resolved_preferences, context_brief, cand)
        if conflicts:
            overall = round(max(40.0, overall - 4.0 * len([c for c in conflicts if c["severity"] == "high"])), 1)

        confidence = "STRONG_EVIDENCE" if refs and pref_checks >= 2 else "MODERATE_EVIDENCE" if (refs or pref_checks >= 1) else "CONTEXT_DEPENDENT"
        cand["confidence"] = confidence
        cand["overall_score"] = overall
        cand["dimension_scores"] = dim_scores
        cand["conflicts"] = conflicts
        cand["recommendations"] = _build_concrete_recommendations(
            project_name=project_name,
            project_category=project_category,
            candidate=cand,
            conflicts=conflicts,
            resolved_preferences=resolved_preferences,
            references_used=refs,
        )
        evaluated.append(cand)

    ranked = sorted(evaluated, key=lambda c: c["overall_score"], reverse=True)
    top_score = ranked[0]["overall_score"]
    for idx, cand in enumerate(ranked):
        if idx == 0:
            cand["selected"] = True
            cand["rejection_reason"] = None
        else:
            cand["selected"] = False
            cand["rejection_reason"] = (
                f"Scored {cand['overall_score']} vs top direction {top_score}; "
                f"{cand['trade_offs']}"
            )

    return {
        "recommended_direction": ranked[0],
        "candidates": ranked,
        "scoring_weights": weights,
        "references_considered": [{"id": r.get("id"), "title": r.get("title")} for r in refs],
    }
