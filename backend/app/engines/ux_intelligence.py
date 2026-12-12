from typing import Any


def build_ux_specification(
    project_category: str,
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
) -> dict[str, Any]:
    """Generate structured UX behavior rules separate from visual styling."""
    prefs = resolved_preferences.get("preferences", {})
    editing_pref = prefs.get("editing_pattern", {}).get("value", "inline_editing")
    nav_pref = context_brief.get("effective_decisions", {}).get("navigation", "sidebar")
    keyboard_first = context_brief.get("effective_decisions", {}).get("keyboard_first", False)

    return {
        "navigation_architecture": {
            "primary_pattern": nav_pref,
            "command_palette": keyboard_first or nav_pref == "command_palette",
            "breadcrumbs": project_category in ("developer_tool", "analytics", "saas"),
        },
        "interaction_conventions": {
            "record_editing": editing_pref,
            "prefer_inline_over_modal": editing_pref == "inline_editing",
            "keyboard_shortcuts_enabled": keyboard_first,
            "shortcut_map": {"command_palette": "Mod+K", "search": "/", "save": "Mod+S"} if keyboard_first else {},
        },
        "state_requirements": {
            "empty_state": "Must include clear explanation and primary next action; never blank.",
            "loading_state": "Use structural skeleton matching layout density; avoid full-screen spinners.",
            "error_state": "Inline actionable recovery with retry; never swallow errors silently.",
        },
        "accessibility_rules": {
            "wcag_target": context_brief.get("effective_decisions", {}).get("accessibility_target", "WCAG_AA"),
            "min_contrast_normal_text": 4.5,
            "min_contrast_large_text": 3.0,
            "focus_ring": "Visible 2px high-contrast focus indicator on all interactive elements.",
            "reduced_motion": "Respect prefers-reduced-motion: reduce.",
        },
    }
