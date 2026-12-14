import pytest
from researchpilot.core import validate_input, generate_subquestions, extract_candidate_evidence, build_research_plan

DATA = {
    "question": "How does edge computing affect IoT latency?",
    "sources": [
        {"source_id": "S1", "title": "Edge notes", "text": "Edge computing can reduce IoT latency. Local processing changes response time.", "year": 2025},
        {"source_id": "S2", "title": "Security notes", "text": "Security governance requires careful access control."}
    ]
}

def test_valid_input():
    assert validate_input(DATA)["valid"]

def test_duplicate_source_ids_rejected():
    bad = {"question": "Research topic", "sources": DATA["sources"] + [dict(DATA["sources"][0])]}
    assert not validate_input(bad)["valid"]

def test_subquestions_are_deterministic():
    assert generate_subquestions("A topic?") == generate_subquestions("A topic?")

def test_candidate_evidence_keeps_source_id():
    items = extract_candidate_evidence(DATA["sources"], DATA["question"])
    assert items
    assert all(item["source_id"] == "S1" for item in items)

def test_plan_reports_unmatched_sources():
    plan = build_research_plan(DATA)
    assert plan["source_summary"]["sources_without_candidate_evidence"] == ["S2"]
    assert len(plan["subquestions"]) == 3

def test_empty_question_rejected():
    with pytest.raises(ValueError):
        generate_subquestions(" ")
