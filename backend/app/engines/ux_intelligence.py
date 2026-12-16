from typing import Any


def build_ux_specification(
    project_category: str,
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
) -> dict[str, Any]:
    """Generate structured UX behavior, workflow, and accessibility rules separate from visual styling."""
    prefs = resolved_preferences.get("preferences", {})
    decisions = context_brief.get("effective_decisions", {})
    editing_pref = (
        prefs.get("editing_pattern", {}).get("value")
        or prefs.get("ux_micro_experience", {}).get("value")
        or decisions.get("ux_micro_experience")
        or "inline_editing"
    )
    nav_pref = decisions.get("navigation", "sidebar")
    keyboard_first = decisions.get("keyboard_first", False) or editing_pref == "keyboard_first"
    wcag_target = decisions.get("accessibility_target", "WCAG_AA")
    if prefs.get("accessibility_contrast_priority", {}).get("value") == "wcag_aaa_high_contrast":
        wcag_target = "WCAG_AAA"
    loading_pref = prefs.get("loading_experience", {}).get("value", "structural_skeleton")
    data_grammar = prefs.get("data_display_grammar", {}).get("value", "tabular_ledger")
    is_consumer = project_category in ("portfolio", "marketing", "ecommerce")

    loading_rule_map = {
        "structural_skeleton": "Use structural skeleton matching layout density; avoid full-screen spinners.",
        "minimal_top_bar": "Use thin top progress indicator with zero layout shift.",
        "guided_checklist": "Use progressive checklist with contextual status steps.",
    }
    min_normal_contrast = 7.0 if wcag_target == "WCAG_AAA" else 4.5
    min_large_contrast = 4.5 if wcag_target == "WCAG_AAA" else 3.0

    return {
        "navigation_architecture": {
            "primary_pattern": nav_pref,
            "command_palette": keyboard_first or nav_pref == "command_palette",
            "breadcrumbs": project_category in ("developer_tool", "analytics", "saas", "productivity"),
            "skip_to_content_link": True,
        },
        "interaction_conventions": {
            "record_editing": editing_pref,
            "prefer_inline_over_modal": editing_pref in ("inline_editing", "keyboard_first"),
            "data_display_grammar": data_grammar,
            "undo_support": "Toast with Undo for destructive actions; confirm modal only for irreversible deletes.",
            "keyboard_shortcuts_enabled": keyboard_first,
            "shortcut_map": (
                {"command_palette": "Mod+K", "search": "/", "save": "Mod+S", "close": "Escape"}
                if keyboard_first
                else {"close": "Escape"}
            ),
        },
        "cognitive_load_and_discoverability": {
            "discoverability_mode": "visual_labels_and_hints" if is_consumer else "compact_labels_with_tooltips",
            "progressive_disclosure": True,
            "max_primary_actions_per_view": 2,
        },
        "state_requirements": {
            "empty_state": (
                "Guided starter checklist with primary next action; never blank."
                if loading_pref == "guided_checklist"
                else "Must include clear explanation and primary next action; never blank."
            ),
            "loading_state": loading_rule_map.get(loading_pref, loading_rule_map["structural_skeleton"]),
            "error_state": "Inline actionable recovery with retry and aria-live='assertive'; never swallow errors.",
        },
        "responsive_interaction": {
            "touch_target_min_px": 44,
            "mobile_navigation": "collapsible_drawer",
            "table_overflow": "horizontal_scroll_with_sticky_first_column",
        },
        "accessibility_rules": {
            "wcag_target": wcag_target,
            "min_contrast_normal_text": min_normal_contrast,
            "min_contrast_large_text": min_large_contrast,
            "focus_ring": "Visible 2px high-contrast :focus-visible outline on all interactive elements.",
            "aria_landmarks": ["banner", "navigation", "main"],
            "aria_live_regions": "Use aria-live='polite' for async status updates.",
            "modal_focus_trap": True,
            "reduced_motion": "Respect prefers-reduced-motion: reduce.",
        },
    }
