from pathlib import Path

root = Path(__file__).resolve().parents[1]
issues = []

for path in root.rglob("*"):
    if not path.is_file():
        continue
    if path == Path(__file__).resolve():
        continue
    if any(part in {".venv", ".git", "__pycache__"} for part in path.parts):
        continue

    if path.suffix in {".py", ".yaml", ".md", ".json"}:
        content = path.read_text(encoding="utf-8", errors="ignore").lower()
        if "-----begin private key-----" in content or "aws_secret_access_key=" in content:
            issues.append(str(path.relative_to(root)))

print({"potential_secret_markers": issues, "passed": not issues})
raise SystemExit(bool(issues))
