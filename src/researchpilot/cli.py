"""Command-line interface for ResearchPilot."""
import json
import sys
from pathlib import Path
from .core import build_research_plan

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m researchpilot.cli <input.json>", file=sys.stderr)
        return 2
    try:
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        result = build_research_plan(payload, payload.get("min_overlap", 1))
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
