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

TOOLS = [
    {
        "name": "get_my_profile",
        "description": "Retrieve the user's global personal design profile and learned preferences.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_references",
        "description": "Search the user's analyzed UI reference library and Design DNA.",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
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
                    "description": "developer_tool | ai_research | portfolio | analytics | saas",
                },
                "description": {"type": "string"},
                "tech_stack": {"type": "string"},
                "data_density_requirement": {"type": "string"},
            },
            "required": ["name", "category"],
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
            },
            "required": ["project_id"],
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
    headers = {"X-API-Key": API_KEY} if API_KEY else {}
    with httpx.Client(timeout=15.0) as client:
        resp = client.request(method, f"{API_URL}{path}", headers=headers, json=json_body)
        resp.raise_for_status()
        return resp.json()


def handle_tool_call(name: str, args: dict) -> dict:
    if name == "get_my_profile":
        profile = _call_api("GET", "/api/v1/profiles/me")
        prefs = _call_api("GET", "/api/v1/profiles/me/preferences")
        return {"profile": profile, "preferences": prefs}
    if name == "search_references":
        q = quote(args.get("query", ""))
        return {"references": _call_api("GET", f"/api/v1/references?q={q}")}
    if name == "create_project":
        payload = {
            "name": args["name"],
            "category": args.get("category", "saas"),
            "description": args.get("description", ""),
            "tech_stack": args.get("tech_stack", "nextjs"),
            "data_density_requirement": args.get("data_density_requirement", "balanced"),
        }
        return _call_api("POST", "/api/v1/projects", payload)
    if name == "generate_design_contract":
        payload = {
            "project_id": args["project_id"],
            "framework": args.get("framework", "nextjs"),
            "reference_ids": args.get("reference_ids", []),
        }
        return _call_api("POST", "/api/v1/designs/generate", payload)
    if name == "get_project_contract":
        return _call_api("GET", f"/api/v1/projects/{args['project_id']}/design")
    if name == "get_project_tokens":
        return _call_api("GET", f"/api/v1/projects/{args['project_id']}/tokens")
    if name == "evaluate_design":
        return _call_api("POST", "/api/v1/designs/evaluate", {"project_id": args["project_id"]})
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
