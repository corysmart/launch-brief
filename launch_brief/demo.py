from __future__ import annotations

from datetime import date
from pathlib import Path

from .brief import generate_brief
from .normalizers import load_json, normalize_gdrive_findings, normalize_jira_issues


def load_demo_artifacts():
    examples_dir = Path(__file__).resolve().parent.parent / "examples"
    jira_records = load_json(examples_dir / "jira_issues.json")
    gdrive_records = load_json(examples_dir / "gdrive_findings.json")
    return normalize_jira_issues(jira_records) + normalize_gdrive_findings(gdrive_records)


def build_demo_brief(generated_at: date | None = None) -> str:
    return generate_brief(
        launch_name="Payments Launch",
        artifacts=load_demo_artifacts(),
        generated_at=generated_at or date.today(),
    )


def main() -> None:
    print(build_demo_brief(), end="")
