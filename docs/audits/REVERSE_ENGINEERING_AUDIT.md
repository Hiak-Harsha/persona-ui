# PERSONA UI — Reverse Engineering & Core Failure Audit (P0)

Generated from direct static and runtime inspection of `C:\Users\madha\persona-ui`.

## 1. Executive Summary: Why Current Recommendations Are Generic

Despite having 11 backend engines, a Next.js frontend, an MCP server, and a CLI, **the end-to-end intelligence pipeline drops or overwrites learned signals at four critical seams**:

1. **Preference Key Mismatch (`preference_learning.py` vs downstream engines):**
   - `TRAINING_DIMENSIONS` trains 9 keys: `surface_philosophy`, `layout_architecture`, `typography_style`, `navigation_style`, `ux_micro_experience`, `data_display_grammar`, `motion_intensity`, `accessibility_contrast_priority`, `loading_experience`.
   - `project_context.py`, `ux_intelligence.py`, and `ui_generation.py` read **different keys**: `information_density`, `theme_mode`, `editing_pattern`, `border_radius`.
   - **Result:** 6 of 9 trained preference dimensions are never read during generation.
2. **Bradley–Terry Pairwise Scoring Bugs (`preference_learning.py`):**
   - `_bradley_terry_update` compares `pref.bt_score` against a hardcoded `1.0` loser score instead of maintaining per-option latent scores.
   - `get_next_training_pair` only ever pairs `opts[0]` and `opts[1]`, ignoring options 2 and 3 in 4-option dimensions.
   - Frontend `PreferenceStudioSection.tsx` (`options.length >= 3`) sends only a single winner-vs-one-loser pair and discards the other two options.
3. **Passive Project Context & Hardcoded Generation (`project_context.py`, `designs.py`, `ui_generation.py`):**
   - `calculate_recommended_preferences` computes scored domain recommendations, but `effective_decisions` ignores them—they remain passive JSON in `context_brief`.
   - `designs.py:generate_design` calls `execute_remix(dna_map, {}, "")` with an empty `property_map`, discarding all references except the first.
   - `ui_generation.py:generate_design_artifacts` discards `composed_dna` background, surface, text, spacing, and motion values, substituting hardcoded dark/light palettes and fixed tokens.
   - Only a single design direction is generated instead of multiple comparable candidates with trade-offs and confidence.
4. **Shallow Reference Ingestion (`reference_intelligence.py`, `design_dna.py`):**
   - `analyze_public_url` only parses inline `<style>` tags (ignoring `<link rel="stylesheet">`, CSS custom properties, and JS-rendered SPAs) and omits `theme_mode`, `background_hex`, `accent_hex`, `estimated_density`, and `typography_style`.
   - `build_design_dna` falls back to `theme_mode="dark"`, `#0f1115`, `balanced`, `geometric_sans` whenever URL signals are missing.

---

## 2. Subsystem Status Matrix

| Subsystem | Status | Key Evidence & Gaps |
| :--- | :--- | :--- |
| Reference Ingestion (`reference_intelligence.py`, `design_dna.py`) | `PARTIALLY_IMPLEMENTED` | Image quantization + inline `<style>` URL parsing work; external CSS, computed DOM styles, and provenance separation (observed vs inferred) are missing. |
| Semantic Search (`semantic_search.py`) | `PARTIALLY_IMPLEMENTED` | Lexical `Counter` cosine similarity with 6 synonyms; `pgvector` is declared in `docker-compose.yml` but unused in `backend/app/`. |
| Preference Learning (`preference_learning.py`, `profile_manager.py`) | `PARTIALLY_IMPLEMENTED` | 5-layer inheritance works except `base_profile_id` is ignored; BT scoring has hardcoded `1.0` bug; key names mismatch generation engines. |
| Design Decision & Recommendation Engine (`project_context.py`, `ux_intelligence.py`) | `PARTIALLY_IMPLEMENTED` | No multi-candidate generation, no multi-objective ranking, no conflict resolution, and calculated recommendations are not applied. |
| Design Remix (`remix_engine.py`) | `PARTIALLY_IMPLEMENTED` | Property-map selection + 3 conflict checks work; `theme_mode` override doesn't update hex palette; `simplify_interactions` isn't applied. |
| Contract & Code Generation (`ui_generation.py`) | `PARTIALLY_IMPLEMENTED` | Generates CSS vars + Tailwind + minimal `<main>` React/Vue/Svelte stubs; discards `composed_dna` palette/spacing/motion. |
| Visual & Quality Evaluation (`quality_engine.py`) | `PARTIALLY_IMPLEMENTED` | Contrast + basic HTML checks work; `playwright` is not installed in `.venv`; Playwright redirect SSRF risk; `WCAG_AAA` (7:1) and secondary color pairs unchecked. |
| Frontend (`frontend/src/`) | `PARTIALLY_IMPLEMENTED` | Cohesive warm-paper UI wired to API; drops `recommendations`, `anti_patterns_detected`, `provenance`, `tailwind_config`, `skill_markdown`; URL ingestion & live URL audit unexposed; no URL routing or onboarding. |
| MCP Server (`mcp/server.py`) | `PARTIALLY_IMPLEMENTED` | 8 tools over stdio JSON-RPC; missing `list_projects`, `remix_design`, `audit_url`, `search_references` semantic/filter args, reference ingestion, and component/training tools. |
| CLI (`cli/persona_ui_cli.py`) | `PARTIALLY_IMPLEMENTED` | 9 commands; no env var fallback; `audit`/`check` lack `--use-browser`; `setup-agent` hardcodes repo path and only writes Antigravity `SKILL.md`. |
| Infra / DB / Redis | `PARTIALLY_IMPLEMENTED` | `main.py` runs `create_all` on startup instead of Alembic; Redis is in `docker-compose.yml` but unused; rate limiter is in-memory per-process. |
| Automated Tests (`backend/tests/`) | `PARTIALLY_IMPLEMENTED` | 4 backend tests pass (`pytest`); 0 tests for frontend, MCP, CLI, extension, Alembic, or Playwright audits. |
