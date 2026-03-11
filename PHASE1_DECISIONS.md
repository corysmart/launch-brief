# Phase 1 Decisions

## Product Focus

`Launch Brief` is a read-only launch readiness synthesizer. It is not a general summarization agent and it is not a broad enterprise search product.

The v1 question set is narrow:

- Are we ready to launch?
- What is most likely to delay or derail the launch?
- Who owns the next actions and open decisions?

## V1 Connectors

The first two connectors for v1 are:

1. Jira
2. Google Drive

## Why These Connectors

### Jira

- Provides structured status, owners, due dates, blockers, and issue relationships.
- Usually has lower ambiguity than chat.
- Can be scoped to a specific project, board, label, or saved filter.

### Google Drive

- Captures the launch plan, checklist, review docs, and approval notes that leadership actually reads.
- Can be scoped to specific folders or docs, which lowers approval risk compared with broad workspace search.
- Adds the narrative context missing from ticket systems.

## Why Not Slack Or GitHub In V1

- Slack has high sensitivity and weak signal-to-noise unless channel scope is extremely tight.
- GitHub is useful for engineering progress, but it does not usually capture go-to-market readiness, launch criteria, or approvals.
- Both remain strong follow-on connectors after the app proves citation quality and scope discipline.

## Source Ranking

Source authority depends on the field being answered.

| Field | Primary source | Secondary source | Rule |
| --- | --- | --- | --- |
| Launch date | Google Drive launch plan or checklist | Jira release ticket | Prefer the approved launch document unless Jira explicitly records a newer confirmed date. |
| Go / no-go criteria | Google Drive launch checklist or review doc | Jira epic description | Prefer the doc that defines the review process. |
| Task status | Jira issue status | Google Drive notes | Prefer Jira for execution status. |
| Task owner | Jira assignee | Google Drive action item list | Prefer Jira unless the doc contains a newer explicit reassignment. |
| Blockers | Jira blocked issues | Google Drive review notes | Use both if they agree; mark a conflict if they diverge. |
| Approvals | Google Drive review doc or checklist | Jira signoff task | Prefer the source that names the approver and outcome explicitly. |

## Conflict Handling

When sources disagree:

1. Use the field-specific primary source above.
2. Prefer the more recent explicit update over older summaries.
3. If neither source is clearly authoritative, keep both claims in the brief and label the area `Conflict`.
4. Reduce confidence for the affected section and for the overall brief if the conflict is material.

## Citation Rules

- Every material claim must include a citation.
- Use claim-level citations, not one citation per section.
- Cite both sources when a conclusion depends on corroboration.
- If a statement is inferred rather than stated, mark it as `Inference:` and cite the evidence that supports it.
- Do not cite a summary as proof for a claim that only appears in another uncited source.

## Confidence Rules

| Confidence | Meaning |
| --- | --- |
| High | The claim is explicit in an authoritative source and is supported by a second recent source or by structured system data. |
| Medium | The claim is explicit in one authoritative source but lacks recent corroboration, or there is minor ambiguity. |
| Low | The claim depends on inference, stale data, or unresolved source conflict. |

Overall brief confidence should never be higher than the weakest material area affecting launch timing or launch approval.

## Scope Guardrails

- Read only from approved Jira projects, filters, issues, folders, or docs.
- Answer launch-readiness questions only.
- Exclude unrelated historical context unless it changes the launch decision.
- Avoid broad summarization of all documents in a folder.
- Do not write back to source systems.

## Phase 2 Implications

Phase 2 should normalize Jira issues and Google Drive document findings into one internal model with:

- artifact type
- title
- status
- owner
- date
- dependency
- citation pointer
- freshness timestamp
