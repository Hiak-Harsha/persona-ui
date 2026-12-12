from pathlib import Path
from fastapi import APIRouter, Depends, Request

from app.core.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/integrations", tags=["integrations"])

SKILL_TEMPLATE = """---
name: persona-ui
description: >-
  MUST be activated whenever the user asks to design, build, style, or modify any UI, frontend, web app, dashboard, portfolio, or component. Connects to the user's PERSONA UI intelligence engine via MCP to retrieve their personal design preferences, ask which design profile/reference to apply for the project, and enforce their Personal Design Contract instead of generic AI styling.
---

# PERSONA UI — Agent Design Intelligence Workflow

Whenever you are asked to build, design, or style a user interface (React, Next.js, HTML/CSS, Tailwind, dashboard, portfolio, etc.):

## 1. Retrieve the User's Design Identity First
Before writing any UI code, call the `persona-ui` MCP tools:
- `get_my_profile` — fetch the user's global preferences, confidence scores, and learned UX rules.
- `search_references` — fetch the user's liked UI references and extracted Design DNA.

## 2. Ask the User About Project Preferences Before Coding
Do NOT guess or default to generic AI dark-mode/purple-gradient templates.
Briefly present the user's saved preferences/liked references from PERSONA UI and ask:
1. **Project Category**: e.g. `developer_tool`, `ai_research`, `portfolio`, `analytics`, or `saas`.
2. **Design Direction**: Whether to apply one of their saved liked references/profiles or customize theme polarity, density, and navigation for this specific project.

If the project already has a `project_id` in PERSONA UI, call `get_project_contract` and `get_project_tokens` to retrieve the exact Personal Design Contract, CSS variables, and UX rules.
Otherwise, once the user confirms their category and design direction, call `create_project` and `generate_design_contract` (passing any chosen `reference_ids`) to persist the project and retrieve its Personal Design Contract.

## 3. Implement From the Contract, Audit & Record Feedback
- Use the retrieved CSS variables, typography, spacing, border-radius, and UX rules.
- Call `evaluate_design` to verify WCAG contrast and anti-slop cleanliness.
- If the user asks to adjust any visual or UX choice, call `submit_preference_feedback` so PERSONA UI learns for future projects without silently corrupting their global profile.
"""


@router.get("/agent-bundle")
def get_agent_integration_bundle(
    request: Request,
    current_user: User = Depends(get_current_user),
):
    """Return portable MCP configuration and SKILL.md for any user to wire PERSONA UI into their coding agent CLI."""
    base_url = str(request.base_url).rstrip("/")
    repo_root = str(Path(__file__).resolve().parents[4])
    return {
        "user_id": current_user.id,
        "api_url": base_url,
        "mcp_server_entry": {
            "persona-ui": {
                "command": "python",
                "args": [f"{repo_root}/mcp/server.py"],
                "env": {
                    "PERSONA_UI_API_URL": base_url,
                    "PERSONA_UI_API_KEY": "<YOUR_PUI_API_KEY>",
                },
            }
        },
        "cli_setup_command": (
            f"python cli/persona_ui_cli.py --api-url {base_url} --api-key <YOUR_PUI_API_KEY> setup-agent"
        ),
        "skill_markdown": SKILL_TEMPLATE,
    }
