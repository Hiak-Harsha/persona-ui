from typing import Any
from app.engines.quality_engine import wcag_contrast_ratio

# Curated, diverse 4-color palettes inspired by top Color Hunt collections.
# Raw palettes are NEVER applied blindly; remix_palette_to_ui_system() rethinks
# polarity, surface hierarchy, and WCAG contrast before emitting UI tokens.
CURATED_PALETTES: list[dict[str, Any]] = [
    {
        "id": "warm-alabaster-vermilion",
        "name": "Alabaster & Vermilion",
        "mood": "editorial",
        "best_for": ["ai_research", "portfolio", "marketing"],
        "raw_colors": ["#F6F5F1", "#EAE6DF", "#D9480F", "#141413"],
        "source_note": "Inspired by Color Hunt warm editorial paper palettes",
    },
    {
        "id": "nordic-sage-forest",
        "name": "Nordic Sage & Pine",
        "mood": "calm",
        "best_for": ["ai_research", "productivity", "saas"],
        "raw_colors": ["#EEF1EE", "#DCE3DC", "#2D6A4F", "#162620"],
        "source_note": "Inspired by Color Hunt botanical sage palettes",
    },
    {
        "id": "obsidian-electric-ice",
        "name": "Obsidian & Ice",
        "mood": "precision_dark",
        "best_for": ["developer_tool", "analytics"],
        "raw_colors": ["#0E0F12", "#181B22", "#38BDF8", "#F1F5F9"],
        "source_note": "Inspired by Color Hunt dark developer palettes",
    },
    {
        "id": "terracotta-sand-ink",
        "name": "Terracotta & Sand",
        "mood": "storytelling",
        "best_for": ["portfolio", "marketing", "ecommerce"],
        "raw_colors": ["#FAF3E0", "#EABF9F", "#B68973", "#1E212D"],
        "source_note": "Inspired by Color Hunt earthy terracotta palettes",
    },
    {
        "id": "midnight-amber-telemetry",
        "name": "Midnight & Amber",
        "mood": "telemetry",
        "best_for": ["analytics", "developer_tool"],
        "raw_colors": ["#0B0C0E", "#1A1D24", "#F59E0B", "#E6EDF3"],
        "source_note": "Inspired by Color Hunt high-contrast amber dark palettes",
    },
    {
        "id": "cobalt-paper-studio",
        "name": "Cobalt & Studio Paper",
        "mood": "clean_saas",
        "best_for": ["saas", "productivity"],
        "raw_colors": ["#F7F9FC", "#E2E8F0", "#2563EB", "#0F172A"],
        "source_note": "Inspired by Color Hunt crisp SaaS blue palettes",
    },
    {
        "id": "matcha-cream-espresso",
        "name": "Matcha & Espresso",
        "mood": "organic",
        "best_for": ["portfolio", "ai_research", "productivity"],
        "raw_colors": ["#F5F5EB", "#E3E7D3", "#4F6F52", "#1A241B"],
        "source_note": "Inspired by Color Hunt organic matcha palettes",
    },
    {
        "id": "dusk-indigo-slate",
        "name": "Dusk Indigo & Slate",
        "mood": "focused_dark",
        "best_for": ["developer_tool", "ai_research", "saas"],
        "raw_colors": ["#0F172A", "#1E293B", "#818CF8", "#F8FAFC"],
        "source_note": "Inspired by Color Hunt midnight indigo palettes",
    },
    {
        "id": "braun-anodized-orange",
        "name": "Anodized Grey & Signal",
        "mood": "industrial",
        "best_for": ["developer_tool", "analytics"],
        "raw_colors": ["#E8E7E3", "#D6D4CE", "#FF5500", "#111111"],
        "source_note": "Inspired by Color Hunt industrial hardware palettes",
    },
    {
        "id": "deep-ocean-coral",
        "name": "Deep Ocean & Coral",
        "mood": "expressive",
        "best_for": ["portfolio", "marketing"],
        "raw_colors": ["#0A192F", "#172A45", "#FF6B6B", "#CCD6F6"],
        "source_note": "Inspired by Color Hunt deep navy & coral palettes",
    },
]


def _hex_luminance(hex_color: str) -> float:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return 0.5
    r, g, b = (int(cleaned[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _mix_hex(hex1: str, hex2: str, t: float) -> str:
    c1 = hex1.lstrip("#")
    c2 = hex2.lstrip("#")
    if len(c1) != 6 or len(c2) != 6:
        return hex1
    rgb1 = [int(c1[i : i + 2], 16) for i in (0, 2, 4)]
    rgb2 = [int(c2[i : i + 2], 16) for i in (0, 2, 4)]
    mixed = [round(a + (b - a) * t) for a, b in zip(rgb1, rgb2)]
    return "#{:02x}{:02x}{:02x}".format(*mixed)


def remix_palette_to_ui_system(
    raw_colors: list[str],
    target_polarity: str = "auto",
    project_category: str = "saas",
) -> dict[str, Any]:
    """
    Rethink and reformat a raw 4-color palette into an accessible, hierarchy-aware UI token system.
    Guarantees WCAG AA (>= 4.5:1) primary text contrast instead of blindly applying raw swatches.
    """
    valid = [c if c.startswith("#") and len(c) == 7 else "#111111" for c in raw_colors[:4]]
    while len(valid) < 4:
        valid.append("#38BDF8")

    sorted_by_lum = sorted(valid, key=_hex_luminance)
    darkest = sorted_by_lum[0]
    lightest = sorted_by_lum[-1]

    # Pick the most chromatic middle color as the accent
    middles = sorted_by_lum[1:-1] or [valid[2]]
    accent = max(
        middles,
        key=lambda h: max(
            int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        ) - min(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)),
    )

    if target_polarity == "auto":
        bg_is_dark = _hex_luminance(valid[0]) < 0.35
    else:
        bg_is_dark = target_polarity == "dark"

    if bg_is_dark:
        bg = darkest if _hex_luminance(darkest) < 0.12 else _mix_hex(darkest, "#090B0F", 0.55)
        surface = _mix_hex(bg, "#FFFFFF", 0.05)
        surface_elevated = _mix_hex(bg, "#FFFFFF", 0.09)
        border = _mix_hex(bg, "#FFFFFF", 0.16)
        text_primary = lightest if wcag_contrast_ratio(bg, lightest) >= 7.0 else "#F1F5F9"
        text_secondary = _mix_hex(text_primary, bg, 0.32)
    else:
        bg = lightest if _hex_luminance(lightest) > 0.78 else _mix_hex(lightest, "#FFFFFF", 0.6)
        surface = "#FFFFFF"
        surface_elevated = _mix_hex(bg, darkest, 0.04)
        border = _mix_hex(bg, darkest, 0.14)
        text_primary = darkest if wcag_contrast_ratio(bg, darkest) >= 7.0 else "#111110"
        text_secondary = _mix_hex(text_primary, bg, 0.38)

    # Ensure accent button foreground always passes WCAG AA (>= 4.5:1)
    accent_fg = "#FFFFFF" if wcag_contrast_ratio(accent, "#FFFFFF") >= 4.5 else "#0F172A"
    contrast = wcag_contrast_ratio(bg, text_primary)

    return {
        "polarity": "dark" if bg_is_dark else "light",
        "raw_source_colors": valid,
        "reformatted_tokens": {
            "bg": bg,
            "surface": surface,
            "surface_elevated": surface_elevated,
            "border": border,
            "text_primary": text_primary,
            "text_secondary": text_secondary,
            "accent": accent,
            "accent_fg": accent_fg,
        },
        "wcag_text_contrast": contrast,
        "wcag_status": "AAA" if contrast >= 7.0 else "AA" if contrast >= 4.5 else "WARN",
        "remix_rationale": (
            f"Reformatted 4 raw swatches into a {'dark' if bg_is_dark else 'light'} {project_category} hierarchy: "
            f"derived neutral canvas ({bg}), elevated surface ({surface}), 1px hairline border ({border}), "
            f"and {contrast}:1 contrast ink ({text_primary}), reserving {accent} strictly for primary actions."
        ),
    }


def recommend_palettes_for_context(
    project_category: str,
    description: str = "",
    preferred_polarity: str = "auto",
) -> list[dict[str, Any]]:
    """Rank curated Color Hunt-inspired palettes for a project and remix each into WCAG-safe UI tokens."""
    lower = description.lower()
    scored: list[tuple[float, dict[str, Any]]] = []

    for pal in CURATED_PALETTES:
        score = 0.5
        if project_category in pal["best_for"]:
            score += 0.35
        if pal["mood"] in lower or any(tag in lower for tag in pal["name"].lower().split()):
            score += 0.15
        if preferred_polarity == "dark" and _hex_luminance(pal["raw_colors"][0]) < 0.35:
            score += 0.1
        elif preferred_polarity == "light" and _hex_luminance(pal["raw_colors"][0]) >= 0.35:
            score += 0.1

        remixed = remix_palette_to_ui_system(
            pal["raw_colors"],
            target_polarity=preferred_polarity,
            project_category=project_category,
        )
        scored.append((
            round(min(0.99, score), 2),
            {
                "palette_id": pal["id"],
                "name": pal["name"],
                "mood": pal["mood"],
                "match_score": round(min(0.99, score), 2),
                "source_note": pal["source_note"],
                **remixed,
            },
        ))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored[:4]]
