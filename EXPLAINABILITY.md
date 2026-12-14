# Explainability

## Decision and reasoning
ResearchPilot uses a fixed, inspectable pipeline. It validates the research question and source records, creates candidate subquestions, extracts candidate sentences from supplied notes using lexical overlap, and assembles a research plan. The decomposition and extraction are heuristic and deterministic; they are not semantic reasoning or literature review by an expert.

## Inputs and data sources
The input is a JSON object containing a non-empty `question` and a `sources` array. Each source has a unique `source_id`, a `title`, and `text`. Optional `year` and `tags` fields are retained as supplied. The prototype uses no external datasets, browsing, network calls, or model APIs.

## Implementation
- `src/researchpilot/core.py` implements input validation, tokenization, subquestion generation, candidate evidence extraction, and report assembly.
- `src/researchpilot/cli.py` loads a JSON file and prints the resulting report as JSON.
- `tools/*.yaml` describe the validation, planning, and evidence-mapping capabilities.
- `tests/test_core.py` checks validation, deterministic planning, source traceability, and evidence-gap reporting.

## Limits and known issues
Subquestions are generated with simple templates and may be incomplete or awkward for specialized topics. Keyword overlap can miss paraphrases and select sentences that share words without sharing meaning. The system does not search databases, verify DOIs, evaluate study quality, establish causality, or confirm claims. Users must inspect original sources and review all candidate evidence.
