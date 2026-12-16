from typing import Any

CATEGORY_BASELINES: dict[str, dict[str, Any]] = {
    "developer_tool": {
        "recommended_density": "compact",
        "recommended_navigation": "sidebar_with_command_palette",
        "recommended_typography": "geometric_sans_with_mono",
        "keyboard_first": True,
        "layout_strategy": "multi_pane_workspace",
        "rationale": "Developer tools prioritize high information density, keyboard shortcuts, and fast context switching.",
    },
    "ai_research": {
        "recommended_density": "spacious",
        "recommended_navigation": "top_bar_with_outline",
        "recommended_typography": "editorial_serif_plus_sans",
        "keyboard_first": False,
        "layout_strategy": "focused_reading_and_canvas",
        "rationale": "AI research interfaces require calm visual hierarchy, generous whitespace for long-form reasoning, and clear data visualization.",
    },
    "portfolio": {
        "recommended_density": "spacious",
        "recommended_navigation": "minimal_top_bar",
        "recommended_typography": "expressive_editorial",
        "keyboard_first": False,
        "layout_strategy": "asymmetric_storytelling_grid",
        "rationale": "Portfolios benefit from expressive typography, intentional negative space, and visual storytelling rather than dashboard chrome.",
    },
    "analytics": {
        "recommended_density": "compact",
        "recommended_navigation": "sidebar",
        "recommended_typography": "geometric_sans_tabular_nums",
        "keyboard_first": True,
        "layout_strategy": "structured_kpi_and_drilldown_grid",
        "rationale": "Analytics dashboards require tabular-num alignment, clear visual hierarchy, and scannable data density.",
    },
    "saas": {
        "recommended_density": "balanced",
        "recommended_navigation": "sidebar",
        "recommended_typography": "geometric_sans",
        "keyboard_first": False,
        "layout_strategy": "header_plus_sidebar_workspace",
        "rationale": "SaaS applications balance discoverable controls for new users with efficient workflows for daily users.",
    },
    "productivity": {
        "recommended_density": "compact",
        "recommended_navigation": "sidebar_with_command_palette",
        "recommended_typography": "geometric_sans",
        "keyboard_first": True,
        "layout_strategy": "split_master_detail_workspace",
        "rationale": "Productivity tools benefit from fast keyboard triage, inline editing, and low-chrome list/detail views.",
    },
    "ecommerce": {
        "recommended_density": "balanced",
        "recommended_navigation": "top_bar",
        "recommended_typography": "geometric_sans",
        "keyboard_first": False,
        "layout_strategy": "catalog_grid_with_sticky_checkout",
        "rationale": "E-commerce prioritizes clear visual hierarchy, trustworthy pricing legibility, and low-friction checkout.",
    },
    "marketing": {
        "recommended_density": "spacious",
        "recommended_navigation": "minimal_top_bar",
        "recommended_typography": "editorial_serif_plus_sans",
        "keyboard_first": False,
        "layout_strategy": "narrative_section_flow",
        "rationale": "Marketing sites rely on clear narrative pacing, expressive typography, and focused conversion CTAs.",
    },
    "mobile": {
        "recommended_density": "balanced",
        "recommended_navigation": "bottom_tab_bar",
        "recommended_typography": "geometric_sans",
        "keyboard_first": False,
        "layout_strategy": "single_column_thumb_zone",
        "rationale": "Mobile interfaces require 44px+ touch targets, bottom-anchored primary actions, and shallow navigation.",
    },
}

# Deterministic weighted domain-signal rules: (keywords, dimension, preference_key, value, weight, rationale)
DOMAIN_SIGNAL_RULES: list[tuple[tuple[str, ...], str, str, str, float, str]] = [
    (
        ("log", "logs", "telemetry", "metrics", "monitor", "cli", "terminal", "ide", "kubernetes", "debug", "table", "grid"),
        "visual",
        "information_density",
        "compact",
        0.88,
        "High-frequency operational/monitoring keywords detected; compact density maximizes scannable data per viewport.",
    ),
    (
        ("log", "logs", "cli", "ide", "code", "developer", "shortcut", "fast", "power user", "search", "filter"),
        "ux",
        "keyboard_first_navigation",
        "keyboard_first",
        0.9,
        "Power-user/developer workflow signals detected; keyboard-first navigation (⌘K, /) accelerates task completion.",
    ),
    (
        ("research", "paper", "essay", "reading", "article", "knowledge", "notes", "editorial", "writing", "llm", "reasoning"),
        "visual",
        "typography_style",
        "editorial_serif",
        0.84,
        "Long-form reading/research signals detected; editorial serif headings improve typographic hierarchy and reading comfort.",
    ),
    (
        ("research", "paper", "portfolio", "story", "showcase", "gallery", "editorial", "calm", "minimal"),
        "visual",
        "information_density",
        "spacious",
        0.82,
        "Editorial/showcase signals detected; spacious layout prevents visual fatigue and highlights primary content.",
    ),
    (
        ("healthcare", "patient", "medical", "finance", "banking", "compliance", "wcag", "accessibility", "public", "government"),
        "ux",
        "accessibility_contrast_priority",
        "wcag_aaa_high_contrast",
        0.94,
        "High-trust/accessibility-critical domain keywords detected; enforcing WCAG AAA contrast and high-visibility focus rings.",
    ),
    (
        ("healthcare", "patient", "banking", "payment", "billing", "checkout", "consumer", "onboarding", "public"),
        "ux",
        "feedback_and_undo",
        "explicit_confirm_modal",
        0.85,
        "High-consequence or consumer-facing workflow detected; explicit confirmation prevents accidental irreversible actions.",
    ),
    (
        ("search", "filter", "catalog", "inventory", "table", "crm", "issue", "ticket", "list"),
        "ux",
        "search_and_filtering",
        "instant_inline_filter",
        0.86,
        "List/catalog management signals detected; instant inline filtering outperforms modal-only search.",
    ),
    (
        ("form", "wizard", "signup", "checkout", "intake", "application", "survey"),
        "ux",
        "form_validation_timing",
        "realtime_inline",
        0.84,
        "Data-entry workflow detected; real-time inline validation reduces submission errors.",
    ),
]


def calculate_recommended_preferences(
    name: str,
    category: str,
    description: str,
    target_users: str,
    functional_requirements: list[str],
    resolved_preferences: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Deterministic, explainable recommendation model fusing:
      score = 0.45 * domain_signal + 0.30 * category_prior + 0.25 * user_preference_alignment
    """
    corpus = " ".join([name, description, target_users, *functional_requirements]).lower()
    prefs = resolved_preferences.get("preferences", {})
    baseline = CATEGORY_BASELINES.get(category, CATEGORY_BASELINES["saas"])

    candidates: dict[str, dict[str, Any]] = {}

    for keywords, dimension, key, value, signal_weight, rationale in DOMAIN_SIGNAL_RULES:
        matched = [kw for kw in keywords if kw in corpus]
        if not matched:
            continue

        # Category prior alignment
        cat_prior = 0.5
        if key == "information_density" and value == baseline["recommended_density"]:
            cat_prior = 0.9
        elif key == "keyboard_first_navigation" and ((value == "keyboard_first") == baseline["keyboard_first"]):
            cat_prior = 0.9

        # User Bradley-Terry / explicit preference alignment
        user_pref = prefs.get(key)
        user_align = 0.5
        if user_pref:
            user_align = 0.95 if user_pref.get("value") == value else 0.25

        # Signal strength scales slightly with number of matched domain keywords
        scaled_signal = min(0.98, signal_weight + 0.03 * max(0, len(matched) - 1))
        score = round(0.45 * scaled_signal + 0.30 * cat_prior + 0.25 * user_align, 3)

        existing = candidates.get(key)
        if existing is None or score > existing["calculated_score"]:
            candidates[key] = {
                "dimension": dimension,
                "preference_key": key,
                "recommended_value": value,
                "calculated_score": score,
                "matched_signals": matched[:5],
                "matches_user_profile": bool(user_pref and user_pref.get("value") == value),
                "reason": f"{rationale} (Matched: {', '.join(matched[:4])})",
            }

    # Always include category baseline density if no density rule matched
    if "information_density" not in candidates:
        rec_density = baseline["recommended_density"]
        user_pref = prefs.get("information_density")
        candidates["information_density"] = {
            "dimension": "visual",
            "preference_key": "information_density",
            "recommended_value": rec_density,
            "calculated_score": 0.78,
            "matched_signals": [category],
            "matches_user_profile": bool(user_pref and user_pref.get("value") == rec_density),
            "reason": f"Derived from '{category}' category baseline.",
        }

    ranked = sorted(candidates.values(), key=lambda x: x["calculated_score"], reverse=True)
    return ranked


def generate_project_brief(
    name: str,
    category: str,
    description: str,
    target_users: str,
    functional_requirements: list[str],
    data_density_requirement: str,
    accessibility_level: str,
    resolved_preferences: dict[str, Any],
) -> dict[str, Any]:
    """Generate a Project Design Brief combining Project Context with Personal Preferences without blind overfitting."""
    baseline = CATEGORY_BASELINES.get(category, CATEGORY_BASELINES["saas"])
    prefs = resolved_preferences.get("preferences", {})

    recommended_prefs = calculate_recommended_preferences(
        name=name,
        category=category,
        description=description,
        target_users=target_users,
        functional_requirements=functional_requirements,
        resolved_preferences=resolved_preferences,
    )

    # Map trained surface_philosophy / layout_architecture when explicit overrides aren't set
    surface_pref = prefs.get("surface_philosophy", {}).get("value")
    layout_pref = prefs.get("layout_architecture", {}).get("value")
    layout_to_density = {
        "ide_workbench": "compact",
        "split_inspector": "balanced",
        "bento_editorial": "balanced",
        "focused_canvas": "spacious",
    }
    surface_to_theme = {
        "obsidian_ice": "dark",
        "stark_monochrome": "dark",
        "alabaster_vermilion": "light",
        "nordic_sage": "light",
    }

    user_density = prefs.get("information_density", {}).get("value") or layout_to_density.get(layout_pref)
    effective_density = data_density_requirement or user_density or baseline["recommended_density"]
    adaptations: list[str] = []

    if user_density and user_density != baseline["recommended_density"] and data_density_requirement:
        adaptations.append(
            f"Your profile leans '{user_density}', but '{category}' projects typically work best with "
            f"'{baseline['recommended_density']}'. Using '{effective_density}' for this project without altering your global profile."
        )

    theme_mode = (
        prefs.get("theme_mode", {}).get("value")
        or surface_to_theme.get(surface_pref)
        or ("dark" if category in ("developer_tool", "analytics") else "light")
    )
    nav_style = prefs.get("navigation_style", {}).get("value") or baseline["recommended_navigation"]
    typography = prefs.get("typography_style", {}).get("value") or baseline["recommended_typography"]
    ux_micro = prefs.get("ux_micro_experience", {}).get("value") or prefs.get("editing_pattern", {}).get("value") or "inline_editing"
    motion = prefs.get("motion_intensity", {}).get("value") or "crisp_150ms"
    data_grammar = prefs.get("data_display_grammar", {}).get("value") or "tabular_ledger"
    loading_exp = prefs.get("loading_experience", {}).get("value") or "structural_skeleton"
    keyboard_first = baseline["keyboard_first"] or ux_micro == "keyboard_first" or nav_style == "command_palette"

    effective_a11y = accessibility_level
    if prefs.get("accessibility_contrast_priority", {}).get("value") == "wcag_aaa_high_contrast" and effective_a11y == "WCAG_AA":
        effective_a11y = "WCAG_AAA"
        adaptations.append("Upgraded accessibility target to WCAG_AAA based on your accessibility_contrast_priority preference.")

    # Apply top domain-signal recommendations when user didn't explicitly lock the dimension
    for rec in recommended_prefs:
        if rec.get("calculated_score", 0.0) < 0.78:
            continue
        dim = rec.get("dimension")
        val = rec.get("recommended_value")
        if dim == "accessibility_contrast_priority" and val == "wcag_aaa_high_contrast" and effective_a11y != "WCAG_AAA":
            effective_a11y = "WCAG_AAA"
            adaptations.append(f"Domain signals ({', '.join(rec.get('matched_signals', []))}) elevated accessibility target to WCAG_AAA.")
        elif dim == "ux_micro_experience" and val == "keyboard_first_navigation" and not keyboard_first:
            keyboard_first = True
            adaptations.append(f"Domain signals ({', '.join(rec.get('matched_signals', []))}) enabled keyboard-first navigation.")
        elif dim == "typography_style" and not prefs.get("typography_style", {}).get("value"):
            typography = val

    return {
        "project_name": name,
        "category": category,
        "target_users": target_users or "General software users",
        "layout_strategy": layout_pref or baseline["layout_strategy"],
        "rationale": baseline["rationale"],
        "effective_decisions": {
            "theme_mode": theme_mode,
            "surface_philosophy": surface_pref,
            "density": effective_density,
            "navigation": nav_style,
            "typography": typography,
            "ux_micro_experience": ux_micro,
            "data_display_grammar": data_grammar,
            "motion_intensity": motion,
            "loading_experience": loading_exp,
            "keyboard_first": keyboard_first,
            "accessibility_target": effective_a11y,
        },
        "context_adaptations": adaptations,
        "recommended_preferences": recommended_prefs,
        "key_workflows": functional_requirements[:6] if functional_requirements else ["Primary workspace", "Search & filter", "Settings"],
    }
