from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Iterable, Sequence

from .models import (
    AREA_ORDER,
    FIELD_LABELS,
    REQUIRED_AREAS,
    SEVERITY_PRIORITY,
    STATUS_DISPLAY,
    STATUS_PRIORITY,
    Citation,
    LaunchArtifact,
)


@dataclass(frozen=True)
class AreaRow:
    area: str
    status: str
    note: str
    citations: tuple[Citation, ...]


@dataclass(frozen=True)
class Conflict:
    field_name: str
    label: str
    values: tuple[str, ...]
    citations: tuple[Citation, ...]


@dataclass(frozen=True)
class MissingContextItem:
    text: str
    citations: tuple[Citation, ...] = ()


def generate_brief(
    launch_name: str,
    artifacts: Sequence[LaunchArtifact],
    generated_at: date | None = None,
) -> str:
    today = generated_at or date.today()
    conflicts = _detect_conflicts(artifacts)
    area_rows = [_build_area_row(area, artifacts) for area in AREA_ORDER]
    missing_context = _collect_missing_context(artifacts, conflicts, today)
    overall_status = _overall_status(area_rows, artifacts)
    recommendation = _recommendation(overall_status)
    confidence = _confidence(missing_context)

    lines: list[str] = [
        f"# Launch Brief: {launch_name}",
        "",
        f"Generated: {today.isoformat()}",
        f"Overall status: {overall_status}",
        f"Recommendation: {recommendation}",
        f"Confidence: {confidence}",
        "",
        "## 1. Executive Summary",
    ]
    lines.extend(_executive_summary(artifacts, conflicts, overall_status, recommendation))
    lines.extend(
        [
            "",
            "## 2. Launch Readiness Snapshot",
            "",
            "| Area | Status | Notes | Citations |",
            "| --- | --- | --- | --- |",
        ]
    )
    for row in area_rows:
        lines.append(
            "| "
            + " | ".join(
                [
                    row.area,
                    row.status,
                    row.note,
                    ", ".join(citation.render() for citation in row.citations) or "-",
                ]
            )
            + " |"
        )

    lines.extend(["", "## 3. Critical Risks And Blockers"])
    lines.extend(_risk_section(artifacts))

    lines.extend(["", "## 4. Open Decisions"])
    lines.extend(_decision_section(artifacts))

    lines.extend(["", "## 5. Milestones And Dates"])
    lines.extend(_milestone_section(artifacts, conflicts))

    lines.extend(["", "## 6. Owners And Next Actions"])
    lines.extend(_next_actions_section(artifacts))

    lines.extend(["", "## 7. Missing Context And Conflicts"])
    lines.extend(_missing_context_section(missing_context))

    lines.extend(["", "## 8. Source Appendix"])
    lines.extend(_source_appendix(artifacts))

    return "\n".join(lines).strip() + "\n"


def _executive_summary(
    artifacts: Sequence[LaunchArtifact],
    conflicts: Sequence[Conflict],
    overall_status: str,
    recommendation: str,
) -> list[str]:
    lines: list[str] = []
    blockers = _sorted_artifacts(
        [artifact for artifact in artifacts if artifact.status in {"blocked", "at_risk"}]
    )
    milestones = _summary_milestones(artifacts)
    next_actions = _sorted_artifacts([artifact for artifact in artifacts if artifact.next_action])

    if blockers:
        top = blockers[0]
        due_text = f" by {top.due_date.isoformat()}" if top.due_date else ""
        lines.append(
            "- "
            + f"Inference: {recommendation} until {top.title.lower()} is resolved{due_text}."
            + _citation_suffix(top.citations)
        )
    else:
        lines.append("- Inference: No blocking evidence was found in the current source set.")

    if milestones:
        selected = milestones[:2]
        detail = "; ".join(
            f"{artifact.title}: {artifact.due_date.isoformat()}" for artifact in selected if artifact.due_date
        )
        citations = tuple(
            citation for artifact in selected for citation in artifact.citations
        )
        lines.append(f"- Key dates: {detail}." + _citation_suffix(citations))

    if blockers:
        top = blockers[0]
        impact = top.impact or top.summary
        lines.append(
            f"- Highest risk: {impact.rstrip('.')}."
            + _citation_suffix(top.citations)
        )

    if next_actions:
        top = next_actions[0]
        owner = top.owner or "Unassigned"
        due_text = f" by {top.due_date.isoformat()}" if top.due_date else ""
        lines.append(
            f"- Most important next action: {owner} should {top.next_action}{due_text}."
            + _citation_suffix(top.citations)
        )

    if conflicts:
        conflict = conflicts[0]
        values = " and ".join(conflict.values)
        lines.append(
            f"- Confidence is reduced because {conflict.label.lower()} appears as {values} across sources."
            + _citation_suffix(conflict.citations)
        )

    if overall_status == "Green" and not conflicts:
        return lines[:4]
    return lines[:5]


def _build_area_row(area: str, artifacts: Sequence[LaunchArtifact]) -> AreaRow:
    relevant = [artifact for artifact in artifacts if artifact.area == area]
    if not relevant:
        return AreaRow(area=area, status="Unknown", note="No evidence collected yet.", citations=())

    top = _sorted_artifacts(relevant)[0]
    status = STATUS_DISPLAY[_aggregate_status(relevant)]
    if top.status in {"blocked", "at_risk"} and top.dependency:
        note = f"{top.title}. Dependency: {top.dependency}."
    else:
        note = top.summary.rstrip(".") + "."
    return AreaRow(area=area, status=status, note=note, citations=top.citations)


def _risk_section(artifacts: Sequence[LaunchArtifact]) -> list[str]:
    items = _sorted_artifacts(
        [
            artifact
            for artifact in artifacts
            if artifact.status in {"blocked", "at_risk"} and artifact.kind in {"task", "approval", "decision"}
        ]
    )
    if not items:
        return ["- No launch-critical risks or blockers were found in the current source set."]

    lines: list[str] = []
    for artifact in items:
        owner = artifact.owner or "Unassigned"
        due = artifact.due_date.isoformat() if artifact.due_date else "Unknown"
        impact = artifact.impact or artifact.summary
        lines.append(
            "- "
            + f"{STATUS_DISPLAY[artifact.status]}: {artifact.title}. "
            + f"Impact: {impact.rstrip('.')}. "
            + f"Owner: {owner}. "
            + f"Next action: {artifact.next_action or 'Confirm remediation plan'}. "
            + f"Due: {due}."
            + _citation_suffix(artifact.citations)
        )
    return lines


def _decision_section(artifacts: Sequence[LaunchArtifact]) -> list[str]:
    items = _sorted_artifacts(
        [artifact for artifact in artifacts if artifact.kind == "decision" and artifact.status != "ready"]
    )
    if not items:
        return ["- No open launch decisions were found in the current source set."]

    lines: list[str] = []
    for artifact in items:
        owner = artifact.owner or "Unassigned"
        due = artifact.due_date.isoformat() if artifact.due_date else "Unknown"
        lines.append(
            "- "
            + f"{artifact.title}. "
            + f"Decision owner: {owner}. "
            + f"Required by: {due}. "
            + f"Notes: {artifact.summary.rstrip('.')}. "
            + f"Next action: {artifact.next_action or 'Decide and update the launch plan'}."
            + _citation_suffix(artifact.citations)
        )
    return lines


def _milestone_section(
    artifacts: Sequence[LaunchArtifact],
    conflicts: Sequence[Conflict],
) -> list[str]:
    milestones = _sorted_artifacts(
        [artifact for artifact in artifacts if artifact.kind == "milestone" and artifact.due_date]
    )
    lines: list[str] = []
    seen_fields = {conflict.field_name for conflict in conflicts}
    for conflict in conflicts:
        values = " and ".join(conflict.values)
        lines.append(
            "- "
            + f"Conflict: {conflict.label} appears as {values} across sources."
            + _citation_suffix(conflict.citations)
        )

    for artifact in milestones:
        if artifact.field_name in seen_fields:
            continue
        owner = artifact.owner or "Unassigned"
        label = FIELD_LABELS.get(artifact.field_name or "", artifact.title)
        lines.append(
            "- "
            + f"{label}: {artifact.due_date.isoformat()}. "
            + f"Owner: {owner}. "
            + f"Notes: {artifact.summary.rstrip('.')}."
            + _citation_suffix(artifact.citations)
        )

    if lines:
        return lines
    return ["- No milestone dates were found in the current source set."]


def _next_actions_section(artifacts: Sequence[LaunchArtifact]) -> list[str]:
    items = _sorted_artifacts([artifact for artifact in artifacts if artifact.next_action])[:10]
    if not items:
        return ["- No next actions were found in the current source set."]

    lines: list[str] = []
    for artifact in items:
        owner = artifact.owner or "Unassigned"
        due = artifact.due_date.isoformat() if artifact.due_date else "Unknown"
        lines.append(
            "- "
            + f"{artifact.next_action}. "
            + f"Owner: {owner}. "
            + f"Due: {due}. "
            + f"Source: {artifact.title}."
            + _citation_suffix(artifact.citations)
        )
    return lines


def _missing_context_section(items: Sequence[MissingContextItem]) -> list[str]:
    if not items:
        return ["- No material gaps or conflicts were detected in the current source set."]
    return [f"- {item.text}{_citation_suffix(item.citations)}" for item in items]


def _source_appendix(artifacts: Sequence[LaunchArtifact]) -> list[str]:
    citations = _unique_citations(artifact.citations for artifact in artifacts)
    if not citations:
        return ["- No source citations were recorded."]
    return [f"- {citation.render()}" for citation in citations]


def _collect_missing_context(
    artifacts: Sequence[LaunchArtifact],
    conflicts: Sequence[Conflict],
    today: date,
) -> list[MissingContextItem]:
    items: list[MissingContextItem] = []

    artifact_areas = {artifact.area for artifact in artifacts}
    for area in REQUIRED_AREAS:
        if area not in artifact_areas:
            items.append(MissingContextItem(text=f"{area} has no launch-readiness evidence yet."))

    for conflict in conflicts:
        values = " and ".join(conflict.values)
        items.append(
            MissingContextItem(
                text=f"{conflict.label} conflicts across sources: {values}.",
                citations=conflict.citations,
            )
        )

    for artifact in _sorted_artifacts(artifacts):
        if artifact.is_stale(today):
            items.append(
                MissingContextItem(
                    text=f"{artifact.title} is based on stale evidence from before {(today.isoformat())}.",
                    citations=artifact.citations,
                )
            )
            break

    for artifact in _sorted_artifacts(artifacts):
        if artifact.status in {"blocked", "at_risk"} and not artifact.owner:
            items.append(
                MissingContextItem(
                    text=f"{artifact.title} is missing an owner even though it affects launch readiness.",
                    citations=artifact.citations,
                )
            )
            break

    for artifact in _sorted_artifacts(artifacts):
        if artifact.required and artifact.status != "ready":
            items.append(
                MissingContextItem(
                    text=f"Required approval is not yet cleared for {artifact.title}.",
                    citations=artifact.citations,
                )
            )
            break

    return items


def _detect_conflicts(artifacts: Sequence[LaunchArtifact]) -> list[Conflict]:
    grouped: dict[str, list[LaunchArtifact]] = defaultdict(list)
    for artifact in artifacts:
        if artifact.field_name and artifact.due_date:
            grouped[artifact.field_name].append(artifact)

    conflicts: list[Conflict] = []
    for field_name, items in grouped.items():
        values = sorted({artifact.due_date.isoformat() for artifact in items if artifact.due_date})
        if len(values) < 2:
            continue
        citations = _unique_citations(artifact.citations for artifact in items)
        conflicts.append(
            Conflict(
                field_name=field_name,
                label=FIELD_LABELS.get(field_name, field_name.replace("_", " ").title()),
                values=tuple(values),
                citations=tuple(citations),
            )
        )
    return conflicts


def _overall_status(area_rows: Sequence[AreaRow], artifacts: Sequence[LaunchArtifact]) -> str:
    if any(artifact.kind == "approval" and artifact.required and artifact.status == "blocked" for artifact in artifacts):
        return "Red"
    if any(row.status == "Blocked" and row.area in REQUIRED_AREAS for row in area_rows):
        return "Red"
    if any(row.status == "At risk" for row in area_rows):
        return "Yellow"
    if all(row.status in {"Ready", "Unknown"} for row in area_rows) and any(row.status == "Ready" for row in area_rows):
        return "Green"
    return "Yellow"


def _recommendation(overall_status: str) -> str:
    if overall_status == "Green":
        return "Proceed"
    if overall_status == "Yellow":
        return "Proceed with conditions"
    return "Hold"


def _confidence(missing_context: Sequence[MissingContextItem]) -> str:
    if len(missing_context) >= 3:
        return "Low"
    if missing_context:
        return "Medium"
    return "High"


def _aggregate_status(artifacts: Sequence[LaunchArtifact]) -> str:
    return min((artifact.status for artifact in artifacts), key=lambda status: STATUS_PRIORITY[status])


def _sorted_artifacts(artifacts: Sequence[LaunchArtifact]) -> list[LaunchArtifact]:
    return sorted(
        artifacts,
        key=lambda artifact: (
            STATUS_PRIORITY[artifact.status],
            0 if artifact.required else 1,
            SEVERITY_PRIORITY[artifact.severity],
            artifact.due_date or date.max,
            artifact.title.lower(),
        ),
    )


def _summary_milestones(artifacts: Sequence[LaunchArtifact]) -> list[LaunchArtifact]:
    milestones = [
        artifact for artifact in artifacts if artifact.kind == "milestone" and artifact.due_date
    ]
    grouped: dict[str, list[LaunchArtifact]] = defaultdict(list)
    for artifact in milestones:
        grouped[artifact.field_name or artifact.title].append(artifact)

    selections: list[LaunchArtifact] = []
    for field_name in ("launch_date", "go_no_go_date", "code_freeze_date"):
        if grouped.get(field_name):
            selections.append(_preferred_summary_artifact(grouped[field_name]))

    if selections:
        return selections[:2]
    return _sorted_artifacts(milestones)[:2]


def _preferred_summary_artifact(artifacts: Sequence[LaunchArtifact]) -> LaunchArtifact:
    connector_order = {"gdoc": 0, "jira": 1}
    return sorted(
        artifacts,
        key=lambda artifact: (
            min(
                connector_order.get(citation.connector, 99)
                for citation in artifact.citations
            ),
            STATUS_PRIORITY[artifact.status],
            artifact.due_date or date.max,
            artifact.title.lower(),
        ),
    )[0]


def _unique_citations(groups: Iterable[Sequence[Citation]]) -> list[Citation]:
    seen: set[tuple[str, str, str]] = set()
    citations: list[Citation] = []
    for group in groups:
        for citation in group:
            key = citation.key()
            if key in seen:
                continue
            seen.add(key)
            citations.append(citation)
    connector_order = {"gdoc": 0, "jira": 1}
    return sorted(
        citations,
        key=lambda citation: (
            connector_order.get(citation.connector, 99),
            citation.reference.lower(),
            (citation.location or "").lower(),
        ),
    )


def _citation_suffix(citations: Sequence[Citation]) -> str:
    unique = _unique_citations([citations])
    if not unique:
        return ""
    return " (" + ", ".join(citation.render() for citation in unique) + ")"
