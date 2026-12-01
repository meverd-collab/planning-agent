"""Command-line entry point for the Planning Agent."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .core import build_plan
from .report import render_markdown

def main() -> int:
    parser = argparse.ArgumentParser(description="Build a deterministic planning proposal.")
    parser.add_argument("--input", required=True, help="Path to planning input JSON.")
    parser.add_argument("--output", required=True, help="Path to JSON report.")
    parser.add_argument("--markdown-output", help="Optional Markdown report path.")
    args = parser.parse_args()
    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        report = build_plan(payload)
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.markdown_output:
            md = Path(args.markdown_output)
            md.parent.mkdir(parents=True, exist_ok=True)
            md.write_text(render_markdown(report), encoding="utf-8")
        print(json.dumps({"planning_status": report.get("planning_status", "unknown"),
                          "approval_required": report.get("approval_required", True),
                          "execution_authorized": report.get("safety", {}).get("execution_authorized", False)},
                         ensure_ascii=False))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
