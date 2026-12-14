from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[1]
manifest = yaml.safe_load((root / "agent.yaml").read_text(encoding="utf-8"))
required = ["SOUL.md", "RULES.md", "DUTIES.md", "AGENTS.md", "EXPLAINABILITY.md", "README.md"]
missing = [name for name in required if not (root / name).is_file()]
for name in ["validate-research-input", "decompose-research-question", "map-candidate-evidence"]:
    if not (root / "tools" / f"{name}.yaml").is_file():
        missing.append(f"tools/{name}.yaml")
if not (root / "skills/traceable-research-planning/SKILL.md").is_file():
    missing.append("skills/traceable-research-planning/SKILL.md")
print({"agent": manifest.get("name"), "missing": missing, "ready": not missing})
raise SystemExit(bool(missing))
