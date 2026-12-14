# ResearchPilot

ResearchPilot is a deterministic research-planning and evidence-organization prototype for user-provided source notes.

## Capabilities
- Validate a research question and source records.
- Generate candidate subquestions with transparent templates.
- Extract candidate evidence sentences using keyword overlap.
- Preserve source identifiers and report evidence gaps.
- Produce a structured research plan as JSON.

## Quick start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src pytest -q
python -m researchpilot.cli examples/input.json
```

## Input format
```json
{
  "question": "How does edge computing affect IoT latency?",
  "sources": [
    {
      "source_id": "PAPER-001",
      "title": "Example source notes",
      "text": "User-provided notes about edge computing and latency.",
      "year": 2025,
      "tags": ["edge", "iot"]
    }
  ]
}
```

## Scope
This project does not browse the web, verify publication metadata, assess research quality, or establish factual correctness. Candidate evidence requires human review.
