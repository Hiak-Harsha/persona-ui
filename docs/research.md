# Competitive & Technical Research — PERSONA UI

Date: 2026-12-12

## 1. Landscape Analysis

| Product / Project | Category | Strengths | Limitations / Gap PERSONA UI Solves |
|---|---|---|---|
| **Mobbin** | UI/UX Reference Library | Curated mobile/web flows, searchable screens | Static inspiration only; no personal preference learning, no Design DNA extraction, no code/token output |
| **Awwwards / Dribbble / Behance** | Design Showcase | High visual craft, creative direction | No structured design system extraction, no UX workflow modeling, licensing prohibits bulk scraping |
| **Figma / Figma Tokens** | Design Tooling | Industry standard for visual editing, Variables/Tokens | Manual authoring; does not learn user preferences across projects or adapt to project context automatically |
| **shadcn/ui & Radix UI** | Component Primitives | Accessible, unstyled/styled composable React primitives | Requires manual theming; does not know user's UX preferences (e.g. inline edit vs modal, density) |
| **Storybook / Chromatic** | Component Docs & Visual Regression | Isolated component testing, visual diffs | Testing tool only; no preference learning or project-context brief generation |
| **Playwright** | Browser Automation | Real DOM, accessibility tree, computed styles, screenshots | Infrastructure primitive; PERSONA UI uses it for real rendered UI evaluation |

## 2. Licensing & Ethical Collection Boundaries

- **Copyright & Terms of Service**: External websites (Mobbin, Dribbble, Awwwards, Behance) restrict automated scraping. PERSONA UI never bypasses authentication, paywalls, or robots/rate-limit controls.
- **Provenance over Redistribution**: When a user imports a permitted public URL or uploads a screenshot they own/curate, PERSONA UI extracts **structured Design DNA** (palettes, typographic ratios, spacing scales, layout patterns) and stores provenance metadata rather than redistributing copyrighted assets.

## 3. Preference Learning Research

- **Bradley-Terry Model**: Standard probabilistic model for pairwise comparisons $P(i \succ j) = \frac{p_i}{p_i + p_j}$. Transparent, mathematically grounded, and works with small sample sizes without requiring GPU fine-tuning.
- **Contextual Bandits / Scoped Profiles**: Separating Global vs. Category vs. Project-specific preferences prevents "preference overfitting" (e.g., forcing a dense dark developer dashboard style onto an editorial portfolio).
- **Explainability**: Every learned preference retains `observations`, `confidence`, `source` (explicit, implicit, contextual, experimental), and `evidence` so users can inspect, edit, or reset any rule.

## 4. Architectural Implications

1. **Personal Design Contract** as the canonical portable artifact consumed by humans, REST clients, CLI, and MCP agents.
2. **Modular Monolith** (FastAPI + SQLAlchemy + Alembic + Next.js) for fast, reliable vertical slices, with clean domain boundaries for future extraction.
3. **Provider-Independent AI**: Local Ollama (`llama3.2:latest` detected) + deterministic computer-vision/heuristic fallbacks (Pillow color quantization, WCAG contrast math, DOM/CSS parsing) so core functionality never breaks when external cloud APIs are unavailable.
