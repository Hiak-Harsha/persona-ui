# PERSONA UI

[![CI](https://github.com/Hiak-Harsha/persona-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/Hiak-Harsha/persona-ui/actions/workflows/ci.yml)
[![Publish to PyPI](https://github.com/Hiak-Harsha/persona-ui/actions/workflows/publish.yml/badge.svg)](https://github.com/Hiak-Harsha/persona-ui/actions/workflows/publish.yml)
[![PyPI version](https://img.shields.io/pypi/v/persona-ui.svg)](https://pypi.org/project/persona-ui/)
[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](./LICENSE)
[![M8ven Trust Index](https://img.shields.io/badge/MCP-M8ven_Trust_Index-111111)](https://getm8ven.com/mcp/hiak-harsha/persona-ui)

**Personal Design Intelligence, Preference Learning & Universal UI/UX Engineering Infrastructure.**

PERSONA UI is the intelligence layer between **how an individual developer/designer prefers software to look and feel**, **what a specific project and its users require**, and **proven real-world UI/UX patterns**—outputting ranked design directions, portable **Personal Design Contracts**, CSS variables, Tailwind configurations, component specs, and multi-viewport Playwright audits.

> **Core Principle:** *You don't want every application to look the same. You want every application to feel like it was engineered by someone who understands your personal design standards and the project's real-world context.*

---

## Visual Tour

### 1. Design Intelligence Overview & System Telemetry
![PERSONA UI Overview](docs/images/overview.png)

### 2. Reference DNA Library & Top 20 Real-World UIs
Extract color palettes, typography systems, structural density, and honest observability provenance (`observed_properties`, `inferred_properties`, `unobservable_properties`) from screenshots, public URLs (including external stylesheets), or descriptions.

![Reference DNA Library](docs/images/references.png)

### 3. Adaptive Bradley–Terry Preference Studio
Per-option latent Bradley–Terry scoring across 9 visual and UX dimensions (`surface_philosophy`, `layout_architecture`, `typography_style`, `navigation_style`, `ux_micro_experience`, `data_display_grammar`, `motion_intensity`, `accessibility_contrast_priority`, `loading_experience`), rotating challengers to reduce uncertainty.

![Preference Training Studio](docs/images/preferences.png)

### 4. Projects & 3-Direction Multidimensional Decision Engine
Every project automatically retrieves the top 3 matching UI inspirations and synthesizes **3 distinct, ranked design directions** (`Precision Analytical`, `Balanced Studio`, `Editorial Canvas`) with 6-dimension scores, conflict resolution, trade-offs, and concrete engineering recommendations.

![Projects and 3 Ranked Design Directions](docs/images/projects-directions.png)

### 5. Design Remixing & Multi-Viewport Quality Audit
Combine properties across multiple references with conflict detection, evaluate WCAG AA (`4.5:1`) / AAA (`7.0:1`) contrast and anti-slop cleanliness, and run headless Chromium Playwright audits across Desktop (`1280×800`), Tablet (`768×1024`), and Mobile (`375×812`) viewports.

![Remix and Quality Audit](docs/images/remix-audit.png)

---

## Why PERSONA UI? (Before vs. After)

| Without PERSONA UI (Generic AI Output) | With PERSONA UI (Personal Design Intelligence) |
|---|---|
| Repeats generic dark-slate/purple-gradient card grids on every prompt | Synthesizes **3 ranked design directions** grounded in your preferences, project category, and top 3 matching inspirations |
| Gives vague advice (*"improve spacing"*, *"make it cleaner"*) | Outputs **11-part engineering recommendations** (problem, location, evidence, proposed change, trade-offs, verification criteria) |
| Ignores your UX habits (inline editing vs. modals, keyboard shortcuts) | Enforces learned UX & accessibility contracts (`⌘K`, `44px` mobile touch targets, WCAG AA/AAA) |
| Requires re-explaining your taste in every new repository | Persistent Bradley–Terry profile + **13-tool MCP server** (`persona-ui-mcp`) |
| No objective check for contrast, overflow, or AI slop | Automated WCAG contrast math + **multi-viewport Playwright audit** (`persona-ui audit <url> --use-browser`) |

---

## Hybrid Intelligence Architecture

PERSONA UI avoids relying on an LLM for everything. Measurable engineering properties use deterministic algorithms, while interpretation and synthesis use structured heuristics or local/hosted models:

```mermaid
flowchart LR
    R[20+ UI Inspirations & URLs/Screenshots] --> DNA[Design DNA & Provenance]
    U[User Pairwise & Correction Feedback] --> BT[Bradley-Terry & 5-Layer Inheritance]
    P[Project Context & Domain Signals] --> DE[Multidimensional Decision Engine]
    DNA --> DE
    BT --> DE
    DE --> C[3 Ranked Directions + Trade-offs + Conflicts]
    C --> SPEC[Personal Design Contract + Tokens + CSS/Tailwind]
    SPEC --> QA[WCAG + Anti-Slop + Multi-Viewport Playwright Audit]
    QA -->|Corrections & Evidence| U
```

| Responsibility | Approach | Implementation |
| :--- | :--- | :--- |
| Contrast, spacing & token validation | Deterministic algorithms | `quality_engine.py` (`wcag_contrast_ratio`, `4px`/`8px` grid, AA/AAA) |
| Preference ranking & confidence | Per-option Bradley–Terry + margin uncertainty | `preference_learning.py` |
| Profile inheritance & isolation | 5-layer deterministic resolution | `profile_manager.py` (Org → Global → Category → Project → Component) |
| Reference retrieval | Hybrid TF-IDF + char trigram + DNA confidence | `semantic_search.py` |
| Screenshot & URL extraction | Pillow quantization + CSS var / external `<link>` parser + optional Ollama Vision | `reference_intelligence.py`, `design_dna.py` |
| Multi-direction reasoning | 6-dimension weighted scoring + conflict detector | `decision_engine.py` |
| Rendered UI & responsive audit | Headless Chromium across `1280px`, `768px`, `375px` + SSRF route guard | `quality_engine.py` (`audit_with_playwright`) |

---

## Top 20 Curated Real-World UI/UX Inspirations

Every new workspace includes (and automatically queries) 20 curated Design DNAs spanning developer tools, AI research, analytics, productivity, SaaS, e-commerce, marketing, and portfolios:

| # | Inspiration | Category | Core Design Traits |
|---|---|---|---|
| 1 | **Linear** | `developer_tool` | Precision dark workspace, `1px` hairlines, `⌘K` command-first |
| 2 | **Vercel (Geist)** | `developer_tool` | Stark monochrome, sharp `4px` geometry, high contrast |
| 3 | **Stripe** | `saas` | Luminous clarity, crisp typographic hierarchy, structured docs/forms |
| 4 | **Figma** | `productivity` | Multi-pane canvas + sticky 240px inspector, compact toolbars |
| 5 | **Notion** | `productivity` | Calm knowledge canvas, inline block editing, minimal chrome |
| 6 | **Raycast** | `productivity` | Command-first launcher, keyboard-driven zero-chrome speed |
| 7 | **Supabase** | `developer_tool` | Dark slate console, emerald accents, inline SQL/table studio |
| 8 | **GitHub** | `developer_tool` | High-density code/issue ledger, keyboard shortcuts, `1px` rows |
| 9 | **Grafana / Bloomberg** | `analytics` | Telemetry terminal density, tabular numerals, dark contrast |
| 10 | **TradingView** | `analytics` | Financial charting workbench, zero-waste split inspector |
| 11 | **Koyfin** | `analytics` | Institutional financial analytics, compact tabular-nums |
| 12 | **Arc Browser** | `productivity` | Spatial vertical workspace sidebar, split-pane tabs |
| 13 | **Framer** | `marketing` | Expressive dark showcase, display scale, spring motion |
| 14 | **Perplexity** | `ai_research` | 68ch reading column, inline citation chips, quiet rail |
| 15 | **Read.cv** | `portfolio` | Quiet editorial portfolio, generous negative space |
| 16 | **Shopify Polaris** | `ecommerce` | WCAG AA/AAA commerce admin, predictable save bars & forms |
| 17 | **shadcn/ui** | `developer_tool` | Composable Radix + Tailwind primitives, semantic CSS vars |
| 18 | **Teenage Engineering / Braun** | `developer_tool` | Tactile hardware instrument aesthetics, crisp grid discipline |
| 19 | **Editorial Architectural** | `ai_research` | Warm alabaster paper (`#F6F5F1`) + vermilion ink (`#D9480F`) |
| 20 | **Nordic Editorial Studio** | `marketing` | Muted sage-stone (`#EEF1EE`), deep forest ink, asymmetric 12-col |

---

## Developer Ecosystem (PyPI, MCP, CLI & Extension)

### 1. Install from PyPI (CLI + MCP)
```powershell
pip install persona-ui
```

### 2. Model Context Protocol (MCP) Server — 13 Tools
Register `persona-ui` in one command after generating an API key in **07 · Integrations**:
```powershell
persona-ui --api-url http://127.0.0.1:8020 --api-key pui_your_key setup-agent --target all
```
Or configure manually (`persona-ui-mcp` or `python mcp/server.py` with `PERSONA_UI_API_URL` and `PERSONA_UI_API_KEY` / `PERSONA_UI_TOKEN`):

- **Profile & Feedback:** `get_my_profile`, `submit_preference_feedback`
- **References & Remixing:** `search_references`, `ingest_reference_url`, `remix_design`
- **Projects & Contracts:** `list_projects`, `create_project`, `generate_design_directions`, `generate_design_contract`, `get_project_contract`, `get_project_tokens`
- **Quality & Audits:** `evaluate_design`, `audit_url`

### 3. Developer CLI
```powershell
# Inspect profile, projects, and 3 ranked design directions
persona-ui --api-key pui_your_key profile
persona-ui --api-key pui_your_key projects
persona-ui --api-key pui_your_key directions <project_id>

# Export CSS variables & audit a live URL with Playwright
persona-ui --api-key pui_your_key tokens <project_id> --out tokens.css
persona-ui --api-key pui_your_key audit http://127.0.0.1:3000 --use-browser
persona-ui --api-key pui_your_key check http://127.0.0.1:3000 --min-score 80
```

### 4. Browser Extension (`extension/`)
Chrome MV3 extension (`manifest.json`, `popup.html`, `popup.js`) for one-click visible-tab screenshot capture directly into `/api/v1/references/upload`.

---

## Quick Start (Local Development)

### Prerequisites
- Python 3.12+ (tested on Python 3.14.3)
- Node.js 20+ (tested on Node.js 24.18.0)
- Optional: [Ollama](https://ollama.com/) running locally for LLM-assisted description/vision parsing (falls back cleanly to deterministic heuristics when offline).

### 1. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8020
```
- Swagger API Docs: `http://127.0.0.1:8020/docs`

### 2. Frontend Setup
```powershell
cd frontend
npm install
# Point frontend/.env.local to your backend port if not using 8000:
# NEXT_PUBLIC_API_URL=http://127.0.0.1:8020/api/v1
npm run dev -- -p 3001
```
- Web Workspace: `http://127.0.0.1:3001`

### 3. Docker Compose (PostgreSQL + pgvector + Redis)
```powershell
docker compose up --build
```

---

## Repository Structure

```
persona-ui/
├── backend/
│   ├── alembic/                 # Alembic database migrations
│   ├── app/
│   │   ├── api/v1/              # Auth, Profiles, Preferences, References, Projects, Designs, Components, Integrations, System
│   │   ├── core/                # Config, DB, JWT/APIKey scopes, HybridRateLimiter (Redis/memory), SSRF guard, Storage, AI provider
│   │   ├── engines/             # 12 intelligence engines (incl. decision_engine, preference_learning, quality_engine, starter_catalog)
│   │   ├── models/              # Normalized SQLAlchemy 2.0 models
│   │   └── schemas/             # Pydantic v2 schemas
│   └── tests/                   # End-to-end API, vertical slice, isolation, rate-limit & scope tests
├── frontend/                    # Next.js 15 + React 19 + TypeScript + Tailwind CSS v4
├── cli/                         # Developer CLI (`persona-ui`)
├── mcp/                         # Stdio MCP server (`persona-ui-mcp`, 13 tools)
├── extension/                   # Chrome MV3 screenshot capture extension
├── docs/
│   ├── audits/                  # P0 reverse-engineering audit & implementation roadmap
│   └── images/                  # Live application screenshots
└── docker-compose.yml           # PostgreSQL (pgvector) + Redis + Backend + Frontend
```

---

## Running Automated Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Frontend type-check & production build:
```powershell
cd frontend
npx tsc --noEmit
npm run build
```

---

## Security & Privacy
- **Tenant Isolation & Scoped API Keys**: All profiles, references, projects, and evaluations are scoped to `user_id`, with `read`/`write` scope enforcement on `X-API-Key` requests.
- **SSRF Protection**: Public URL ingestion, external stylesheet fetching, and Playwright browser audits validate URLs and abort private/loopback/link-local/metadata network routes.
- **Consent Controls**: Implicit behavioral learning can be toggled in user settings (`PATCH /api/v1/auth/settings`).

---

## Known Limitations & Roadmap
- **Vector Embeddings & Background Workers**: `pgvector` and `Redis` are configured in `docker-compose.yml` (with Redis-backed rate limiting supported via `REDIS_URL`), while local dev defaults to SQLite and hybrid TF-IDF/trigram semantic search.
- **Additional Framework Adapters**: React, Next.js, CSS variables, and Tailwind configs are generated; Vue and Svelte output minimal starter templates.
- **Figma Sync & Visual Diffing**: Figma API sync and automated before/after screenshot pixel diffing are on the roadmap.
