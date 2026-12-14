# ResearchPilot — Implementation Explainability

## 1. Agent Overview

ResearchPilot is a deterministic research-planning and evidence-organization agent. It accepts a research question and a collection of user-provided source records. It validates the input, generates candidate research subquestions, extracts candidate evidence sentences, and produces a structured research plan.

The implementation uses Python standard-library functionality. It does not depend on an LLM, external research API, web search engine, or remote database.

## 2. Repository Architecture

The implementation is organized as follows:

- `agent.yaml`: Declares the OpenGAP specification version, agent name, version, description, tools, and skill.
- `src/researchpilot/__init__.py`: Exposes the main functions from the core module.
- `src/researchpilot/core.py`: Contains validation, tokenization, subquestion generation, evidence extraction, and research-plan construction.
- `src/researchpilot/cli.py`: Provides the command-line interface for JSON input and output.
- `tools/validate-research-input.yaml`: Describes research input validation.
- `tools/decompose-research-question.yaml`: Describes research-question decomposition.
- `tools/map-candidate-evidence.yaml`: Describes candidate evidence mapping.
- `skills/traceable-research-planning/SKILL.md`: Documents the research-planning workflow.
- `tests/test_core.py`: Tests the core functions.
- `examples/input.json`: Provides a sample input.
- `verification/readiness_audit.py`: Checks required repository files.
- `verification/security_audit.py`: Checks selected files for potential credential markers.

## 3. Input Data and Validation

The CLI accepts a JSON object with:

- `question`: A non-empty research question.
- `sources`: A non-empty list of source records.
- `min_overlap`: An optional positive integer controlling the minimum number of shared searchable terms.

Each source record requires:

- `source_id`: A unique source identifier.
- `title`: A non-empty source title.
- `text`: User-provided source notes.

Optional fields include:

- `year`: A supplied integer or string.
- `tags`: A list of strings.

The `validate_input(payload)` function in `core.py` checks the input object, required fields, duplicate source identifiers, and optional field types. It returns a dictionary containing `valid` and `errors`.

Invalid input is rejected by the research-plan builder rather than silently repaired.

## 4. Text Processing and Tokenization

The `tokens(text)` function uses the regular expression `WORD_RE` to identify word-like tokens.

It converts tokens to lowercase and removes terms listed in `STOPWORDS`.

This normalization supports simple lexical comparison. It does not perform stemming, lemmatization, embedding generation, semantic similarity, or natural-language understanding.

## 5. Research Question Decomposition

The `generate_subquestions(question)` function creates three candidate subquestions using fixed templates:

1. Key concepts and terms associated with the research question.
2. Methods, approaches, or evidence associated with the research question.
3. Findings, limitations, and open questions associated with the research question.

The function strips surrounding whitespace and trailing question punctuation before inserting the question into the templates.

The resulting questions are planning prompts. They are not independently researched or generated through a language model.

## 6. Candidate Evidence Extraction

The `extract_candidate_evidence(sources, question, min_overlap)` function performs lexical matching.

Its processing steps are:

1. Tokenize the research question.
2. Process each supplied source record.
3. Split source text into sentences using punctuation and newline boundaries.
4. Tokenize each sentence.
5. Calculate the intersection between sentence tokens and research-question tokens.
6. Retain sentences when the number of shared terms meets `min_overlap`.
7. Attach the source identifier and source title to each retained sentence.

Each candidate evidence item contains:

- `source_id`
- `source_title`
- `candidate_text`
- `matched_terms`
- `status`

The status is set to `candidate`. When supplied, the source year is also retained.

This is keyword-overlap retrieval, not semantic relevance scoring or fact verification.

## 7. Research Plan Construction

The `build_research_plan(payload, min_overlap)` function coordinates the main pipeline.

It:

1. Calls `validate_input()` to validate the payload.
2. Rejects invalid records with a `ValueError`.
3. Generates candidate subquestions.
4. Extracts candidate evidence from the supplied sources.
5. Identifies source IDs that produced candidate evidence.
6. Identifies source IDs without candidate evidence.
7. Builds the final structured result.

The output contains:

- `research_question`
- `subquestions`
- `source_summary`
- `candidate_evidence`
- `review_note`

The candidate evidence counts associated with subquestions are based on lexical overlap between the subquestion tokens and the matched terms of extracted evidence. These counts are heuristic indicators, not measures of research quality.

## 8. Command-Line Interface

The `main()` function in `src/researchpilot/cli.py` provides the execution interface.

It expects one command-line argument: a path to a JSON input file.

The CLI:

1. Checks that an input path was provided.
2. Reads the JSON file using UTF-8 encoding.
3. Passes the payload to `build_research_plan()`.
4. Prints the result as formatted JSON.
5. Returns an error status and JSON error message when file reading, JSON parsing, or validation fails.

Example execution:

`python -m researchpilot.cli examples/input.json`

The CLI does not modify source documents or write research findings back to external systems.

## 9. Tool and Skill Responsibilities

### validate-research-input

Describes the input validation capability. Its corresponding implementation is `validate_input()`.

### decompose-research-question

Describes the deterministic subquestion generation capability. Its corresponding implementation is `generate_subquestions()`.

### map-candidate-evidence

Describes candidate evidence extraction and source traceability. Its corresponding implementation is `extract_candidate_evidence()` and its results are included by `build_research_plan()`.

### traceable-research-planning

Documents the ordered workflow: validate inputs, generate subquestions, extract candidate evidence, preserve source identifiers, and report evidence gaps.

These YAML files describe the capabilities; the Python module contains the executable implementation.

## 10. Testing and Verification

`tests/test_core.py` covers:

- Valid input acceptance.
- Duplicate source ID rejection.
- Deterministic subquestion generation.
- Preservation of source identifiers in candidate evidence.
- Reporting sources without candidate evidence.
- Rejection of empty research questions.

`verification/readiness_audit.py` checks the presence of required documentation, tool manifests, and the skill file.

`verification/security_audit.py` scans selected repository files for specific potential credential markers. It is a limited pattern check, not a complete security assessment.

The actual results must be obtained by running the verification commands. The presence of these test files does not itself establish that the tests have passed.

## 11. Data Flow

The processing sequence is:

User JSON input
→ Input validation
→ Research question decomposition
→ Source text tokenization
→ Sentence-level keyword matching
→ Candidate evidence extraction
→ Source coverage calculation
→ Structured research plan
→ JSON output

All processing is local and uses the supplied input.

## 12. Limitations and Known Issues

- ResearchPilot does not browse the web or academic databases.
- It does not verify DOI values, publication details, or source authenticity.
- It does not independently read complete academic papers.
- It does not assess study methodology or publication quality.
- It does not establish causality or factual correctness.
- Keyword matching may miss paraphrases and may select sentences that share terms without sharing meaning.
- Template-generated subquestions may be too broad or unsuitable for specialized research topics.
- Evidence counts are heuristic and must not be interpreted as confidence scores.
- All candidate evidence requires human review.

## 13. Human Review and Responsible Use

Users should inspect the original source material before relying on extracted statements. ResearchPilot is intended to assist with organizing research work, not replace academic reading, critical evaluation, or expert judgment.

No candidate statement should be presented as a verified research finding solely because it was returned by this agent.

## Decision Logic

ResearchPilot follows a deterministic sequence of decisions when processing a research request.

1. **Input acceptance:** The system checks whether the input is an object containing a non-empty research question and a non-empty list of source records. Invalid input is rejected.

2. **Source validation:** Each source must contain a non-empty source ID, title, and text. Duplicate source IDs are rejected. Optional year and tags fields are checked for their expected types.

3. **Question decomposition:** After validation, the system generates three candidate subquestions using fixed templates covering key concepts, methods and evidence, and findings and limitations.

4. **Search-term selection:** The research question is converted into lowercase searchable tokens. Common stopwords are excluded using the STOPWORDS set.

5. **Sentence matching:** Each source text is split into sentences. The system tokenizes each sentence and compares its terms with the research-question terms.

6. **Candidate selection:** A sentence is retained only when its number of shared terms meets or exceeds the configured min_overlap threshold. The default threshold is one.

7. **Traceability decision:** Every retained sentence is associated with its original source ID and title. The system does not create source references that were not supplied by the user.

8. **Coverage decision:** The system identifies which supplied sources produced at least one candidate evidence sentence and which sources produced none.

9. **Output construction:** The validated question, generated subquestions, source coverage information, and candidate evidence are assembled into a structured JSON research plan.

10. **Human review:** Extracted sentences remain labelled as candidates. They are not treated as verified findings because lexical overlap alone cannot establish semantic relevance or factual correctness.

### Decision Rules and Limitations

- Invalid input causes the pipeline to stop with a validation error.
- Duplicate source identifiers are not accepted.
- An empty or non-searchable research question is rejected.
- The minimum overlap threshold must be a positive integer.
- A source without matching sentences is reported as having no candidate evidence.
- No external search or language model is used to fill evidence gaps.
- Candidate evidence must be checked against the original source before academic use.
