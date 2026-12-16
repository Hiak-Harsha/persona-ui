# PERSONA UI

[![CI](https://github.com/Hiak-Harsha/persona-ui/actions/workflows/ci.yml/badge.svg)](https://github.com/Hiak-Harsha/persona-ui/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](./LICENSE)

**Personal Design Intelligence, Preference Learning & Universal UI/UX Generation Infrastructure.**

PERSONA UI learns how individual developers and designers want software to look, feel, and behave—separating **Personal Design Preferences** from **Project Context Intelligence**—and outputs portable **Personal Design Contracts**, design tokens, CSS variables, Tailwind configurations, and component contracts for applications and AI coding agents.

> **Core Principle:** *You don't want every application to have the same design. You want every application to feel like it was designed by someone who understands its user's design preferences.*

---

## Why PERSONA UI? (Before vs. After)

| Without PERSONA UI (Generic AI Output) | With PERSONA UI (Personal Design Contract) |
|---|---|
| Repeats generic dark-slate/purple-gradient card grids on every prompt | Adapts to project context (`developer_tool` vs. `ai_research` vs. `portfolio`) |
| Ignores your UX habits (inline editing vs. modals, keyboard shortcuts) | Enforces learned UX & accessibility contracts (`⌘K`, `44px` touch targets, WCAG AA/AAA) |
| Requires re-explaining your taste in every new repository | Persistent Bradley-Terry profile + 1-command MCP setup (`setup-agent`) |
| No objective check for contrast or AI design slop | Automated WCAG contrast math + anti-slop audit (`persona-ui audit <url>`) |

---

## Key Capabilities

### 1. Reference Intelligence & Design DNA Extraction
- **Screenshot Analysis**: Extracts dominant color palettes, relative luminance polarity (`dark`/`light`), and density heuristics via Pillow pixel quantization.
- **Public URL Inspection**: SSRF-protected DOM/CSS metadata extraction for permitted public URLs, including CSS custom properties, `theme-color`, and up to 2 external `<link rel="stylesheet">` files.
- **Description Analysis**: Structured extraction using local **Ollama** (`llama3.2:latest`) with a deterministic heuristic fallback.
- **Honest Observability & Provenance**: Explicitly separates `observed_properties`, `inferred_properties`, and `unobservable_properties` (marking static-screenshot motion/keyboard traits `unknown` with `0.0` confidence).
- **Hybrid Semantic Search**: IDF-weighted TF-IDF + character trigram + DesignDNA confidence reranking across your reference library.

### 2. Personal Preference Learning Engine
- **Bradley-Terry Pairwise Ranking**: Probabilistic ranking updates latent preference scores, strength, and confidence from isolated side-by-side comparisons.
- **Adaptive Training Studio**: Prioritizes uncalibrated or low-confidence dimensions instead of overwhelming users with redundant questions.
- **Preference Classification**: Distinguishes `explicit`, `implicit`, `contextual`, `experimental`, and `temporary` preferences, with full evidence & human-readable explanations.

### 3. 4-Level Profile Inheritance & Isolation
```
USER GLOBAL PROFILE
  └── PROJECT CATEGORY PROFILE (developer_tool, ai_research, portfolio, analytics, saas)
        └── PROJECT-SPECIFIC OVERRIDES
              └── COMPONENT OVERRIDES
```
- Project-specific overrides **never** silently mutate your Global Profile.
- Repeated adjustments across multiple projects surface an explicit **Promotion Suggestion** requiring user approval.

### 4. Multidimensional Decision Engine, Remixing & Multi-Viewport Audit
- **3-Direction Decision Engine (`POST /api/v1/designs/directions`)**: Generates 3 distinct, ranked design directions (`Precision Analytical`, `Balanced Studio`, `Editorial Canvas`) with 6-dimension transparent scoring, conflict detection, trade-offs, and evidence-grounded engineering recommendations.
- **Automatic Inspiration Grounding**: Automatically retrieves the top 3 matching UI inspirations from your library for each project when generating directions or contracts.
- **Design Remix Engine**: Combines properties across multiple references (`typography` from A, `layout` from B) with automated conflict detection and provenance tracking.
- **Quality & Multi-Viewport Playwright Audit**: Computes WCAG AA (`4.5:1`) and AAA (`7.0:1`) contrast ratios, validates typography scale & spacing grids, flags AI anti-patterns, and runs SSRF-guarded headless Chromium audits across Desktop (`1280x800`), Tablet (`768x1024`), and Mobile (`375x812`) viewports.

### 5. Developer Ecosystem (REST API, CLI, MCP)
- **Versioned REST API** (`/api/v1`) with JWT + `X-API-Key` authentication and tenant isolation.
- **Developer CLI** (`cli/persona_ui_cli.py`) for fetching profiles, contracts, CSS tokens, and running evaluations.
- **Model Context Protocol (MCP) Server** (`mcp/server.py`) exposing stdio JSON-RPC 2.0 tools for AI coding agents.

---

## Repository Structure

```
persona-ui/
├── backend/
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── api/v1/              # Auth, Profiles, Preferences, References, Projects, Designs, Components
│   │   ├── core/                # Config, DB, JWT/APIKey security, SSRF guard, Storage, AI provider
│   │   ├── engines/             # 10 independent intelligence engines
│   │   ├── models/              # Normalized SQLAlchemy 2.0 models
│   │   └── schemas/             # Pydantic v2 schemas
│   ├── tests/                   # End-to-end API, isolation, learning, and quality tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                    # Next.js 15 + React 19 + TypeScript + Tailwind CSS v4
│   ├── src/app/
│   ├── src/components/
│   ├── src/lib/
│   └── Dockerfile
├── cli/                         # Developer CLI (`persona_ui_cli.py`)
├── mcp/                         # Stdio MCP server (`server.py`)
├── examples/                    # Example external contract consumer (`consume_contract.py`)
├── docs/                        # Architecture & competitive research
└── docker-compose.yml           # PostgreSQL (pgvector) + Redis + Backend + Frontend
```

---

## Quick Start (Local Development)

### Prerequisites
- Python 3.12+ (tested on Python 3.14.3)
- Node.js 20+ (tested on Node.js 24.18.0)
- Optional: [Ollama](https://ollama.com/) running locally for LLM-assisted description parsing (falls back gracefully to deterministic heuristics when offline).

### 1. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
- Swagger API Docs: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
- Web Workspace: `http://localhost:3000`
- If running the backend on a different port (e.g., `8001`), set `NEXT_PUBLIC_API_URL=http://127.0.0.1:8001/api/v1` in `frontend/.env.local`.

### 3. Docker Compose (Production-like Stack)
```powershell
docker compose up --build
```

---

## Developer CLI & MCP Usage

### CLI
```powershell
python cli/persona_ui_cli.py --api-url http://127.0.0.1:8000 --api-key pui_your_key profile
python cli/persona_ui_cli.py --api-url http://127.0.0.1:8000 --api-key pui_your_key tokens <project_id> --out tokens.css
```

### MCP Server (One-Command Setup for Any User)
Generate an API key in **06 · Integrations**, then run:
```powershell
python cli/persona_ui_cli.py --api-url http://127.0.0.1:8000 --api-key pui_your_key setup-agent
```
This automatically installs the `persona-ui` MCP server into `~/.gemini/config/mcp_config.json` and the global `SKILL.md` into `~/.gemini/config/skills/persona-ui/SKILL.md` so your AI coding agent asks about your design preferences before building any UI.

Or configure manually:
- **Command**: `python /path/to/persona-ui/mcp/server.py`
- **Env**: `PERSONA_UI_API_URL=http://127.0.0.1:8000`, `PERSONA_UI_API_KEY=pui_your_key`

Exposed MCP Tools (13):
- `get_my_profile`
- `list_projects`
- `search_references`
- `ingest_reference_url`
- `create_project`
- `generate_design_directions`
- `generate_design_contract`
- `remix_design`
- `get_project_contract`
- `get_project_tokens`
- `evaluate_design`
- `audit_url`
- `submit_preference_feedback`

---

## Running Automated Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Frontend type-check & production build:
```powershell
cd frontend
npm run build
```

---

## Security & Privacy
- **Tenant Isolation**: All profiles, references, projects, and evaluations are strictly scoped to `user_id`.
- **SSRF Protection**: Public URL reference imports block loopback, private, link-local, and cloud metadata IP ranges.
- **Consent Controls**: Implicit behavioral learning can be toggled in user settings (`PATCH /api/v1/auth/settings`).
- **No Unauthorized Scraping**: Respects site boundaries; stores extracted Design DNA and provenance rather than redistributing copyrighted assets.

---

## Known Limitations & Roadmap
- **Vector Embeddings & Background Workers**: `pgvector` and `Redis` are defined in `docker-compose.yml` (with Redis-backed rate limiting supported via `REDIS_URL`), while local dev defaults to SQLite and hybrid TF-IDF/trigram semantic search.
- **Additional Framework Adapters**: React, Next.js, CSS variables, and Tailwind configs are generated; Vue and Svelte output minimal starter templates.
- **Browser Extension & Figma Sync**: Chrome MV3 screenshot-capture extension is available in `extension/`; Figma API sync and before/after screenshot diffing are on the roadmap.
