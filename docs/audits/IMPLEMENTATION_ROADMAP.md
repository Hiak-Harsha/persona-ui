# PERSONA UI — Implementation Roadmap & Vertical Slice Plan

## Vertical Slice Target (First End-to-End Proof)
Before broad expansion, prove the core loop end-to-end:
1. Ingest **3 genuinely different reference interfaces** (e.g., dense dark developer tool, editorial light serif, structured analytics workspace) with rich Design DNA + observed vs. inferred provenance.
2. Create a **project brief** and resolve a **real preference profile** (with fixed key alignment and multi-option Bradley–Terry scoring).
3. Generate **3 distinct design directions (candidates)** with transparent multi-objective scores, conflict detection, trade-offs, and evidence-grounded recommendations.
4. Select a direction, generate a **usable Design Contract** (honoring `composed_dna`, tokens, UX rules, framework artifacts).
5. **Evaluate a rendered interface** (DOM + computed styles + WCAG + anti-slop) against the selected direction and record feedback.

## Phased Execution Plan

| Phase | Scope | Key Files | Status |
| :--- | :--- | :--- | :--- |
| **P0** | Repository, engine, frontend, MCP, CLI, infra audit | `docs/audits/REVERSE_ENGINEERING_AUDIT.md` | `IMPLEMENTED` |
| **P1** | Fix preference key mismatch, BT per-option scoring, `base_profile_id`, passive `project_context` | `backend/app/engines/preference_learning.py`, `profile_manager.py`, `project_context.py`, `ux_intelligence.py` | `IN_PROGRESS` |
| **P2** | Upgrade reference ingestion (external CSS, CSS vars, observed vs inferred provenance) & hybrid semantic search | `backend/app/engines/reference_intelligence.py`, `design_dna.py`, `semantic_search.py` | `PENDING` |
| **P3–P4** | Build multidimensional Design Decision Engine (3 candidates, multi-objective ranking, conflict detection, concrete recommendations) | `backend/app/engines/decision_engine.py`, `designs.py`, `schemas/project.py` | `PENDING` |
| **P5** | Upgrade Remix & Contract Generation (preserve `composed_dna` palettes/spacing/motion, full UX & framework contracts) | `backend/app/engines/remix_engine.py`, `ui_generation.py` | `PENDING` |
| **P6** | Upgrade Visual & UX Evaluation (WCAG AA/AAA, all color pairs, Playwright-safe SSRF, DOM/computed style audit) | `backend/app/engines/quality_engine.py`, `core/ssrf.py` | `PENDING` |
| **P7** | Upgrade Frontend Workspace (render recommendations/provenance/anti-patterns, Design Direction & Audit Studio, URL ingestion, fix a11y/bugs) | `frontend/src/components/*`, `frontend/src/app/page.tsx` | `PENDING` |
| **P8–P9** | Harden Backend, MCP (`list_projects`, `generate_design_directions`, `remix_design`, `audit_url`, `ingest_reference`), CLI (`--use-browser`, env fallback) | `mcp/server.py`, `cli/persona_ui_cli.py`, `backend/app/main.py`, `core/*` | `PENDING` |
| **P10** | Comprehensive backend, MCP, CLI, and frontend build/E2E verification | `backend/tests/*` | `PENDING` |
