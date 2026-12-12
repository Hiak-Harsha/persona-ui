# PERSONA UI — System Architecture

## 1. Core Principle
Separate **Preference Learning** (what the user likes/dislikes across contexts) from **Project Context Intelligence** (what the software needs) and **UI/UX Generation** (how to synthesize both into implementation-ready contracts and artifacts).

## 2. Modular Monolith Structure

```
persona-ui/
├── backend/
│   ├── app/
│   │   ├── core/           # Config, DB, Auth/JWT/APIKey, Storage, SSRF, AI Provider
│   │   ├── models/         # Normalized SQLAlchemy 2.0 relational models
│   │   ├── schemas/        # Pydantic v2 contracts
│   │   ├── engines/        # 10+ independent domain engines
│   │   └── api/v1/         # Versioned REST endpoints
│   ├── alembic/            # Database migrations
│   └── tests/              # Unit, integration, API, E2E scenario tests
├── frontend/               # Next.js (App Router) + TypeScript + Tailwind
├── cli/                    # Developer CLI (`persona-ui`)
├── mcp/                    # Model Context Protocol (MCP) server for AI coding agents
├── examples/               # Example external project consuming a Personal Design Contract
└── docs/                   # Architecture, API, Deployment, Research, Progress Log
```

## 3. Profile Inheritance Hierarchy
```
USER GLOBAL PROFILE
  └── PROJECT CATEGORY PROFILE (e.g., developer_tool, ai_research, portfolio)
        └── PROJECT-SPECIFIC PROFILE
              └── COMPONENT OVERRIDES
```
Project-specific overrides **never** mutate the Global Profile automatically. Repeated cross-project patterns generate an explicit **Promotion Suggestion** requiring user approval.

## 4. Personal Design Contract
The canonical output of PERSONA UI is a versioned JSON/YAML **Personal Design Contract** containing:
- Resolved preferences (with provenance & confidence)
- Project context & design brief
- Design tokens (color, typography, spacing, radius, elevation, motion)
- Layout & UX interaction rules (navigation, inline vs modal, keyboard-first, empty/loading/error states)
- Component contracts & framework artifacts (CSS variables, Tailwind config, React/Next.js/HTML)
- Quality & anti-slop evaluation report
