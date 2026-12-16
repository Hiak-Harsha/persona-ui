import io
import re
from typing import Any

import httpx
from bs4 import BeautifulSoup
from PIL import Image

from app.core.ai_provider import get_ai_client
from app.core.ssrf import validate_safe_url


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = [c / 255.0 for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def analyze_image_bytes(data: bytes) -> dict[str, Any]:
    """Extract real visual characteristics from an uploaded screenshot using Pillow."""
    img = Image.open(io.BytesIO(data)).convert("RGB")
    width, height = img.size

    # Downscale for fast palette quantization
    thumb = img.copy()
    thumb.thumbnail((160, 160))
    quantized = thumb.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette() or []
    color_counts = quantized.getcolors() or []
    color_counts.sort(reverse=True, key=lambda x: x[0])

    extracted_colors: list[dict[str, Any]] = []
    total_pixels = sum(c[0] for c in color_counts) or 1
    for count, idx in color_counts[:6]:
        base = idx * 3
        if base + 2 < len(palette):
            rgb = (palette[base], palette[base + 1], palette[base + 2])
            extracted_colors.append(
                {
                    "hex": _rgb_to_hex(rgb),
                    "luminance": round(_relative_luminance(rgb), 3),
                    "coverage": round(count / total_pixels, 3),
                }
            )

    bg_lum = extracted_colors[0]["luminance"] if extracted_colors else 0.5
    theme_mode = "dark" if bg_lum < 0.42 else "light"

    # Estimate visual density from color distribution diversity
    unique_dominant = sum(1 for c in extracted_colors if c["coverage"] > 0.08)
    density = "compact" if unique_dominant >= 4 else "balanced" if unique_dominant >= 2 else "spacious"

    # Optional local Ollama vision enrichment (gracefully falls back to Pillow metrics)
    ai = get_ai_client()
    vision_res = ai.analyze_image(
        data,
        prompt=(
            "Inspect this UI screenshot and return JSON with keys: "
            "estimated_density (compact|balanced|spacious), "
            "navigation_pattern (sidebar|top_bar|command_palette|minimal), "
            "typography_style (geometric_sans|editorial_serif|technical_mono)."
        ),
        fallback_payload={"estimated_density": density},
    )
    vision_data = vision_res.parsed_json or {}

    return {
        "width": width,
        "height": height,
        "aspect_ratio": round(width / max(height, 1), 2),
        "theme_mode": theme_mode,
        "palette": extracted_colors,
        "background_hex": extracted_colors[0]["hex"] if extracted_colors else "#111317",
        "accent_hex": extracted_colors[1]["hex"] if len(extracted_colors) > 1 else "#3b82f6",
        "estimated_density": vision_data.get("estimated_density", density),
        "navigation_pattern": vision_data.get("navigation_pattern", "sidebar"),
        "typography_style": vision_data.get("typography_style", "geometric_sans"),
        "vision_provider": vision_res.provider,
        "source_method": "ollama_vision+pillow" if not vision_res.fallback_used else "pillow_pixel_analysis",
    }


def analyze_public_url(url: str) -> dict[str, Any]:
    """Safely fetch a public URL (with SSRF protection) and extract observable DOM/CSS metadata."""
    safe_url = validate_safe_url(url)
    headers = {"User-Agent": "PersonaUI-ReferenceInspector/1.0 (+respects-robots)"}
    with httpx.Client(timeout=10.0, follow_redirects=False) as client:
        resp = client.get(safe_url, headers=headers)
        resp.raise_for_status()
        html = resp.text[:300_000]

    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    meta_desc = ""
    desc_tag = soup.find("meta", attrs={"name": "description"})
    if desc_tag and desc_tag.get("content"):
        meta_desc = str(desc_tag["content"]).strip()

    theme_color_tag = soup.find("meta", attrs={"name": "theme-color"})
    theme_color = str(theme_color_tag["content"]).strip() if theme_color_tag and theme_color_tag.get("content") else ""

    # Extract observable CSS font families, custom properties, inline styles, and up to 2 external stylesheets
    from urllib.parse import urljoin

    style_blocks = [tag.get_text() for tag in soup.find_all("style")]
    inline_attrs = [str(tag.get("style", "")) for tag in soup.find_all(attrs={"style": True})[:40]]
    external_css_urls: list[str] = []
    for link in soup.find_all("link", rel=lambda v: v and "stylesheet" in str(v).lower()):
        href = link.get("href")
        if href and len(external_css_urls) < 2:
            abs_css = urljoin(safe_url, str(href))
            try:
                external_css_urls.append(validate_safe_url(abs_css))
            except Exception:
                pass

    if external_css_urls:
        with httpx.Client(timeout=6.0, follow_redirects=False) as css_client:
            for css_url in external_css_urls:
                try:
                    css_resp = css_client.get(css_url, headers=headers)
                    if css_resp.status_code == 200:
                        style_blocks.append(css_resp.text[:100_000])
                except Exception:
                    pass

    style_text = "\n".join(style_blocks + inline_attrs)

    fonts = re.findall(r"font-family\s*:\s*([^;}{]+)", style_text, flags=re.IGNORECASE)
    css_vars = dict(re.findall(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]+)", style_text))
    hex_colors = list(dict.fromkeys(re.findall(r"#[0-9a-fA-F]{6}\b", style_text)))[:12]

    # Infer background & accent from CSS variables or observed hexes
    bg_hex = None
    accent_hex = None
    for k, v in css_vars.items():
        lk = k.lower()
        m = re.search(r"#[0-9a-fA-F]{6}\b", v)
        if m:
            if not bg_hex and any(tok in lk for tok in ("bg", "background", "canvas", "surface")):
                bg_hex = m.group(0)
            elif not accent_hex and any(tok in lk for tok in ("accent", "primary", "brand")):
                accent_hex = m.group(0)
    if not bg_hex and theme_color.startswith("#") and len(theme_color) == 7:
        bg_hex = theme_color
    if not bg_hex and hex_colors:
        bg_hex = hex_colors[0]
    if not accent_hex and len(hex_colors) > 1:
        accent_hex = hex_colors[1]
    elif not accent_hex and hex_colors:
        accent_hex = hex_colors[0]

    # Determine theme polarity from observed background luminance or HTML/body class hints
    body_classes = " ".join((soup.body.get("class") or []) if soup.body else []).lower()
    html_classes = " ".join((soup.html.get("class") or []) if soup.html else []).lower()
    theme_observed = False
    theme_mode = "light"
    if bg_hex:
        r, g, b = int(bg_hex[1:3], 16), int(bg_hex[3:5], 16), int(bg_hex[5:7], 16)
        theme_mode = "dark" if _relative_luminance(r, g, b) < 0.42 else "light"
        theme_observed = True
    elif "dark" in body_classes or "dark" in html_classes:
        theme_mode = "dark"
        theme_observed = True

    fonts_clean = [f.strip().strip("\"'") for f in fonts[:6]]
    joined_fonts = " ".join(fonts_clean).lower()
    typo_style = (
        "technical_mono"
        if any(k in joined_fonts for k in ("mono", "consolas", "courier", "jetbrains"))
        else "editorial_serif"
        if any(k in joined_fonts for k in ("serif", "georgia", "newsreader", "instrument serif", "playfair"))
        else "geometric_sans"
    )

    has_nav = bool(soup.find("nav"))
    has_aside = bool(soup.find("aside"))
    has_table = bool(soup.find("table"))
    nav_pattern = "sidebar" if has_aside else "top_bar" if has_nav else "minimal"
    interactive_count = len(soup.find_all(["a", "button", "input", "select"]))
    density = "compact" if (has_table or interactive_count >= 25) else "spacious" if interactive_count <= 8 else "balanced"

    return {
        "url": safe_url,
        "page_title": title,
        "meta_description": meta_desc,
        "theme_mode": theme_mode,
        "background_hex": bg_hex,
        "accent_hex": accent_hex,
        "estimated_density": density,
        "typography_style": typo_style,
        "fonts_detected": fonts_clean,
        "colors_detected": hex_colors,
        "css_variables_count": len(css_vars),
        "navigation_pattern": nav_pattern,
        "has_table": has_table,
        "theme_observed": theme_observed,
        "source_method": "dom_css_inspection",
    }


def analyze_text_description(description: str) -> dict[str, Any]:
    """Analyze a user-provided design description using AI provider with deterministic fallback."""
    lower = description.lower()
    theme_mode = "dark" if any(k in lower for k in ["dark", "noir", "charcoal", "obsidian"]) else "light"
    density = (
        "compact"
        if any(k in lower for k in ["dense", "compact", "data-rich", "terminal", "ide"])
        else "spacious"
        if any(k in lower for k in ["spacious", "editorial", "airy", "minimal"])
        else "balanced"
    )
    nav = (
        "sidebar"
        if "sidebar" in lower
        else "command_palette"
        if "command" in lower
        else "top_bar"
    )
    typography = (
        "editorial_serif"
        if any(k in lower for k in ["serif", "editorial", "magazine"])
        else "technical_mono"
        if any(k in lower for k in ["mono", "terminal", "developer"])
        else "geometric_sans"
    )

    fallback = {
        "theme_mode": theme_mode,
        "estimated_density": density,
        "navigation_pattern": nav,
        "typography_style": typography,
        "keywords": [w for w in ["dark", "light", "compact", "spacious", "sidebar", "editorial", "minimal"] if w in lower],
        "source_method": "deterministic_nlp_parser",
    }

    ai = get_ai_client()
    res = ai.generate_structured(
        prompt=(
            "Extract structured UI design attributes from this description as JSON with keys: "
            "theme_mode (dark|light), estimated_density (compact|balanced|spacious), "
            "navigation_pattern (sidebar|top_bar|command_palette|minimal), "
            "typography_style (geometric_sans|editorial_serif|technical_mono).\n"
            f"Description: {description}"
        ),
        fallback_payload=fallback,
    )
    parsed = res.parsed_json or fallback
    parsed["ai_provider"] = res.provider
    parsed["ai_model"] = res.model
    return parsed
