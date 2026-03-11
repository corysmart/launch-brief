from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Literal

Area = Literal[
    "Scope",
    "Engineering",
    "QA / Validation",
    "Go-to-Market",
    "Support / Operations",
    "Approvals",
]
ArtifactType = Literal["jira_issue", "gdoc_finding"]
ArtifactKind = Literal["task", "milestone", "decision", "approval"]
Status = Literal["ready", "at_risk", "blocked", "unknown"]
Severity = Literal["low", "medium", "high"]

AREA_ORDER: tuple[Area, ...] = (
    "Scope",
    "Engineering",
    "QA / Validation",
    "Go-to-Market",
    "Support / Operations",
    "Approvals",
)
REQUIRED_AREAS: tuple[Area, ...] = (
    "Engineering",
    "QA / Validation",
    "Go-to-Market",
    "Support / Operations",
    "Approvals",
)
STATUS_DISPLAY: dict[Status, str] = {
    "ready": "Ready",
    "at_risk": "At risk",
    "blocked": "Blocked",
    "unknown": "Unknown",
}
STATUS_PRIORITY: dict[Status, int] = {
    "blocked": 0,
    "at_risk": 1,
    "unknown": 2,
    "ready": 3,
}
SEVERITY_PRIORITY: dict[Severity, int] = {
    "high": 0,
    "medium": 1,
    "low": 2,
}
FIELD_LABELS: dict[str, str] = {
    "launch_date": "Launch date",
    "go_no_go_date": "Go / no-go review date",
    "code_freeze_date": "Code freeze date",
    "legal_refund_approval": "Legal refund approval",
}


@dataclass(frozen=True)
class Citation:
    connector: str
    reference: str
    location: str | None = None

    def render(self) -> str:
        if self.location:
            return f"[{self.connector}:{self.reference} > {self.location}]"
        return f"[{self.connector}:{self.reference}]"

    def key(self) -> tuple[str, str, str]:
        return (self.connector, self.reference, self.location or "")


@dataclass(frozen=True)
class LaunchArtifact:
    artifact_type: ArtifactType
    kind: ArtifactKind
    area: Area
    title: str
    summary: str
    status: Status
    citations: tuple[Citation, ...]
    owner: str | None = None
    due_date: date | None = None
    next_action: str | None = None
    impact: str | None = None
    dependency: str | None = None
    severity: Severity = "medium"
    required: bool = False
    field_name: str | None = None
    freshness: datetime | None = None
    extra: dict[str, str] = field(default_factory=dict)

    def is_stale(self, today: date, threshold_days: int = 7) -> bool:
        if self.freshness is None:
            return True
        return (today - self.freshness.date()).days > threshold_days
