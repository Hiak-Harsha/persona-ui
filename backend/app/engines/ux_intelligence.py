from typing import Any


def build_ux_specification(
    project_category: str,
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
) -> dict[str, Any]:
    """Generate structured UX behavior, workflow, and accessibility rules separate from visual styling."""
    prefs = resolved_preferences.get("preferences", {})
    editing_pref = prefs.get("editing_pattern", {}).get("value", "inline_editing")
    nav_pref = context_brief.get("effective_decisions", {}).get("navigation", "sidebar")
    keyboard_first = context_brief.get("effective_decisions", {}).get("keyboard_first", False)
    is_consumer = project_category in ("portfolio", "marketing", "ecommerce")

    return {
        "navigation_architecture": {
            "primary_pattern": nav_pref,
            "command_palette": keyboard_first or nav_pref == "command_palette",
            "breadcrumbs": project_category in ("developer_tool", "analytics", "saas"),
            "skip_to_content_link": True,
        },
        "interaction_conventions": {
            "record_editing": editing_pref,
            "prefer_inline_over_modal": editing_pref == "inline_editing",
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
            "empty_state": "Must include clear explanation and primary next action; never blank.",
            "loading_state": "Use structural skeleton matching layout density; avoid full-screen spinners.",
            "error_state": "Inline actionable recovery with retry and aria-live='assertive'; never swallow errors.",
        },
        "responsive_interaction": {
            "touch_target_min_px": 44,
            "mobile_navigation": "collapsible_drawer",
            "table_overflow": "horizontal_scroll_with_sticky_first_column",
        },
        "accessibility_rules": {
            "wcag_target": context_brief.get("effective_decisions", {}).get("accessibility_target", "WCAG_AA"),
            "min_contrast_normal_text": 4.5,
            "min_contrast_large_text": 3.0,
            "focus_ring": "Visible 2px high-contrast :focus-visible outline on all interactive elements.",
            "aria_landmarks": ["banner", "navigation", "main"],
            "aria_live_regions": "Use aria-live='polite' for async status updates.",
            "modal_focus_trap": True,
            "reduced_motion": "Respect prefers-reduced-motion: reduce.",
        },
    }
