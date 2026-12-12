"""Example external project integration consuming a PERSONA UI Personal Design Contract.

Run after starting the backend and creating a project + API key:
  python examples/consume_contract.py --api-key pui_... --project-id <id>
"""
import argparse
from pathlib import Path
import httpx


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-url", default="http://127.0.0.1:8000")
    parser.add_argument("--api-key", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--out-dir", default="./generated_design")
    args = parser.parse_args()

    headers = {"X-API-Key": args.api_key}
    base = args.api_url.rstrip("/")

    with httpx.Client(timeout=15.0) as client:
        contract = client.get(f"{base}/api/v1/projects/{args.project_id}/design", headers=headers).json()
        tokens = client.get(f"{base}/api/v1/projects/{args.project_id}/tokens", headers=headers).json()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "tokens.css").write_text(tokens["css_variables"], encoding="utf-8")
    (out / "tailwind.config.mjs").write_text(tokens["tailwind_config"], encoding="utf-8")
    print(f"Exported contract for project '{contract['contract']['project']['name']}' to {out.resolve()}")


if __name__ == "__main__":
    main()
