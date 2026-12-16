from typing import Any

from app.engines.design_dna import detect_dna_conflicts
from app.models.reference import DesignDNA


def _parse_instruction_overrides(instruction: str) -> dict[str, Any]:
    lower = instruction.lower()
    overrides: dict[str, Any] = {}
    if "compact" in lower or "denser" in lower:
        overrides["density"] = "compact"
    elif "spacious" in lower or "airy" in lower:
        overrides["density"] = "spacious"

    if "dark" in lower:
        overrides["theme_mode"] = "dark"
    elif "light" in lower:
        overrides["theme_mode"] = "light"

    if "simplify" in lower or "minimal" in lower:
        overrides["simplify_interactions"] = True
    return overrides


def execute_remix(
    dna_by_ref_id: dict[str, DesignDNA],
    property_map: dict[str, str],
    instruction: str = "",
) -> dict[str, Any]:
    """Combine selected properties from multiple Design DNAs, detect conflicts, and preserve provenance."""
    ordered_ids = list(dna_by_ref_id.keys())
    default_id = ordered_ids[0]

    def _pick(prop: str) -> tuple[str, DesignDNA]:
        ref_id = property_map.get(prop, default_id)
        if ref_id not in dna_by_ref_id:
            ref_id = default_id
        return ref_id, dna_by_ref_id[ref_id]

    color_ref, color_dna = _pick("colors")
    typo_ref, typo_dna = _pick("typography")
    layout_ref, layout_dna = _pick("layout")
    nav_ref, nav_dna = _pick("navigation")
    spacing_ref, spacing_dna = _pick("spacing")
    motion_ref, motion_dna = _pick("motion")

    selected_parts = {
        "colors": dict(color_dna.color_system or {}),
        "typography": dict(typo_dna.typography_system or {}),
        "layout": {
            **dict(layout_dna.layout_system or {}),
            "navigation_pattern": (nav_dna.layout_system or {}).get("navigation_pattern", "sidebar"),
        },
        "spacing": dict(spacing_dna.spacing_system or {}),
        "motion": dict(motion_dna.motion_system or {}),
    }

    inst_overrides = _parse_instruction_overrides(instruction)
    if "density" in inst_overrides:
        selected_parts["layout"]["density"] = inst_overrides["density"]
        selected_parts["spacing"]["base_unit_px"] = 4 if inst_overrides["density"] == "compact" else 8
    if "theme_mode" in inst_overrides:
        new_mode = inst_overrides["theme_mode"]
        if selected_parts["colors"].get("theme_mode") != new_mode:
            selected_parts["colors"]["theme_mode"] = new_mode
            if new_mode == "dark":
                selected_parts["colors"]["background"] = "#0e0f12"
                selected_parts["colors"]["surface"] = "#16181d"
                selected_parts["colors"]["text_primary"] = "#f3f4f6"
            else:
                selected_parts["colors"]["background"] = "#f6f5f1"
                selected_parts["colors"]["surface"] = "#ffffff"
                selected_parts["colors"]["text_primary"] = "#141413"
    if inst_overrides.get("simplify_interactions"):
        selected_parts["motion"] = {"intensity": "minimal", "duration_ms": 90}

    conflicts = detect_dna_conflicts(selected_parts)

    provenance = {
        "colors": color_ref,
        "typography": typo_ref,
        "layout": layout_ref,
        "navigation": nav_ref,
        "spacing": spacing_ref,
        "motion": motion_ref,
        "instruction_overrides": inst_overrides,
    }

    return {
        "composed_dna": selected_parts,
        "conflicts_detected": conflicts,
        "provenance": provenance,
    }
