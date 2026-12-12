"""PERSONA UI Developer CLI.

Usage:
  python persona_ui_cli.py --api-url http://127.0.0.1:8000 --api-key pui_xxx profile
  python persona_ui_cli.py --api-url http://127.0.0.1:8000 --api-key pui_xxx contract <project_id>
  python persona_ui_cli.py --api-url http://127.0.0.1:8000 --api-key pui_xxx tokens <project_id> --out tokens.css
"""
import argparse
import json
import sys
from pathlib import Path
import httpx


def _headers(api_key: str | None, token: str | None) -> dict[str, str]:
    if api_key:
        return {"X-API-Key": api_key}
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


def main() -> int:
    parser = argparse.ArgumentParser(prog="persona-ui", description="PERSONA UI Developer CLI")
    parser.add_argument("--api-url", default="http://127.0.0.1:8000", help="Base API URL")
    parser.add_argument("--api-key", default=None, help="PERSONA UI API key (pui_...)")
    parser.add_argument("--token", default=None, help="JWT Bearer token")

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("profile", help="Fetch default personal design profile and preferences")

    p_contract = sub.add_parser("contract", help="Fetch project Personal Design Contract")
    p_contract.add_argument("project_id")

    p_tokens = sub.add_parser("tokens", help="Fetch project design tokens and CSS variables")
    p_tokens.add_argument("project_id")
    p_tokens.add_argument("--out", default=None, help="Write CSS variables to file")

    p_eval = sub.add_parser("evaluate", help="Evaluate project design contract")
    p_eval.add_argument("project_id")

    p_setup = sub.add_parser("setup-agent", help="Install PERSONA UI MCP server and global skill for AI coding agents")
    p_setup.add_argument(
        "--config-dir",
        default=str(Path.home() / ".gemini" / "config"),
        help="Target agent config directory (default: ~/.gemini/config)",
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
        config_dir = Path(args.config_dir)
        config_dir.mkdir(parents=True, exist_ok=True)

        mcp_cfg_path = config_dir / "mcp_config.json"
        cfg = json.loads(mcp_cfg_path.read_text(encoding="utf-8")) if mcp_cfg_path.exists() else {"mcpServers": {}}
        cfg.setdefault("mcpServers", {})["persona-ui"] = {
            "command": sys.executable,
            "args": [mcp_script],
            "env": {"PERSONA_UI_API_URL": base, "PERSONA_UI_API_KEY": args.api_key},
        }
        mcp_cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

        skill_dir = config_dir / "skills" / "persona-ui"
        skill_dir.mkdir(parents=True, exist_ok=True)
        with httpx.Client(timeout=15.0) as client:
            bundle = client.get(f"{base}/api/v1/integrations/agent-bundle", headers=headers)
            bundle.raise_for_status()
            skill_md = bundle.json()["skill_markdown"]
        (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
        print(f"Installed persona-ui MCP server -> {mcp_cfg_path}")
        print(f"Installed persona-ui agent skill -> {skill_dir / 'SKILL.md'}")
        return 0

    with httpx.Client(timeout=15.0) as client:
        if args.command == "profile":
            prof = client.get(f"{base}/api/v1/profiles/me", headers=headers)
            prof.raise_for_status()
            prefs = client.get(f"{base}/api/v1/profiles/me/preferences", headers=headers)
            prefs.raise_for_status()
            print(json.dumps({"profile": prof.json(), "preferences": prefs.json()}, indent=2))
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
