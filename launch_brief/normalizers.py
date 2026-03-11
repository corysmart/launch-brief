from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .models import AREA_ORDER, Citation, LaunchArtifact


def load_json(path: str | Path) -> list[dict[str, Any]]:
    payload = Path(path).read_text(encoding="utf-8")
    data = json.loads(payload)
    if not isinstance(data, list):
        raise ValueError(f"Expected a list payload in {path}")
    return data


def normalize_jira_issues(records: list[dict[str, Any]]) -> list[LaunchArtifact]:
    return [normalize_jira_issue(record) for record in records]


def normalize_gdrive_findings(records: list[dict[str, Any]]) -> list[LaunchArtifact]:
    return [normalize_gdrive_finding(record) for record in records]


def normalize_jira_issue(record: dict[str, Any]) -> LaunchArtifact:
    kind = _coerce_kind(record.get("issue_type"), fallback="task")
    return LaunchArtifact(
        artifact_type="jira_issue",
        kind=kind,
        area=_coerce_area(record.get("area")),
        title=record["summary"],
        summary=record.get("detail") or record["summary"],
        status=_coerce_status(record.get("status")),
        citations=(Citation(connector="jira", reference=record["key"]),),
        owner=record.get("assignee"),
        due_date=_parse_date(record.get("due_date")),
        next_action=record.get("next_action"),
        impact=record.get("impact"),
        dependency=record.get("blocked_by"),
        severity=_coerce_severity(record.get("severity")),
        required=bool(record.get("required", False)),
        field_name=record.get("field_name"),
        freshness=_parse_datetime(record.get("updated_at")),
    )


def normalize_gdrive_finding(record: dict[str, Any]) -> LaunchArtifact:
    kind = _coerce_kind(record.get("finding_type"), fallback="decision")
    return LaunchArtifact(
        artifact_type="gdoc_finding",
        kind=kind,
        area=_coerce_area(record.get("area")),
        title=record.get("title") or record["summary"],
        summary=record["summary"],
        status=_coerce_status(record.get("status")),
        citations=(
            Citation(
                connector="gdoc",
                reference=record["document_title"],
                location=record.get("section"),
            ),
        ),
        owner=record.get("owner"),
        due_date=_parse_date(record.get("date")),
        next_action=record.get("next_action"),
        impact=record.get("impact"),
        dependency=record.get("dependency"),
        severity=_coerce_severity(record.get("severity")),
        required=bool(record.get("required", False)),
        field_name=record.get("field_name"),
        freshness=_parse_datetime(record.get("updated_at")),
    )


def _coerce_area(value: Any) -> str:
    if value in AREA_ORDER:
        return value
    raise ValueError(f"Unsupported launch area: {value!r}")


def _coerce_status(value: Any) -> str:
    allowed = {"ready", "at_risk", "blocked", "unknown"}
    if value not in allowed:
        raise ValueError(f"Unsupported launch status: {value!r}")
    return value


def _coerce_kind(value: Any, fallback: str) -> str:
    kinds = {
        "task": "task",
        "Task": "task",
        "milestone": "milestone",
        "Milestone": "milestone",
        "decision": "decision",
        "Decision": "decision",
        "approval": "approval",
        "Approval": "approval",
    }
    return kinds.get(value, fallback)


def _coerce_severity(value: Any) -> str:
    if value in {"low", "medium", "high"}:
        return value
    return "medium"


def _parse_date(value: Any) -> date | None:
    if not value:
        return None
    return date.fromisoformat(value)


def _parse_datetime(value: Any) -> datetime | None:
    if not value:
        return None
    text = str(value)
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)
