"""PERSONA UI Model Context Protocol (MCP) Server (stdio JSON-RPC 2.0).

Allows external AI coding agents to retrieve personal design profiles,
create projects, generate Personal Design Contracts, retrieve tokens,
search references, evaluate designs, and submit preference feedback.

Environment variables:
  PERSONA_UI_API_URL  (default: http://127.0.0.1:8000)
  PERSONA_UI_API_KEY  (required: pui_...)
"""
import json
import os
import sys
from urllib.parse import quote
import httpx

API_URL = os.environ.get("PERSONA_UI_API_URL", "http://127.0.0.1:8000").rstrip("/")
API_KEY = os.environ.get("PERSONA_UI_API_KEY", "")
API_TOKEN = os.environ.get("PERSONA_UI_TOKEN", "")

TOOLS = [
    {
        "name": "get_my_profile",
        "description": "Retrieve the user's global personal design profile and learned preferences.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "list_projects",
        "description": "List all software projects registered in PERSONA UI for the current user.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_references",
        "description": "Search the user's analyzed UI reference library and Design DNA using semantic ranking and filters.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "category": {"type": "string"},
                "collection": {"type": "string"},
                "semantic": {"type": "boolean"},
            },
        },
    },
    {
        "name": "ingest_reference_url",
        "description": "Safely inspect a public website URL and extract its Design DNA into the reference library.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "source_url": {"type": "string"},
                "category": {"type": "string"},
                "notes": {"type": "string"},
            },
            "required": ["title", "source_url"],
        },
    },
    {
        "name": "create_project",
        "description": "Register a new software project in PERSONA UI and generate its context-aware design brief.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "category": {
                    "type": "string",
                    "description": "developer_tool | ai_research | portfolio | analytics | saas | productivity | ecommerce | marketing | mobile",
                },
                "description": {"type": "string"},
                "tech_stack": {"type": "string"},
                "data_density_requirement": {"type": "string"},
            },
            "required": ["name", "category"],
        },
    },
    {
        "name": "generate_design_directions",
        "description": "Generate 3 distinct, ranked design directions with multi-objective scores, trade-offs, conflicts, and concrete recommendations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "framework": {"type": "string", "description": "nextjs | react | html"},
                "reference_ids": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["project_id"],
        },
    },
    {
        "name": "generate_design_contract",
        "description": "Generate a Personal Design Contract, CSS variables, Tailwind config, and UX rules for a project.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "framework": {"type": "string", "description": "nextjs | react | html"},
                "reference_ids": {"type": "array", "items": {"type": "string"}},
                "selected_candidate_id": {"type": "string"},
            },
            "required": ["project_id"],
        },
    },
    {
        "name": "remix_design",
        "description": "Combine properties from multiple reference Design DNAs and detect cross-reference conflicts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "reference_ids": {"type": "array", "items": {"type": "string"}},
                "property_map": {"type": "object"},
                "instruction": {"type": "string"},
            },
            "required": ["reference_ids"],
        },
    },
    {
        "name": "get_project_contract",
        "description": "Retrieve the latest Personal Design Contract and UX specification for an existing project.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "get_project_tokens",
        "description": "Retrieve design tokens, CSS variables, and Tailwind config for a project.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "evaluate_design",
        "description": "Run WCAG contrast and anti-slop quality evaluation on a project's design contract.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "audit_url",
        "description": "Audit a rendered HTML snapshot or public URL for WCAG landmarks, contrast, overflow, and AI-slop.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "url": {"type": "string"},
                "html_snapshot": {"type": "string"},
                "use_browser": {"type": "boolean"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "recommend_palettes",
        "description": "Recommend Color Hunt-inspired palettes remixed and verified for WCAG AA/AAA contrast for a project category.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_category": {"type": "string"},
                "description": {"type": "string"},
                "preferred_polarity": {"type": "string", "description": "auto | light | dark"},
            },
        },
    },
    {
        "name": "remix_palette",
        "description": "Rethink and reformat any 4-hex Color Hunt palette into an accessible, hierarchy-aware UI token system.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "raw_colors": {"type": "array", "items": {"type": "string"}},
                "target_polarity": {"type": "string", "description": "auto | light | dark"},
                "project_category": {"type": "string"},
            },
            "required": ["raw_colors"],
        },
    },
    {
        "name": "submit_preference_feedback",
        "description": "Submit design correction feedback for a project without mutating global preferences unless requested.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "preference_key": {"type": "string"},
                "new_value": {"type": "string"},
                "reason": {"type": "string"},
            },
            "required": ["preference_key", "new_value"],
        },
    },
]


def _call_api(method: str, path: str, json_body: dict | None = None) -> dict:
    headers: dict[str, str] = {}
    if API_KEY:
        headers["X-API-Key"] = API_KEY
    elif API_TOKEN:
        headers["Authorization"] = f"Bearer {API_TOKEN}"
    else:
        raise RuntimeError("PERSONA_UI_API_KEY or PERSONA_UI_TOKEN must be set.")
    with httpx.Client(timeout=20.0) as client:
        resp = client.request(method, f"{API_URL}{path}", headers=headers, json=json_body)
        resp.raise_for_status()
        return resp.json()


def handle_tool_call(name: str, args: dict) -> dict:
    if name == "get_my_profile":
        profile = _call_api("GET", "/api/v1/profiles/me")
        prefs = _call_api("GET", "/api/v1/profiles/me/preferences")
        return {"profile": profile, "preferences": prefs}
    if name == "list_projects":
        return {"projects": _call_api("GET", "/api/v1/projects")}
    if name == "search_references":
        q = quote(args.get("query", ""))
        semantic = "true" if args.get("semantic", True) else "false"
        params = [f"q={q}", f"semantic={semantic}"]
        if args.get("category"):
            params.append(f"category={quote(args['category'])}")
        if args.get("collection"):
            params.append(f"collection={quote(args['collection'])}")
        return {"references": _call_api("GET", f"/api/v1/references?{'&'.join(params)}")}
    if name == "ingest_reference_url":
        payload = {
            "title": args["title"],
            "source_url": args["source_url"],
            "category": args.get("category", "web_app"),
            "notes": args.get("notes", ""),
        }
        return _call_api("POST", "/api/v1/references/url", payload)
    if name == "create_project":
        payload = {
            "name": args["name"],
            "category": args.get("category", "saas"),
            "description": args.get("description", ""),
            "tech_stack": args.get("tech_stack", "nextjs"),
            "data_density_requirement": args.get("data_density_requirement", "balanced"),
        }
        return _call_api("POST", "/api/v1/projects", payload)
    if name == "generate_design_directions":
        payload = {
            "project_id": args["project_id"],
            "framework": args.get("framework", "nextjs"),
            "reference_ids": args.get("reference_ids", []),
        }
        return _call_api("POST", "/api/v1/designs/directions", payload)
    if name == "generate_design_contract":
        payload = {
            "project_id": args["project_id"],
            "framework": args.get("framework", "nextjs"),
            "reference_ids": args.get("reference_ids", []),
            "selected_candidate_id": args.get("selected_candidate_id"),
        }
        return _call_api("POST", "/api/v1/designs/generate", payload)
    if name == "remix_design":
        payload = {
            "project_id": args.get("project_id"),
            "reference_ids": args["reference_ids"],
            "property_map": args.get("property_map", {}),
            "instruction": args.get("instruction", ""),
        }
        return _call_api("POST", "/api/v1/designs/remix", payload)
    if name == "get_project_contract":
        return _call_api("GET", f"/api/v1/projects/{args['project_id']}/design")
    if name == "get_project_tokens":
        return _call_api("GET", f"/api/v1/projects/{args['project_id']}/tokens")
    if name == "evaluate_design":
        return _call_api("POST", "/api/v1/designs/evaluate", {"project_id": args["project_id"]})
    if name == "audit_url":
        payload = {
            "project_id": args.get("project_id"),
            "url": args["url"],
            "html_snapshot": args.get("html_snapshot", ""),
            "use_browser": bool(args.get("use_browser", False)),
        }
        return _call_api("POST", "/api/v1/designs/audit-url", payload)
    if name == "recommend_palettes":
        return _call_api(
            "POST",
            "/api/v1/palettes/recommend",
            {
                "project_category": args.get("project_category", "saas"),
                "description": args.get("description", ""),
                "preferred_polarity": args.get("preferred_polarity", "auto"),
            },
        )
    if name == "remix_palette":
        return _call_api(
            "POST",
            "/api/v1/palettes/remix",
            {
                "raw_colors": args["raw_colors"],
                "target_polarity": args.get("target_polarity", "auto"),
                "project_category": args.get("project_category", "saas"),
            },
        )
    if name == "submit_preference_feedback":
        return _call_api("POST", "/api/v1/preferences/feedback", args)
    raise ValueError(f"Unknown tool: {name}")


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "persona-ui-mcp", "version": "1.1.0"},
                    "capabilities": {"tools": {}},
                }
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                tool_name = params.get("name", "")
                tool_args = params.get("arguments", {})
                data = handle_tool_call(tool_name, tool_args)
                result = {"content": [{"type": "text", "text": json.dumps(data, indent=2)}]}
            else:
                result = {}

            if req_id is not None:
                sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result}) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            if req_id is not None:
                sys.stdout.write(
                    json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}) + "\n"
                )
                sys.stdout.flush()


if __name__ == "__main__":
    main()
