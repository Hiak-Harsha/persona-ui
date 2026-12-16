import math
import re
from collections import Counter
from typing import Iterable

from app.models.reference import DesignReference

TOKEN_SYNONYMS: dict[str, list[str]] = {
    "calm": ["spacious", "minimal", "quiet", "editorial", "light", "airy"],
    "dense": ["compact", "tabular", "power", "keyboard", "developer", "analytics", "high"],
    "dark": ["obsidian", "monochrome", "noir", "night"],
    "light": ["alabaster", "paper", "bright", "clean", "white"],
    "serif": ["editorial", "newsreader", "instrument", "literary", "typography"],
    "mono": ["monospace", "technical", "code", "terminal", "jetbrains", "tabular"],
    "dashboard": ["analytics", "metrics", "kpi", "workspace", "panel", "grid"],
    "table": ["tabular", "ledger", "rows", "columns", "data", "compact"],
    "minimal": ["clean", "quiet", "restrained", "hairline", "uncluttered"],
    "command": ["palette", "keyboard", "shortcut", "launcher", "cmdk"],
    "settings": ["preferences", "configuration", "inline", "form"],
    "research": ["ai_research", "reading", "canvas", "longform"],
    "developer": ["developer_tool", "ide", "terminal", "cli", "engineering"],
    "accessible": ["wcag", "contrast", "aaa", "focus", "keyboard"],
}


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9_]+", text.lower())
    expanded = list(words)
    for w in words:
        if w in TOKEN_SYNONYMS:
            expanded.extend(TOKEN_SYNONYMS[w])
    return expanded


def _trigrams(text: str) -> Counter[str]:
    cleaned = re.sub(r"\s+", " ", text.lower()).strip()
    if len(cleaned) < 3:
        return Counter([cleaned] if cleaned else [])
    return Counter(cleaned[i : i + 3] for i in range(len(cleaned) - 2))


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
            str((ref.dna.ux_patterns or {}).get("navigation_model", "")),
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
    """Hybrid semantic + trigram + DesignDNA confidence ranking."""
    ref_list = list(refs)
    if not ref_list:
        return []

    q_tokens = Counter(_tokenize(query))
    q_trigrams = _trigrams(query)
    docs = [_reference_document(r) for r in ref_list]
    doc_tokens = [Counter(_tokenize(d)) for d in docs]

    # Compute simple IDF weights across the user's catalog
    n_docs = len(ref_list)
    df: Counter[str] = Counter()
    for dt in doc_tokens:
        for term in dt.keys():
            df[term] += 1

    def _tfidf_vec(counts: Counter[str]) -> Counter[str]:
        return Counter({k: v * (1.0 + math.log((1 + n_docs) / (1 + df.get(k, 0)))) for k, v in counts.items()})

    q_tfidf = _tfidf_vec(q_tokens)
    scored: list[tuple[float, DesignReference]] = []
    for ref, d_text, d_tok in zip(ref_list, docs, doc_tokens):
        lex_sim = _cosine_similarity(q_tfidf, _tfidf_vec(d_tok))
        tri_sim = _cosine_similarity(q_trigrams, _trigrams(d_text))
        conf_bonus = float(ref.dna.overall_confidence or 0.5) * 0.05 if ref.dna else 0.0
        hybrid = 0.72 * lex_sim + 0.28 * tri_sim + (conf_bonus if (lex_sim > 0.0 or tri_sim > 0.08) else 0.0)
        if lex_sim > 0.0 or tri_sim > 0.12:
            scored.append((hybrid, ref))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [ref for _, ref in scored]
