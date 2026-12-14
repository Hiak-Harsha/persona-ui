import math
import re
from collections import Counter
from typing import Iterable

from app.models.reference import DesignReference

TOKEN_SYNONYMS: dict[str, list[str]] = {
    "calm": ["spacious", "minimal", "quiet", "editorial", "light"],
    "dense": ["compact", "tabular", "power", "keyboard", "developer"],
    "dark": ["obsidian", "monochrome", "noir", "night"],
    "light": ["alabaster", "paper", "bright", "clean"],
    "serif": ["editorial", "newsreader", "instrument", "literary"],
    "mono": ["monospace", "technical", "code", "terminal"],
}


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9_]+", text.lower())
    expanded = list(words)
    for w in words:
        if w in TOKEN_SYNONYMS:
            expanded.extend(TOKEN_SYNONYMS[w])
    return expanded


def _reference_document(ref: DesignReference) -> str:
    parts = [ref.title, ref.category, ref.collection_name, ref.notes, " ".join(ref.tags or [])]
    if ref.dna:
        parts.extend([
            str((ref.dna.color_system or {}).get("theme_mode", "")),
            str((ref.dna.typography_system or {}).get("style", "")),
            str((ref.dna.typography_system or {}).get("heading_font", "")),
            str((ref.dna.layout_system or {}).get("density", "")),
            str((ref.dna.layout_system or {}).get("navigation_pattern", "")),
            str((ref.dna.shape_and_elevation or {}).get("border_style", "")),
        ])
    return " ".join(parts)


def _cosine_similarity(c1: Counter[str], c2: Counter[str]) -> float:
    if not c1 or not c2:
        return 0.0
    common = set(c1.keys()) & set(c2.keys())
    dot = sum(c1[k] * c2[k] for k in common)
    norm1 = math.sqrt(sum(v * v for v in c1.values()))
    norm2 = math.sqrt(sum(v * v for v in c2.values()))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


def semantic_rank_references(query: str, refs: Iterable[DesignReference]) -> list[DesignReference]:
    """Rank DesignReferences by DesignDNA + metadata semantic similarity to query."""
    q_vec = Counter(_tokenize(query))
    scored: list[tuple[float, DesignReference]] = []
    for ref in refs:
        doc_vec = Counter(_tokenize(_reference_document(ref)))
        sim = _cosine_similarity(q_vec, doc_vec)
        if sim > 0.0:
            scored.append((sim, ref))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [ref for _, ref in scored]
