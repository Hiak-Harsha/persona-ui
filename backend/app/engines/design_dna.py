from typing import Any


def build_design_dna(
    source_type: str,
    extracted: dict[str, Any],
    category: str = "web_app",
) -> dict[str, Any]:
    """Convert raw extracted reference signals into a validated, composable Design DNA payload."""
    theme_mode = extracted.get("theme_mode", "dark")
    bg_hex = extracted.get("background_hex") or ("#0f1115" if theme_mode == "dark" else "#f8fafc")
    accent_hex = extracted.get("accent_hex") or (
        extracted.get("colors_detected", [None])[0] if extracted.get("colors_detected") else "#2563eb"
    )
    density = extracted.get("estimated_density", "balanced")
    nav_pattern = extracted.get("navigation_pattern", "sidebar" if category in ("developer_tool", "analytics") else "top_bar")
    typo_style = extracted.get("typography_style", "geometric_sans")

    is_screenshot = source_type == "screenshot"

    color_system = {
        "theme_mode": theme_mode,
        "background": bg_hex,
        "surface": "#161920" if theme_mode == "dark" else "#ffffff",
        "text_primary": "#f1f5f9" if theme_mode == "dark" else "#0f172a",
        "accent": accent_hex,
        "palette": extracted.get("palette", []),
    }

    detected_fonts = extracted.get("fonts_detected", [])
    heading_font = (
        detected_fonts[0]
        if detected_fonts
        else "Newsreader, Georgia, serif"
        if typo_style == "editorial_serif"
        else "JetBrains Mono, monospace"
        if typo_style == "technical_mono"
        else "Inter, system-ui, sans-serif"
    )
    body_font = detected_fonts[1] if len(detected_fonts) > 1 else (detected_fonts[0] if detected_fonts else "Inter, system-ui, sans-serif")

    typography_system = {
        "style": typo_style,
        "heading_font": heading_font,
        "body_font": body_font,
        "scale_ratio": 1.25 if density == "spacious" else 1.15,
        "detected_fonts": detected_fonts,
    }

    layout_system = {
        "density": density,
        "navigation_pattern": nav_pattern,
        "grid_columns": 12,
        "max_content_width": "1440px" if density == "compact" else "1120px",
    }

    spacing_system = {
        "base_unit_px": 4 if density == "compact" else 8,
        "section_gap_px": 24 if density == "compact" else 48 if density == "spacious" else 32,
        "card_padding_px": 12 if density == "compact" else 24 if density == "spacious" else 16,
    }

    shape_and_elevation = {
        "border_radius_px": 6 if density == "compact" else 10,
        "border_style": "hairline_1px",
        "shadow_intensity": "minimal",
    }

    # Static screenshots cannot reveal invisible interactions or motion
    motion_system = {
        "intensity": "unknown" if is_screenshot else "subtle",
        "duration_ms": None if is_screenshot else 150,
    }

    ux_patterns = {
        "navigation_model": nav_pattern,
        "keyboard_shortcuts": "unknown" if is_screenshot else "supported",
        "inline_editing": "unknown" if is_screenshot else "preferred",
    }

    component_traits = {
        "button_radius_px": shape_and_elevation["border_radius_px"],
        "table_density": density,
        "card_usage": "restrained",
    }

    observable_confidence = {
        "color_system": 0.9 if extracted.get("palette") or extracted.get("colors_detected") else 0.65,
        "typography_system": 0.8 if extracted.get("fonts_detected") or not is_screenshot else 0.45,
        "layout_system": 0.78,
        "spacing_system": 0.72,
        "motion_system": 0.0 if is_screenshot else 0.6,
        "ux_patterns": 0.2 if is_screenshot else 0.7,
    }
    overall = round(sum(observable_confidence.values()) / len(observable_confidence), 2)

    observed_props: list[str] = []
    inferred_props: list[str] = []
    unobservable_props: list[str] = []

    if is_screenshot:
        observed_props.extend(["color_system.palette", "color_system.theme_mode", "layout_system.aspect_ratio"])
        inferred_props.extend(["layout_system.density", "spacing_system", "shape_and_elevation"])
        unobservable_props.extend(["motion_system", "ux_patterns.keyboard_shortcuts", "ux_patterns.inline_editing", "hover_focus_states"])
    elif source_type == "url":
        if extracted.get("colors_detected") or extracted.get("background_hex"):
            observed_props.append("color_system")
        else:
            inferred_props.append("color_system")
        if detected_fonts:
            observed_props.append("typography_system.detected_fonts")
        else:
            inferred_props.append("typography_system")
        observed_props.append("layout_system.navigation_pattern")
        inferred_props.extend(["layout_system.density", "spacing_system"])
        unobservable_props.extend(["runtime_js_states", "hover_focus_transitions"])
    else:
        inferred_props.extend(["color_system", "typography_system", "layout_system", "spacing_system"])
        unobservable_props.extend(["computed_css", "exact_hex_palette"])

    return {
        "color_system": color_system,
        "typography_system": typography_system,
        "layout_system": layout_system,
        "spacing_system": spacing_system,
        "shape_and_elevation": shape_and_elevation,
        "motion_system": motion_system,
        "ux_patterns": ux_patterns,
        "component_traits": component_traits,
        "observable_confidence": observable_confidence,
        "overall_confidence": overall,
        "provenance": {
            "source_type": source_type,
            "source_method": extracted.get("source_method", "unknown"),
            "observed_properties": observed_props,
            "inferred_properties": inferred_props,
            "unobservable_properties": unobservable_props,
        },
    }


def detect_dna_conflicts(
    selected_parts: dict[str, dict[str, Any]],
) -> list[dict[str, str]]:
    """Detect incompatible design decisions when remixing multiple references."""
    conflicts: list[dict[str, str]] = []
    layout = selected_parts.get("layout", {})
    typo = selected_parts.get("typography", {})
    colors = selected_parts.get("colors", {})
    spacing = selected_parts.get("spacing", {})

    density = layout.get("density")
    scale_ratio = typo.get("scale_ratio")
    if density == "compact" and scale_ratio and scale_ratio >= 1.3:
        conflicts.append(
            {
                "code": "DENSITY_TYPOGRAPHY_MISMATCH",
                "severity": "warning",
                "message": "Compact layout density conflicts with large editorial typography scale (>= 1.3). Consider 1.15 scale.",
            }
        )

    nav = layout.get("navigation_pattern")
    if nav == "sidebar" and spacing.get("section_gap_px", 32) >= 48:
        conflicts.append(
            {
                "code": "SIDEBAR_EXCESSIVE_WHITESPACE",
                "severity": "info",
                "message": "Sidebar navigation paired with wide 48px+ section gaps may reduce usable workspace width.",
            }
        )

    if colors.get("theme_mode") == "dark" and typo.get("style") == "editorial_serif":
        conflicts.append(
            {
                "code": "DARK_SERIF_CONTRAST_CHECK",
                "severity": "info",
                "message": "Editorial serif fonts on dark backgrounds require higher font weight or >= 7:1 text contrast for readability.",
            }
        )

    return conflicts
