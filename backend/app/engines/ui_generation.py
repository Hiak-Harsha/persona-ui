import json
from typing import Any


def generate_design_artifacts(
    project_name: str,
    project_category: str,
    framework: str,
    resolved_preferences: dict[str, Any],
    context_brief: dict[str, Any],
    ux_spec: dict[str, Any],
    composed_dna: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a framework-independent Personal Design Contract + tokens, CSS variables, Tailwind config, and code."""
    prefs = resolved_preferences.get("preferences", {})
    decisions = context_brief.get("effective_decisions", {})
    theme_mode = (composed_dna or {}).get("colors", {}).get("theme_mode") or decisions.get("theme_mode", "dark")
    density = (composed_dna or {}).get("layout", {}).get("density") or decisions.get("density", "balanced")

    if theme_mode == "dark":
        colors = {
            "bg": "#0b0e14",
            "surface": "#131722",
            "surface_elevated": "#1a202e",
            "border": "#262f40",
            "text_primary": "#f1f5f9",
            "text_secondary": "#94a3b8",
            "accent": (composed_dna or {}).get("colors", {}).get("accent", "#38bdf8"),
            "accent_fg": "#082f49",
            "danger": "#f87171",
            "success": "#34d399",
        }
    else:
        colors = {
            "bg": "#f8fafc",
            "surface": "#ffffff",
            "surface_elevated": "#f1f5f9",
            "border": "#e2e8f0",
            "text_primary": "#0f172a",
            "text_secondary": "#475569",
            "accent": (composed_dna or {}).get("colors", {}).get("accent", "#2563eb"),
            "accent_fg": "#ffffff",
            "danger": "#dc2626",
            "success": "#059669",
        }

    radius_pref = prefs.get("border_radius", {}).get("value", "sharp_4px" if density == "compact" else "soft_8px")
    radius_px = 4 if "4px" in str(radius_pref) else 8 if "8px" in str(radius_pref) else 10

    typography = {
        "font_sans": (composed_dna or {}).get("typography", {}).get("body_font", "Inter, system-ui, sans-serif"),
        "font_heading": (composed_dna or {}).get("typography", {}).get("heading_font", "Inter, system-ui, sans-serif"),
        "font_mono": "JetBrains Mono, ui-monospace, monospace",
        "base_size_px": 14 if density == "compact" else 15,
        "scale_ratio": 1.15 if density == "compact" else 1.25,
    }

    spacing = {
        "unit_px": 4 if density == "compact" else 8,
        "panel_padding_px": 12 if density == "compact" else 20,
        "section_gap_px": 20 if density == "compact" else 36,
    }

    tokens = {
        "colors": colors,
        "typography": typography,
        "spacing": spacing,
        "radius": {"sm": f"{max(2, radius_px - 2)}px", "md": f"{radius_px}px", "lg": f"{radius_px + 4}px"},
        "motion": {"duration_fast_ms": 120, "duration_normal_ms": 180, "easing": "cubic-bezier(0.2, 0, 0, 1)"},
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
