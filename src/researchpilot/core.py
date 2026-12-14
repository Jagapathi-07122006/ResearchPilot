"""Deterministic research planning and traceable evidence organization."""
from __future__ import annotations
import re
from typing import Any

WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'-]*")
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "how", "in", "into", "is", "it", "of", "on", "or", "that", "the",
    "this", "to", "was", "were", "what", "when", "where", "which", "why", "with"
}

def tokens(text: str) -> set[str]:
    return {word.lower() for word in WORD_RE.findall(text) if word.lower() not in STOPWORDS}

def validate_input(payload: Any) -> dict:
    errors = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["input must be an object"]}
    question = payload.get("question")
    if not isinstance(question, str) or not question.strip():
        errors.append("question must be a non-empty string")
    sources = payload.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty list")
        sources = sources if isinstance(sources, list) else []
    seen = set()
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"source {index} must be an object")
            continue
        for field in ("source_id", "title", "text"):
            if not isinstance(source.get(field), str) or not source[field].strip():
                errors.append(f"source {index} requires non-empty string field '{field}'")
        source_id = source.get("source_id")
        if isinstance(source_id, str) and source_id:
            if source_id in seen:
                errors.append(f"duplicate source_id '{source_id}'")
            seen.add(source_id)
        if "year" in source and not isinstance(source["year"], (int, str)):
            errors.append(f"source {index} year must be an integer or string")
        if "tags" in source and not (
            isinstance(source["tags"], list) and all(isinstance(tag, str) for tag in source["tags"])
        ):
            errors.append(f"source {index} tags must be a list of strings")
    return {"valid": not errors, "errors": errors}

def generate_subquestions(question: str) -> list[str]:
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be a non-empty string")
    clean = question.strip().rstrip("?.! ")
    return [
        f"What key concepts and terms define: {clean}?",
        f"What methods, approaches, or evidence are described for: {clean}?",
        f"What findings, limitations, and open questions are reported about: {clean}?"
    ]

def extract_candidate_evidence(sources: list[dict], question: str, min_overlap: int = 1) -> list[dict]:
    if not isinstance(min_overlap, int) or min_overlap < 1:
        raise ValueError("min_overlap must be a positive integer")
    query_terms = tokens(question)
    if not query_terms:
        raise ValueError("question must contain searchable terms")
    results = []
    for source in sources:
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", source["text"].strip()):
            sentence = sentence.strip()
            if not sentence:
                continue
            matched = sorted(tokens(sentence) & query_terms)
            if len(matched) >= min_overlap:
                item = {
                    "source_id": source["source_id"],
                    "source_title": source["title"],
                    "candidate_text": sentence,
                    "matched_terms": matched,
                    "status": "candidate"
                }
                if "year" in source:
                    item["year"] = source["year"]
                results.append(item)
    return results

def build_research_plan(payload: dict, min_overlap: int = 1) -> dict:
    validation = validate_input(payload)
    if not validation["valid"]:
        raise ValueError("; ".join(validation["errors"]))
    question = payload["question"].strip()
    sources = payload["sources"]
    subquestions = generate_subquestions(question)
    evidence = extract_candidate_evidence(sources, question, min_overlap)
    evidence_ids = {item["source_id"] for item in evidence}
    source_ids = sorted(source["source_id"] for source in sources)
    return {
        "research_question": question,
        "subquestions": [
            {
                "id": f"SQ-{index:02d}",
                "question": subquestion,
                "candidate_evidence_count": sum(
                    1 for item in evidence
                    if tokens(subquestion) & set(item["matched_terms"])
                )
            }
            for index, subquestion in enumerate(subquestions, start=1)
        ],
        "source_summary": {
            "source_count": len(sources),
            "sources_with_candidate_evidence": len(evidence_ids),
            "sources_without_candidate_evidence": sorted(set(source_ids) - evidence_ids)
        },
        "candidate_evidence": evidence,
        "review_note": "These are lexical candidates from user-provided notes, not verified findings."
    }
