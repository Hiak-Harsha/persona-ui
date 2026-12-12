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
}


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

    # Determine if user's global density preference conflicts with project category needs
    user_density = prefs.get("information_density", {}).get("value")
    effective_density = data_density_requirement or baseline["recommended_density"]
    adaptations: list[str] = []

    if user_density and user_density != baseline["recommended_density"]:
        adaptations.append(
            f"Your profile leans '{user_density}', but '{category}' projects typically work best with "
            f"'{baseline['recommended_density']}'. Using '{effective_density}' for this project without altering your global profile."
        )

    theme_mode = prefs.get("theme_mode", {}).get("value", "dark" if category in ("developer_tool", "analytics") else "light")
    nav_style = prefs.get("navigation_style", {}).get("value", baseline["recommended_navigation"])

    return {
        "project_name": name,
        "category": category,
        "target_users": target_users or "General software users",
        "layout_strategy": baseline["layout_strategy"],
        "rationale": baseline["rationale"],
        "effective_decisions": {
            "theme_mode": theme_mode,
            "density": effective_density,
            "navigation": nav_style,
            "typography": baseline["recommended_typography"],
            "keyboard_first": baseline["keyboard_first"],
            "accessibility_target": accessibility_level,
        },
        "context_adaptations": adaptations,
        "key_workflows": functional_requirements[:6] if functional_requirements else ["Primary workspace", "Search & filter", "Settings"],
    }
