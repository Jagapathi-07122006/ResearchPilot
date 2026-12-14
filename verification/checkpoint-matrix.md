# Checkpoint Matrix

| Area | Repository evidence | Local check |
|---|---|---|
| Minimal OpenGAP manifest | `agent.yaml` | `opengap validate -d .` |
| Agent guidance | SOUL, RULES, DUTIES, AGENTS | readiness audit |
| Tool manifests | Three tool YAML files | readiness audit |
| Skill | Traceable research planning | readiness audit |
| Implementation | `src/researchpilot/core.py` | pytest |
| Explainability | Actual heuristics and limits documented | manual review |
| Security | No embedded credentials expected | security audit |
