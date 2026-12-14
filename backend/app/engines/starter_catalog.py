from typing import Any
from sqlalchemy.orm import Session

from app.models.reference import DesignDNA, DesignReference

STARTER_REFERENCES: list[dict[str, Any]] = [
    {
        "title": "Editorial Architectural (Alabaster & Vermilion)",
        "source_type": "generated_project",
        "source_attribution": "Curated Starter · Inspired by Swiss Editorial & Dieter Rams",
        "collection_name": "Curated Starters",
        "category": "ai_research",
        "tags": ["editorial", "alabaster", "vermilion", "hairline-grid", "serif"],
        "notes": "Warm alabaster paper (#F6F5F1), 1px architectural hairline dividers, Instrument Serif + Inter + JetBrains Mono, #D9480F accent.",
        "dna": {
            "color_system": {
                "theme_mode": "light",
                "background": "#f6f5f1",
                "surface": "#ffffff",
                "text_primary": "#141413",
                "accent": "#d9480f",
                "palette": [
                    {"hex": "#f6f5f1", "coverage": 0.52},
                    {"hex": "#ffffff", "coverage": 0.28},
                    {"hex": "#141413", "coverage": 0.12},
                    {"hex": "#d9480f", "coverage": 0.08},
                ],
            },
            "typography_system": {
                "style": "editorial_serif",
                "heading_font": "Instrument Serif, Georgia, serif",
                "body_font": "Inter, system-ui, sans-serif",
                "scale_ratio": 1.25,
            },
            "layout_system": {
                "density": "balanced",
                "navigation_pattern": "sidebar",
                "grid_columns": 12,
                "max_content_width": "1152px",
            },
            "spacing_system": {"base_unit_px": 4, "section_gap_px": 32, "card_padding_px": 20},
            "shape_and_elevation": {"border_radius_px": 2, "border_style": "hairline_1px", "shadow_intensity": "none"},
            "motion_system": {"intensity": "subtle", "duration_ms": 150},
            "ux_patterns": {"navigation_model": "sidebar", "keyboard_shortcuts": "supported", "inline_editing": "preferred"},
            "component_traits": {"button_radius_px": 2, "table_density": "balanced", "card_usage": "hairline_grid"},
        },
    },
    {
        "title": "Precision Dark Workspace (Linear-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Linear",
        "collection_name": "Curated Starters",
        "category": "developer_tool",
        "tags": ["dark", "compact", "keyboard-first", "command-palette", "precision"],
        "notes": "Dense dark workspace (#0E0F12), subtle 1px slate borders, compact 4px grid, keyboard-first navigation with Cmd+K.",
        "dna": {
            "color_system": {
                "theme_mode": "dark",
                "background": "#0e0f12",
                "surface": "#16181d",
                "text_primary": "#f3f4f6",
                "accent": "#5e6ad2",
                "palette": [
                    {"hex": "#0e0f12", "coverage": 0.58},
                    {"hex": "#16181d", "coverage": 0.25},
                    {"hex": "#f3f4f6", "coverage": 0.10},
                    {"hex": "#5e6ad2", "coverage": 0.07},
                ],
            },
            "typography_system": {
                "style": "geometric_sans",
                "heading_font": "Inter, system-ui, sans-serif",
                "body_font": "Inter, system-ui, sans-serif",
                "scale_ratio": 1.15,
            },
            "layout_system": {
                "density": "compact",
                "navigation_pattern": "sidebar",
                "grid_columns": 12,
                "max_content_width": "1440px",
            },
            "spacing_system": {"base_unit_px": 4, "section_gap_px": 20, "card_padding_px": 12},
            "shape_and_elevation": {"border_radius_px": 4, "border_style": "hairline_1px", "shadow_intensity": "minimal"},
            "motion_system": {"intensity": "snappy", "duration_ms": 120},
            "ux_patterns": {"navigation_model": "sidebar", "keyboard_shortcuts": "first_class", "inline_editing": "preferred"},
            "component_traits": {"button_radius_px": 4, "table_density": "compact", "card_usage": "restrained"},
        },
    },
    {
        "title": "High-Contrast Monochrome (Geist-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Vercel Geist",
        "collection_name": "Curated Starters",
        "category": "developer_tool",
        "tags": ["monochrome", "high-contrast", "minimal", "technical"],
        "notes": "Stark black-and-white contrast, zero decorative color noise, crisp 1px borders, tabular monospace metrics.",
        "dna": {
            "color_system": {
                "theme_mode": "dark",
                "background": "#000000",
                "surface": "#0a0a0a",
                "text_primary": "#ededed",
                "accent": "#ffffff",
                "palette": [
                    {"hex": "#000000", "coverage": 0.65},
                    {"hex": "#0a0a0a", "coverage": 0.20},
                    {"hex": "#ededed", "coverage": 0.15},
                ],
            },
            "typography_system": {
                "style": "technical_mono",
                "heading_font": "Geist, Inter, sans-serif",
                "body_font": "Geist, Inter, sans-serif",
                "scale_ratio": 1.18,
            },
            "layout_system": {
                "density": "compact",
                "navigation_pattern": "top_bar",
                "grid_columns": 12,
                "max_content_width": "1280px",
            },
            "spacing_system": {"base_unit_px": 4, "section_gap_px": 24, "card_padding_px": 16},
            "shape_and_elevation": {"border_radius_px": 6, "border_style": "hairline_1px", "shadow_intensity": "none"},
            "motion_system": {"intensity": "minimal", "duration_ms": 120},
            "ux_patterns": {"navigation_model": "top_bar", "keyboard_shortcuts": "supported", "inline_editing": "preferred"},
            "component_traits": {"button_radius_px": 6, "table_density": "compact", "card_usage": "restrained"},
        },
    },
    {
        "title": "Luminous SaaS Clarity (Stripe-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Stripe Dashboard",
        "collection_name": "Curated Starters",
        "category": "saas",
        "tags": ["light", "saas", "tabular-nums", "accessible", "clean"],
        "notes": "Clean light slate surface (#F7F9FC), deep navy ink (#0A2540), indigo accent (#635BFF), clear tabular data hierarchy.",
        "dna": {
            "color_system": {
                "theme_mode": "light",
                "background": "#f7f9fc",
                "surface": "#ffffff",
                "text_primary": "#0a2540",
                "accent": "#635bff",
                "palette": [
                    {"hex": "#f7f9fc", "coverage": 0.50},
                    {"hex": "#ffffff", "coverage": 0.30},
                    {"hex": "#0a2540", "coverage": 0.12},
                    {"hex": "#635bff", "coverage": 0.08},
                ],
            },
            "typography_system": {
                "style": "geometric_sans",
                "heading_font": "Inter, system-ui, sans-serif",
                "body_font": "Inter, system-ui, sans-serif",
                "scale_ratio": 1.2,
            },
            "layout_system": {
                "density": "balanced",
                "navigation_pattern": "sidebar",
                "grid_columns": 12,
                "max_content_width": "1280px",
            },
            "spacing_system": {"base_unit_px": 8, "section_gap_px": 32, "card_padding_px": 20},
            "shape_and_elevation": {"border_radius_px": 8, "border_style": "hairline_1px", "shadow_intensity": "subtle"},
            "motion_system": {"intensity": "subtle", "duration_ms": 160},
            "ux_patterns": {"navigation_model": "sidebar", "keyboard_shortcuts": "supported", "inline_editing": "supported"},
            "component_traits": {"button_radius_px": 6, "table_density": "balanced", "card_usage": "structured"},
        },
    },
    {
        "title": "Quiet Editorial Portfolio (Read.cv-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Read.cv & Editorial Storytelling",
        "collection_name": "Curated Starters",
        "category": "portfolio",
        "tags": ["portfolio", "spacious", "editorial", "minimal", "storytelling"],
        "notes": "Spacious warm stone canvas (#F5F4F0), expressive serif headings, minimal top navigation, zero dashboard chrome.",
        "dna": {
            "color_system": {
                "theme_mode": "light",
                "background": "#f5f4f0",
                "surface": "#ffffff",
                "text_primary": "#1c1b19",
                "accent": "#2f2e2b",
                "palette": [
                    {"hex": "#f5f4f0", "coverage": 0.64},
                    {"hex": "#ffffff", "coverage": 0.22},
                    {"hex": "#1c1b19", "coverage": 0.14},
                ],
            },
            "typography_system": {
                "style": "editorial_serif",
                "heading_font": "Newsreader, Georgia, serif",
                "body_font": "Inter, system-ui, sans-serif",
                "scale_ratio": 1.32,
            },
            "layout_system": {
                "density": "spacious",
                "navigation_pattern": "minimal",
                "grid_columns": 12,
                "max_content_width": "960px",
            },
            "spacing_system": {"base_unit_px": 8, "section_gap_px": 48, "card_padding_px": 24},
            "shape_and_elevation": {"border_radius_px": 4, "border_style": "hairline_1px", "shadow_intensity": "none"},
            "motion_system": {"intensity": "gentle", "duration_ms": 220},
            "ux_patterns": {"navigation_model": "minimal", "keyboard_shortcuts": "optional", "inline_editing": "n/a"},
            "component_traits": {"button_radius_px": 4, "table_density": "spacious", "card_usage": "minimal"},
        },
    },
    {
        "title": "Tactile Hardware Instrument (Teenage Engineering / Braun)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Braun & Teenage Engineering",
        "collection_name": "Curated Starters",
        "category": "developer_tool",
        "tags": ["hardware", "tactile", "grid", "orange-accent", "monospace", "industrial"],
        "notes": "Matte anodized grey (#E8E7E3), crisp 1px grid cells, international orange (#FF5500) active indicators, zero soft shadows.",
        "dna": {
            "color_system": {
                "theme_mode": "light",
                "background": "#e8e7e3",
                "surface": "#f4f3ef",
                "text_primary": "#111111",
                "accent": "#ff5500",
                "palette": [{"hex": "#e8e7e3", "coverage": 0.55}, {"hex": "#f4f3ef", "coverage": 0.25}, {"hex": "#111111", "coverage": 0.12}, {"hex": "#ff5500", "coverage": 0.08}],
            },
            "typography_system": {"style": "technical_mono", "heading_font": "JetBrains Mono, monospace", "body_font": "Inter, sans-serif", "scale_ratio": 1.15},
            "layout_system": {"density": "compact", "navigation_pattern": "top_bar", "grid_columns": 12, "max_content_width": "1360px"},
            "spacing_system": {"base_unit_px": 4, "section_gap_px": 16, "card_padding_px": 12},
            "shape_and_elevation": {"border_radius_px": 2, "border_style": "hairline_1px", "shadow_intensity": "none"},
            "motion_system": {"intensity": "instant", "duration_ms": 90},
            "ux_patterns": {"navigation_model": "top_bar", "keyboard_shortcuts": "first_class", "inline_editing": "preferred"},
            "component_traits": {"button_radius_px": 2, "table_density": "compact", "card_usage": "grid_cells"},
        },
    },
    {
        "title": "Command-First Launcher (Raycast-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Raycast",
        "collection_name": "Curated Starters",
        "category": "productivity",
        "tags": ["command-palette", "keyboard-first", "dark", "fast", "crimson"],
        "notes": "Keyboard-first command palette (#101114), zero mouse-only chrome, instant fuzzy filtering, crimson accent (#FF6363).",
        "dna": {
            "color_system": {
                "theme_mode": "dark",
                "background": "#101114",
                "surface": "#18191e",
                "text_primary": "#f5f5f7",
                "accent": "#ff6363",
                "palette": [{"hex": "#101114", "coverage": 0.6}, {"hex": "#18191e", "coverage": 0.25}, {"hex": "#ff6363", "coverage": 0.15}],
            },
            "typography_system": {"style": "geometric_sans", "heading_font": "Inter, sans-serif", "body_font": "Inter, sans-serif", "scale_ratio": 1.16},
            "layout_system": {"density": "compact", "navigation_pattern": "command_palette", "grid_columns": 12, "max_content_width": "1080px"},
            "spacing_system": {"base_unit_px": 4, "section_gap_px": 16, "card_padding_px": 12},
            "shape_and_elevation": {"border_radius_px": 8, "border_style": "hairline_1px", "shadow_intensity": "medium"},
            "motion_system": {"intensity": "snappy", "duration_ms": 110},
            "ux_patterns": {"navigation_model": "command_palette", "keyboard_shortcuts": "first_class", "inline_editing": "preferred"},
            "component_traits": {"button_radius_px": 6, "table_density": "compact", "card_usage": "list_rows"},
        },
    },
    {
        "title": "Calm Knowledge Canvas (Notion / Craft-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Notion & Craft",
        "collection_name": "Curated Starters",
        "category": "productivity",
        "tags": ["calm", "light", "writing", "blocks", "progressive-disclosure"],
        "notes": "Warm white reading canvas (#FFFFFF / #FBFBFB), 68ch line measure, collapsible sidebar, slash-command inline editing.",
        "dna": {
            "color_system": {
                "theme_mode": "light",
                "background": "#fbfbfa",
                "surface": "#ffffff",
                "text_primary": "#37352f",
                "accent": "#2383e2",
                "palette": [{"hex": "#fbfbfa", "coverage": 0.55}, {"hex": "#ffffff", "coverage": 0.30}, {"hex": "#37352f", "coverage": 0.10}, {"hex": "#2383e2", "coverage": 0.05}],
            },
            "typography_system": {"style": "geometric_sans", "heading_font": "Inter, sans-serif", "body_font": "Inter, sans-serif", "scale_ratio": 1.24},
            "layout_system": {"density": "spacious", "navigation_pattern": "sidebar", "grid_columns": 12, "max_content_width": "900px"},
            "spacing_system": {"base_unit_px": 8, "section_gap_px": 40, "card_padding_px": 20},
            "shape_and_elevation": {"border_radius_px": 4, "border_style": "subtle", "shadow_intensity": "none"},
            "motion_system": {"intensity": "subtle", "duration_ms": 150},
            "ux_patterns": {"navigation_model": "sidebar", "keyboard_shortcuts": "supported", "inline_editing": "preferred"},
            "component_traits": {"button_radius_px": 4, "table_density": "balanced", "card_usage": "minimal"},
        },
    },
    {
        "title": "Telemetry Terminal Density (Grafana / Bloomberg)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Grafana & Financial Terminals",
        "collection_name": "Curated Starters",
        "category": "analytics",
        "tags": ["telemetry", "dense", "charts", "tabular", "dark", "amber"],
        "notes": "Ultra-dense observability grid (#0B0C0E), monospace tabular numbers, high-contrast amber/emerald status signals.",
        "dna": {
            "color_system": {
                "theme_mode": "dark",
                "background": "#0b0c0e",
                "surface": "#14161a",
                "text_primary": "#e6edf3",
                "accent": "#f59e0b",
                "palette": [{"hex": "#0b0c0e", "coverage": 0.62}, {"hex": "#14161a", "coverage": 0.25}, {"hex": "#f59e0b", "coverage": 0.13}],
            },
            "typography_system": {"style": "technical_mono", "heading_font": "Inter, sans-serif", "body_font": "JetBrains Mono, monospace", "scale_ratio": 1.12},
            "layout_system": {"density": "compact", "navigation_pattern": "sidebar", "grid_columns": 12, "max_content_width": "1600px"},
            "spacing_system": {"base_unit_px": 4, "section_gap_px": 12, "card_padding_px": 10},
            "shape_and_elevation": {"border_radius_px": 2, "border_style": "hairline_1px", "shadow_intensity": "none"},
            "motion_system": {"intensity": "instant", "duration_ms": 80},
            "ux_patterns": {"navigation_model": "sidebar", "keyboard_shortcuts": "first_class", "inline_editing": "supported"},
            "component_traits": {"button_radius_px": 2, "table_density": "compact", "card_usage": "data_panels"},
        },
    },
    {
        "title": "Nordic Editorial Studio (Awwwards-Inspired)",
        "source_type": "description",
        "source_attribution": "Curated Starter · Inspired by Nordic Digital Studios",
        "collection_name": "Curated Starters",
        "category": "marketing",
        "tags": ["sage", "editorial", "asymmetric", "serif", "storytelling"],
        "notes": "Muted sage-stone canvas (#EEF1EE), deep forest ink (#162620), oversized serif display scale, asymmetric 12-col layout.",
        "dna": {
            "color_system": {
                "theme_mode": "light",
                "background": "#eef1ee",
                "surface": "#f9faf8",
                "text_primary": "#162620",
                "accent": "#2d6a4f",
                "palette": [{"hex": "#eef1ee", "coverage": 0.58}, {"hex": "#f9faf8", "coverage": 0.24}, {"hex": "#162620", "coverage": 0.12}, {"hex": "#2d6a4f", "coverage": 0.06}],
            },
            "typography_system": {"style": "editorial_serif", "heading_font": "Instrument Serif, Georgia, serif", "body_font": "Inter, sans-serif", "scale_ratio": 1.35},
            "layout_system": {"density": "spacious", "navigation_pattern": "minimal", "grid_columns": 12, "max_content_width": "1240px"},
            "spacing_system": {"base_unit_px": 8, "section_gap_px": 56, "card_padding_px": 28},
            "shape_and_elevation": {"border_radius_px": 0, "border_style": "hairline_1px", "shadow_intensity": "none"},
            "motion_system": {"intensity": "expressive", "duration_ms": 280},
            "ux_patterns": {"navigation_model": "minimal", "keyboard_shortcuts": "optional", "inline_editing": "n/a"},
            "component_traits": {"button_radius_px": 0, "table_density": "spacious", "card_usage": "asymmetric_blocks"},
        },
    },
]


def seed_starter_references(db: Session, user_id: str) -> int:
    """Idempotently seed curated starter references for a user. Returns count of newly added references."""
    existing_titles = {
        r.title for r in db.query(DesignReference).filter(DesignReference.user_id == user_id).all()
    }
    added = 0
    for item in STARTER_REFERENCES:
        if item["title"] in existing_titles:
            continue
        ref = DesignReference(
            user_id=user_id,
            title=item["title"],
            source_type=item["source_type"],
            source_attribution=item["source_attribution"],
            collection_name=item["collection_name"],
            category=item["category"],
            tags=item["tags"],
            notes=item["notes"],
            processing_status="completed",
        )
        db.add(ref)
        db.flush()

        dna_data = item["dna"]
        db.add(
            DesignDNA(
                reference_id=ref.id,
                color_system=dna_data["color_system"],
                typography_system=dna_data["typography_system"],
                layout_system=dna_data["layout_system"],
                spacing_system=dna_data["spacing_system"],
                shape_and_elevation=dna_data["shape_and_elevation"],
                motion_system=dna_data["motion_system"],
                ux_patterns=dna_data["ux_patterns"],
                component_traits=dna_data["component_traits"],
                observable_confidence={
                    "color_system": 0.98,
                    "typography_system": 0.95,
                    "layout_system": 0.95,
                    "spacing_system": 0.92,
                    "motion_system": 0.85,
                    "ux_patterns": 0.90,
                },
                overall_confidence=0.93,
                provenance={"source_type": "curated_starter", "source_method": "starter_catalog_v1"},
            )
        )
        added += 1

    if added:
        db.commit()
    return added
