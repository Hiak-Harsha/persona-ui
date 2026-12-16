"""PERSONA UI Developer CLI.

Usage:
  python persona_ui_cli.py --api-url http://127.0.0.1:8001 --api-key pui_xxx profile
  python persona_ui_cli.py --api-url http://127.0.0.1:8001 --api-key pui_xxx export-profile --out my.persona.json
  python persona_ui_cli.py --api-url http://127.0.0.1:8001 --api-key pui_xxx import-profile my.persona.json
  python persona_ui_cli.py --api-url http://127.0.0.1:8001 --api-key pui_xxx audit http://localhost:3000
  python persona_ui_cli.py --api-url http://127.0.0.1:8001 --api-key pui_xxx setup-agent --target all
"""
import argparse
import json
import os
import sys
from pathlib import Path
import httpx


def _headers(api_key: str | None, token: str | None) -> dict[str, str]:
    if api_key:
        return {"X-API-Key": api_key}
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


def _write_mcp_entry(cfg_path: Path, entry: dict) -> None:
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {"mcpServers": {}}
    cfg.setdefault("mcpServers", {})["persona-ui"] = entry
    cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(prog="persona-ui", description="PERSONA UI Developer CLI")
    parser.add_argument(
        "--api-url",
        default=os.environ.get("PERSONA_UI_API_URL", "http://127.0.0.1:8000"),
        help="Base API URL (or set PERSONA_UI_API_URL)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("PERSONA_UI_API_KEY"),
        help="PERSONA UI API key pui_... (or set PERSONA_UI_API_KEY)",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("PERSONA_UI_TOKEN"),
        help="JWT Bearer token (or set PERSONA_UI_TOKEN)",
    )

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("profile", help="Fetch default personal design profile and preferences")
    sub.add_parser("projects", help="List registered projects")

    p_dirs = sub.add_parser("directions", help="Generate 3 ranked design directions for a project")
    p_dirs.add_argument("project_id")
    p_dirs.add_argument("--framework", default="nextjs")

    p_exp = sub.add_parser("export-profile", help="Export default profile as portable .persona.json")
    p_exp.add_argument("--out", default="persona.json", help="Output .persona.json file path")

    p_imp = sub.add_parser("import-profile", help="Import a .persona.json profile")
    p_imp.add_argument("file", help="Path to .persona.json file")

    p_contract = sub.add_parser("contract", help="Fetch project Personal Design Contract")
    p_contract.add_argument("project_id")

    p_tokens = sub.add_parser("tokens", help="Fetch project design tokens and CSS variables")
    p_tokens.add_argument("project_id")
    p_tokens.add_argument("--out", default=None, help="Write CSS variables to file")

    p_eval = sub.add_parser("evaluate", help="Evaluate project design contract")
    p_eval.add_argument("project_id")

    p_audit = sub.add_parser("audit", help="Audit a live URL (including localhost) for WCAG landmarks and AI-slop")
    p_audit.add_argument("url")
    p_audit.add_argument("--use-browser", action="store_true", help="Use headless Playwright browser inspection on backend")

    p_check = sub.add_parser("check", help="CI/CD guardrail: audit URL and fail (exit 1) if score < --min-score")
    p_check.add_argument("url")
    p_check.add_argument("--min-score", type=float, default=80.0)
    p_check.add_argument("--use-browser", action="store_true", help="Use headless Playwright browser inspection on backend")

    p_setup = sub.add_parser("setup-agent", help="Install PERSONA UI MCP server and skill for AI coding agents")
    p_setup.add_argument(
        "--target",
        choices=["antigravity", "claude", "cursor", "all"],
        default="antigravity",
        help="Target agent client (default: antigravity)",
    )
    p_setup.add_argument(
        "--config-dir",
        default=str(Path.home() / ".gemini" / "config"),
        help="Antigravity config directory (default: ~/.gemini/config)",
    )

    args = parser.parse_args()
    headers = _headers(args.api_key, args.token)
    base = args.api_url.rstrip("/")

    if args.command == "setup-agent":
        if not args.api_key:
            print("Error: --api-key is required for setup-agent.", file=sys.stderr)
            return 1
        repo_root = Path(__file__).resolve().parents[1]
        mcp_script = str(repo_root / "mcp" / "server.py")
        entry = {
            "command": sys.executable,
            "args": [mcp_script],
            "env": {"PERSONA_UI_API_URL": base, "PERSONA_UI_API_KEY": args.api_key},
        }

        if args.target in ("antigravity", "all"):
            config_dir = Path(args.config_dir)
            _write_mcp_entry(config_dir / "mcp_config.json", entry)
            skill_dir = config_dir / "skills" / "persona-ui"
            skill_dir.mkdir(parents=True, exist_ok=True)
            with httpx.Client(timeout=15.0) as client:
                bundle = client.get(f"{base}/api/v1/integrations/agent-bundle", headers=headers)
                bundle.raise_for_status()
                skill_md = bundle.json()["skill_markdown"]
            (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
            print(f"[Antigravity] Installed MCP -> {config_dir / 'mcp_config.json'}")
            print(f"[Antigravity] Installed Skill -> {skill_dir / 'SKILL.md'}")

        if args.target in ("claude", "all"):
            claude_cfg = Path.cwd() / ".mcp.json"
            _write_mcp_entry(claude_cfg, entry)
            print(f"[Claude Code] Installed MCP -> {claude_cfg}")

        if args.target in ("cursor", "all"):
            cursor_cfg = Path.cwd() / ".cursor" / "mcp.json"
            _write_mcp_entry(cursor_cfg, entry)
            print(f"[Cursor] Installed MCP -> {cursor_cfg}")

        return 0

    with httpx.Client(timeout=15.0) as client:
        if args.command == "profile":
            prof = client.get(f"{base}/api/v1/profiles/me", headers=headers)
            prof.raise_for_status()
            prefs = client.get(f"{base}/api/v1/profiles/me/preferences", headers=headers)
            prefs.raise_for_status()
            print(json.dumps({"profile": prof.json(), "preferences": prefs.json()}, indent=2))
        elif args.command == "export-profile":
            prof = client.get(f"{base}/api/v1/profiles/me", headers=headers)
            prof.raise_for_status()
            exp = client.get(f"{base}/api/v1/profiles/{prof.json()['id']}/export", headers=headers)
            exp.raise_for_status()
            Path(args.out).write_text(json.dumps(exp.json(), indent=2), encoding="utf-8")
            print(f"Exported profile to {args.out}")
        elif args.command == "import-profile":
            payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
            res = client.post(f"{base}/api/v1/profiles/import", headers=headers, json=payload)
            res.raise_for_status()
            print(json.dumps(res.json(), indent=2))
        elif args.command == "contract":
            res = client.get(f"{base}/api/v1/projects/{args.project_id}/design", headers=headers)
            res.raise_for_status()
            print(json.dumps(res.json(), indent=2))
        elif args.command == "tokens":
            res = client.get(f"{base}/api/v1/projects/{args.project_id}/tokens", headers=headers)
            res.raise_for_status()
            data = res.json()
            if args.out:
                Path(args.out).write_text(data["css_variables"], encoding="utf-8")
                print(f"Wrote CSS variables to {args.out}")
            else:
                print(json.dumps(data, indent=2))
        elif args.command == "evaluate":
            res = client.post(
                f"{base}/api/v1/designs/evaluate",
                headers=headers,
                json={"project_id": args.project_id},
            )
            res.raise_for_status()
            print(json.dumps(res.json(), indent=2))
        elif args.command == "projects":
            res = client.get(f"{base}/api/v1/projects", headers=headers)
            res.raise_for_status()
            print(json.dumps(res.json(), indent=2))
        elif args.command == "directions":
            res = client.post(
                f"{base}/api/v1/designs/directions",
                headers=headers,
                json={"project_id": args.project_id, "framework": args.framework},
            )
            res.raise_for_status()
            print(json.dumps(res.json(), indent=2))
        elif args.command in ("audit", "check"):
            html_snapshot = ""
            if not getattr(args, "use_browser", False):
                page_resp = client.get(args.url, follow_redirects=True)
                page_resp.raise_for_status()
                html_snapshot = page_resp.text
            res = client.post(
                f"{base}/api/v1/designs/audit-url",
                headers=headers,
                json={"url": args.url, "html_snapshot": html_snapshot, "use_browser": bool(getattr(args, "use_browser", False))},
            )
            res.raise_for_status()
            data = res.json()
            print(json.dumps(data, indent=2))
            if args.command == "check" and data.get("overall_score", 0.0) < args.min_score:
                print(f"CI CHECK FAILED: score {data.get('overall_score')} < {args.min_score}", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except httpx.HTTPStatusError as exc:
        print(f"HTTP {exc.response.status_code}: {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except httpx.RequestError as exc:
        print(f"Request error: {exc}", file=sys.stderr)
        sys.exit(1)
