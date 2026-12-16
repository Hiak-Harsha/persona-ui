import json
from typing import Any


from app.engines.decision_engine import SURFACE_PALETTES


def generate_design_artifacts(
    project_name: str,
    project_category: str,
    framework: str,
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
    ux_spec: dict[str, Any],
    composed_dna: dict[str, Any] | None = None,
    selected_candidate: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a framework-independent Personal Design Contract + tokens, CSS variables, Tailwind config, and code."""
    prefs = resolved_preferences.get("preferences", {})
    decisions = context_brief.get("effective_decisions", {})
    dna_colors = (composed_dna or {}).get("colors", {})
    dna_layout = (composed_dna or {}).get("layout", {})
    dna_spacing = (composed_dna or {}).get("spacing", {})
    dna_motion = (composed_dna or {}).get("motion", {})

    theme_mode = (
        (selected_candidate or {}).get("colors", {}).get("theme_mode")
        or dna_colors.get("theme_mode")
        or decisions.get("theme_mode", "dark")
    )
    density = (
        (selected_candidate or {}).get("density")
        or dna_layout.get("density")
        or decisions.get("density", "balanced")
    )

    surface_pref = prefs.get("surface_philosophy", {}).get("value")
    override_palette = prefs.get("palette_tokens", {}).get("value")
    if isinstance(override_palette, dict) and "bg" in override_palette and "text_primary" in override_palette:
        colors = {
            **override_palette,
            "danger": "#b91c1c" if theme_mode == "light" else "#f87171",
            "success": "#1b6e42" if theme_mode == "light" else "#34d399",
        }
    elif selected_candidate and selected_candidate.get("colors"):
        colors = dict(selected_candidate["colors"])
        colors.pop("theme_mode", None)
    elif surface_pref in SURFACE_PALETTES and SURFACE_PALETTES[surface_pref]["theme_mode"] == theme_mode:
        colors = {k: v for k, v in SURFACE_PALETTES[surface_pref].items() if k != "theme_mode"}
    elif theme_mode == "dark":
        colors = {
            "bg": dna_colors.get("background", "#0e0f12"),
            "surface": dna_colors.get("surface", "#16181d"),
            "surface_elevated": "#1e222a",
            "border": "#2a2f3a",
            "text_primary": dna_colors.get("text_primary", "#f3f4f6"),
            "text_secondary": "#9ca3af",
            "accent": dna_colors.get("accent", "#38bdf8"),
            "accent_fg": "#082f49",
            "danger": "#f87171",
            "success": "#34d399",
        }
    else:
        colors = {
            "bg": dna_colors.get("background", "#f6f5f1"),
            "surface": dna_colors.get("surface", "#ffffff"),
            "surface_elevated": "#eeece6",
            "border": "#dcd9d0",
            "text_primary": dna_colors.get("text_primary", "#141413"),
            "text_secondary": "#5f5d57",
            "accent": dna_colors.get("accent", "#b83b0a"),
            "accent_fg": "#ffffff",
            "danger": "#b91c1c",
            "success": "#1b6e42",
        }

    radius_pref = prefs.get("border_radius", {}).get("value")
    if selected_candidate and "radius_px" in selected_candidate:
        radius_px = int(selected_candidate["radius_px"])
    elif radius_pref:
        radius_px = 4 if "4px" in str(radius_pref) else 8 if "8px" in str(radius_pref) else 10
    else:
        radius_px = 4 if density == "compact" else 6 if density == "balanced" else 8

    typo_style = (selected_candidate or {}).get("typography_style") or decisions.get("typography", "geometric_sans")
    default_heading = (
        "Instrument Serif, Newsreader, Georgia, serif"
        if "serif" in str(typo_style)
        else "JetBrains Mono, ui-monospace, monospace"
        if "mono" in str(typo_style)
        else "Inter, system-ui, sans-serif"
    )
    typography = {
        "font_sans": (selected_candidate or {}).get("fonts", {}).get("body") or (composed_dna or {}).get("typography", {}).get("body_font", "Inter, system-ui, sans-serif"),
        "font_heading": (selected_candidate or {}).get("fonts", {}).get("heading") or (composed_dna or {}).get("typography", {}).get("heading_font", default_heading),
        "font_mono": (selected_candidate or {}).get("fonts", {}).get("mono", "JetBrains Mono, ui-monospace, monospace"),
        "base_size_px": 14 if density == "compact" else 15,
        "scale_ratio": (selected_candidate or {}).get("scale_ratio") or (1.15 if density == "compact" else 1.25),
    }

    spacing = {
        "unit_px": int(dna_spacing.get("base_unit_px") or (selected_candidate or {}).get("spacing_unit_px") or (4 if density == "compact" else 8)),
        "panel_padding_px": int(dna_spacing.get("card_padding_px") or (12 if density == "compact" else 20)),
        "section_gap_px": int(dna_spacing.get("section_gap_px") or (20 if density == "compact" else 36)),
    }

    motion_pref = prefs.get("motion_intensity", {}).get("value") or decisions.get("motion_intensity", "crisp_150ms")
    if motion_pref == "instant_0ms":
        motion_tokens = {"duration_fast_ms": 0, "duration_normal_ms": 80, "easing": "linear"}
    elif motion_pref == "expressive_spring":
        motion_tokens = {"duration_fast_ms": 180, "duration_normal_ms": 280, "easing": "cubic-bezier(0.34, 1.56, 0.64, 1)"}
    else:
        dur = dna_motion.get("duration_ms")
        motion_tokens = {
            "duration_fast_ms": min(120, int(dur)) if isinstance(dur, int) else 120,
            "duration_normal_ms": int(dur) if isinstance(dur, int) else 160,
            "easing": "cubic-bezier(0.2, 0, 0, 1)",
        }

    tokens = {
        "colors": colors,
        "typography": typography,
        "spacing": spacing,
        "radius": {"sm": f"{max(2, radius_px - 2)}px", "md": f"{radius_px}px", "lg": f"{radius_px + 4}px"},
        "motion": motion_tokens,
    }

    css_variables = (
        ":root {\n"
        f"  --pui-bg: {colors['bg']};\n"
        f"  --pui-surface: {colors['surface']};\n"
        f"  --pui-surface-elevated: {colors['surface_elevated']};\n"
        f"  --pui-border: {colors['border']};\n"
        f"  --pui-text: {colors['text_primary']};\n"
        f"  --pui-text-muted: {colors['text_secondary']};\n"
        f"  --pui-accent: {colors['accent']};\n"
        f"  --pui-accent-fg: {colors['accent_fg']};\n"
        f"  --pui-radius-md: {tokens['radius']['md']};\n"
        f"  --pui-font-sans: {typography['font_sans']};\n"
        f"  --pui-font-heading: {typography['font_heading']};\n"
        f"  --pui-font-mono: {typography['font_mono']};\n"
        "}\n"
    )

    tailwind_config = (
        "export default {\n"
        "  theme: {\n"
        "    extend: {\n"
        "      colors: {\n"
        "        bg: 'var(--pui-bg)',\n"
        "        surface: 'var(--pui-surface)',\n"
        "        border: 'var(--pui-border)',\n"
        "        accent: 'var(--pui-accent)',\n"
        "      },\n"
        "      borderRadius: {\n"
        "        md: 'var(--pui-radius-md)',\n"
        "      },\n"
        "    },\n"
        "  },\n"
        "};\n"
    )

    contract = {
        "contract_version": "1.0.0",
        "project": {"name": project_name, "category": project_category, "framework": framework},
        "resolved_preferences": prefs,
        "component_overrides": resolved_preferences.get("component_overrides", {}),
        "context_brief": context_brief,
        "tokens": tokens,
        "ux_specification": ux_spec,
        "anti_patterns_forbidden": [
            "random_decorative_gradients",
            "excessive_glassmorphism",
            "uniform_rounded_card_grids",
            "placeholder_nonfunctional_controls",
        ],
    }

    safe_slug = "".join(ch if ch.isalnum() else "" for ch in project_name.title()) or "PersonaSurface"

    react_code = (
        f"import React from 'react';\n\n"
        f"export function {safe_slug}Shell({{ children }}: {{ children: React.ReactNode }}) {{\n"
        f"  return (\n"
        f"    <main style={{{{ background: 'var(--pui-bg)', color: 'var(--pui-text)', fontFamily: 'var(--pui-font-sans)' }}}}>\n"
        f"      {{children}}\n"
        f"    </main>\n"
        f"  );\n"
        f"}}\n"
    )

    vue_code = (
        f"<script setup lang=\"ts\">\n"
        f"// {project_name} — Vue 3 Shell bound to PERSONA UI Contract\n"
        f"</script>\n\n"
        f"<template>\n"
        f"  <main class=\"pui-shell\">\n"
        f"    <slot />\n"
        f"  </main>\n"
        f"</template>\n\n"
        f"<style scoped>\n"
        f".pui-shell {{\n"
        f"  background: var(--pui-bg);\n"
        f"  color: var(--pui-text);\n"
        f"  font-family: var(--pui-font-sans);\n"
        f"  border-radius: var(--pui-radius-md);\n"
        f"}}\n"
        f"</style>\n"
    )

    svelte_code = (
        f"<script lang=\"ts\">\n"
        f"  let {{ children }} = $props();\n"
        f"</script>\n\n"
        f"<main class=\"pui-shell\">\n"
        f"  {{@render children?.()}}\n"
        f"</main>\n\n"
        f"<style>\n"
        f"  .pui-shell {{\n"
        f"    background: var(--pui-bg);\n"
        f"    color: var(--pui-text);\n"
        f"    font-family: var(--pui-font-sans);\n"
        f"  }}\n"
        f"</style>\n"
    )

    figma_variables = {
        "collection": project_name,
        "modes": [theme_mode],
        "variables": {
            f"color/{k}": {"$type": "color", "$value": v} for k, v in colors.items()
        } | {
            f"radius/{k}": {"$type": "dimension", "$value": v} for k, v in tokens["radius"].items()
        },
    }

    return {
        "contract_json": contract,
        "tokens_json": tokens,
        "css_variables": css_variables,
        "tailwind_config": tailwind_config,
        "framework_artifacts": {
            "react": react_code,
            "vue": vue_code,
            "svelte": svelte_code,
            "figma_variables": figma_variables,
        },
    }
