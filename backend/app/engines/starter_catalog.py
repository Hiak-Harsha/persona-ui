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
