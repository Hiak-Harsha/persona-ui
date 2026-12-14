from typing import Any


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return (128, 128, 128)
    return tuple(int(cleaned[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _linear_channel(c: int) -> float:
    s = c / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def wcag_contrast_ratio(hex1: str, hex2: str) -> float:
    r1, g1, b1 = _hex_to_rgb(hex1)
    r2, g2, b2 = _hex_to_rgb(hex2)
    l1 = 0.2126 * _linear_channel(r1) + 0.7152 * _linear_channel(g1) + 0.0722 * _linear_channel(b1)
    l2 = 0.2126 * _linear_channel(r2) + 0.7152 * _linear_channel(g2) + 0.0722 * _linear_channel(b2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def evaluate_design_contract(contract: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a Personal Design Contract with measurable evidence and anti-slop detection."""
    tokens = contract.get("tokens", {})
    colors = tokens.get("colors", {})
    typography = tokens.get("typography", {})
    spacing = tokens.get("spacing", {})
    radius = tokens.get("radius", {})
    ux = contract.get("ux_specification", {})

    evidence: list[dict[str, Any]] = []
    anti_patterns: list[dict[str, str]] = []
    recommendations: list[str] = []

    # 1. Color contrast check (WCAG)
    bg = colors.get("bg", "#0b0e14")
    fg = colors.get("text_primary", "#f1f5f9")
    contrast = wcag_contrast_ratio(bg, fg)
    contrast_score = 100.0 if contrast >= 7.0 else 85.0 if contrast >= 4.5 else 45.0
    evidence.append(
        {
            "check": "wcag_text_contrast",
            "measured_value": f"{contrast}:1",
            "threshold": ">= 4.5:1 (AA)",
            "passed": contrast >= 4.5,
        }
    )
    if contrast < 4.5:
        recommendations.append(f"Increase text contrast between {fg} and {bg} (currently {contrast}:1, need >= 4.5:1).")

    # 2. Anti-slop: excessive border radius
    md_radius_str = str(radius.get("md", "6px")).replace("px", "")
    try:
        md_radius = int(md_radius_str)
    except ValueError:
        md_radius = 6
    if md_radius > 16:
        anti_patterns.append(
            {
                "pattern": "excessive_rounded_corners",
                "detail": f"Base border-radius {md_radius}px exceeds 16px threshold, risking generic bubbly card aesthetics.",
            }
        )
        recommendations.append("Reduce base border-radius to 4px-10px for sharper visual hierarchy.")

    # 3. Typography hierarchy
    scale_ratio = float(typography.get("scale_ratio", 1.2))
    typo_score = 92.0 if 1.12 <= scale_ratio <= 1.35 else 68.0
    evidence.append(
        {
            "check": "typography_scale_ratio",
            "measured_value": scale_ratio,
            "threshold": "1.12 - 1.35",
            "passed": 1.12 <= scale_ratio <= 1.35,
        }
    )

    # 4. Spacing consistency
    unit_px = int(spacing.get("unit_px", 4))
    spacing_score = 95.0 if unit_px in (4, 8) else 72.0
    evidence.append(
        {
            "check": "spacing_base_grid",
            "measured_value": f"{unit_px}px",
            "threshold": "4px or 8px grid",
            "passed": unit_px in (4, 8),
        }
    )

    # 5. UX & Interaction completeness
    states = ux.get("state_requirements", {})
    has_states = all(k in states for k in ("empty_state", "loading_state", "error_state"))
    ux_score = 94.0 if has_states else 60.0
    evidence.append(
        {
            "check": "ux_state_completeness",
            "measured_value": list(states.keys()),
            "threshold": "empty_state, loading_state, error_state",
            "passed": has_states,
        }
    )

    # 6. Accessibility & Keyboard contract completeness
    a11y = ux.get("accessibility_rules", {})
    resp = ux.get("responsive_interaction", {})
    has_focus = bool(a11y.get("focus_ring"))
    has_reduced_motion = bool(a11y.get("reduced_motion"))
    touch_px = int(resp.get("touch_target_min_px", 44)) if resp else 44
    a11y_passed = has_focus and has_reduced_motion and touch_px >= 44
    a11y_score = 96.0 if a11y_passed else 65.0
    evidence.append(
        {
            "check": "accessibility_and_keyboard_contract",
            "measured_value": {"focus_ring": has_focus, "reduced_motion": has_reduced_motion, "touch_px": touch_px},
            "threshold": "focus_ring + reduced_motion + touch_target >= 44px",
            "passed": a11y_passed,
        }
    )
    if not a11y_passed:
        recommendations.append("Ensure focus_ring, prefers-reduced-motion, and >= 44px touch targets are defined.")

    dimension_scores = {
        "color_contrast": contrast_score,
        "typography_hierarchy": typo_score,
        "spacing_consistency": spacing_score,
        "ux_completeness": ux_score,
        "accessibility_contract": a11y_score,
        "anti_slop_cleanliness": 100.0 if not anti_patterns else max(50.0, 100.0 - 20.0 * len(anti_patterns)),
    }
    overall_score = round(sum(dimension_scores.values()) / len(dimension_scores), 1)

    return {
        "overall_score": overall_score,
        "dimension_scores": dimension_scores,
        "anti_patterns_detected": anti_patterns,
        "evidence": evidence,
        "recommendations": recommendations,
    }


def audit_html_document(html: str, source_label: str = "html") -> dict[str, Any]:
    """Audit rendered or static HTML for WCAG accessibility landmarks, semantics, and AI-slop patterns."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html[:400_000], "html.parser")
    evidence: list[dict[str, Any]] = []
    anti_patterns: list[dict[str, str]] = []
    recommendations: list[str] = []

    html_tag = soup.find("html")
    has_lang = bool(html_tag and html_tag.get("lang"))
    has_main = bool(soup.find("main"))
    has_viewport = bool(soup.find("meta", attrs={"name": "viewport"}))

    imgs = soup.find_all("img")
    missing_alt = sum(1 for img in imgs if img.get("alt") is None)

    inputs = [i for i in soup.find_all("input") if i.get("type") not in ("hidden", "submit", "button")]
    unlabeled_inputs = sum(
        1 for inp in inputs if not (inp.get("aria-label") or inp.get("aria-labelledby") or inp.get("id"))
    )

    evidence.extend([
        {"check": "html_lang_attribute", "measured_value": has_lang, "threshold": "True", "passed": has_lang},
        {"check": "semantic_main_landmark", "measured_value": has_main, "threshold": "True", "passed": has_main},
        {"check": "responsive_viewport_meta", "measured_value": has_viewport, "threshold": "True", "passed": has_viewport},
        {"check": "images_have_alt", "measured_value": f"{len(imgs) - missing_alt}/{len(imgs)}", "threshold": "0 missing", "passed": missing_alt == 0},
        {"check": "inputs_labeled", "measured_value": f"{len(inputs) - unlabeled_inputs}/{len(inputs)}", "threshold": "0 unlabeled", "passed": unlabeled_inputs == 0},
    ])

    if not has_lang:
        recommendations.append("Add a lang attribute to <html> (e.g., <html lang='en'>) for screen readers.")
    if not has_main:
        recommendations.append("Wrap primary page content in a <main> landmark.")
    if not has_viewport:
        recommendations.append("Add <meta name='viewport' content='width=device-width, initial-scale=1'> for mobile responsiveness.")
    if missing_alt:
        recommendations.append(f"Add alt attributes to {missing_alt} <img> element(s).")
    if unlabeled_inputs:
        recommendations.append(f"Add id/label or aria-label to {unlabeled_inputs} <input> element(s).")

    # Anti-slop heuristics on class names
    all_classes = " ".join(" ".join(el.get("class", [])) for el in soup.find_all(True))
    gradient_hits = all_classes.count("bg-gradient-")
    blur_hits = all_classes.count("backdrop-blur")
    bubbly_hits = all_classes.count("rounded-3xl") + all_classes.count("rounded-2xl")

    if gradient_hits >= 4:
        anti_patterns.append({"pattern": "excessive_gradients", "detail": f"Detected {gradient_hits} gradient utility classes."})
    if blur_hits >= 3:
        anti_patterns.append({"pattern": "unnecessary_glassmorphism", "detail": f"Detected {blur_hits} backdrop-blur utility classes."})
    if bubbly_hits >= 6:
        anti_patterns.append({"pattern": "excessive_rounded_cards", "detail": f"Detected {bubbly_hits} oversized rounded-2xl/3xl classes."})

    passed_count = sum(1 for e in evidence if e["passed"])
    base_score = round((passed_count / len(evidence)) * 100.0, 1)
    overall_score = max(0.0, round(base_score - 8.0 * len(anti_patterns), 1))

    return {
        "source": source_label,
        "overall_score": overall_score,
        "anti_patterns_detected": anti_patterns,
        "evidence": evidence,
        "recommendations": recommendations,
    }


def audit_with_playwright(url: str) -> dict[str, Any] | None:
    """Run headless Chromium inspection on a URL to measure real computed layout, overflow, and focusability."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.goto(url, wait_until="networkidle", timeout=15000)
            metrics = page.evaluate(
                """() => {
                    const docEl = document.documentElement;
                    const body = document.body;
                    const hasHorizontalOverflow = docEl.scrollWidth > window.innerWidth;
                    const interactiveCount = document.querySelectorAll('a, button, input, select, textarea').length;
                    const h1 = document.querySelector('h1');
                    const h1FontSize = h1 ? parseFloat(getComputedStyle(h1).fontSize) : 0;
                    const bodyFontSize = body ? parseFloat(getComputedStyle(body).fontSize) : 16;
                    return {
                        title: document.title,
                        hasHorizontalOverflow,
                        interactiveCount,
                        h1FontSize,
                        bodyFontSize,
                        html: docEl.outerHTML
                    };
                }"""
            )
            browser.close()
    except Exception:
        return None

    base = audit_html_document(metrics["html"], url)
    overflow = bool(metrics["hasHorizontalOverflow"])
    ratio = round(metrics["h1FontSize"] / max(metrics["bodyFontSize"], 1), 2) if metrics["h1FontSize"] else 0.0

    base["evidence"].extend([
        {
            "check": "playwright_no_horizontal_overflow",
            "measured_value": not overflow,
            "threshold": "no overflow at 1280px",
            "passed": not overflow,
        },
        {
            "check": "playwright_computed_heading_ratio",
            "measured_value": ratio,
            "threshold": ">= 1.25",
            "passed": ratio >= 1.25 or ratio == 0.0,
        },
    ])
    if overflow:
        base["recommendations"].append("Fix horizontal overflow at 1280px desktop viewport.")
    base["audit_mode"] = "playwright_headless_chromium"
    return base
