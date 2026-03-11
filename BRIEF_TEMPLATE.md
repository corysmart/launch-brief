# Launch Brief Template

## Goal

Produce a decision-ready launch readiness brief, not a generic project summary.

## Output Contract

- Generate one brief per launch, release, or major milestone review.
- Keep the brief short enough to scan in a few minutes.
- Attach at least one citation to every factual claim about status, owner, date, blocker, or decision.
- Separate direct source facts from assistant inference.
- Prefer explicit `Unknown` or `Conflict` labels over unsupported synthesis.

## Header

- Launch name
- Brief timestamp
- Overall status: `Green`, `Yellow`, or `Red`
- Recommendation: `Proceed`, `Proceed with conditions`, or `Hold`
- Confidence: `High`, `Medium`, or `Low`

## Section Order

### 1. Executive Summary

Include 3 to 5 bullets that answer:

- What is launching
- Whether the launch is on track
- The top reasons to proceed or hold
- The single most important next action

### 2. Launch Readiness Snapshot

Use a compact table with the following rows:

| Area | Status | Notes | Citations |
| --- | --- | --- | --- |
| Scope |  |  |  |
| Engineering |  |  |  |
| QA / Validation |  |  |  |
| Go-to-Market |  |  |  |
| Support / Operations |  |  |  |
| Approvals |  |  |  |

Rules:

- Status must be `Ready`, `At risk`, `Blocked`, or `Unknown`.
- Notes should explain only the highest-signal reason for the status.
- Skip rows only if the launch clearly does not require that area.

### 3. Critical Risks And Blockers

List only the items that could change launch timing, scope, or confidence.

For each item include:

- Risk or blocker
- Impact
- Owner
- Next action
- Due date
- Citations

### 4. Open Decisions

Capture unresolved decisions that materially affect launch readiness.

For each decision include:

- Decision statement
- Options if known
- Decision owner
- Latest required-by date
- Citations

### 5. Milestones And Dates

Summarize the dates leadership will ask about first:

- Target launch date
- Go / no-go review date
- Code freeze or content freeze date if relevant
- External dependency dates

If dates conflict across sources, show the conflict instead of picking one silently.

### 6. Owners And Next Actions

List the next 5 to 10 concrete actions with:

- Action
- Owner
- Due date
- Linked source

Prefer actions due in the next 7 days or blocking the next major milestone.

### 7. Missing Context And Conflicts

Call out gaps that reduce confidence, including:

- Missing owner
- Missing due date
- Stale source data
- Contradictory status across sources
- Required approvals not found

Each item should include the affected area and the reason confidence is reduced.

### 8. Source Appendix

List the sources actually used in the brief in priority order.

Recommended citation format:

- `[jira:PROJECT-123]`
- `[gdoc:Launch Plan > Go/No-Go]`

## Writing Rules

- Lead with the launch decision, not background.
- Prefer concrete nouns, dates, and owners over narrative filler.
- Do not restate every ticket or doc section.
- Do not infer an owner from team membership alone.
- Do not infer a date from surrounding context unless the source is explicit.
- If the model makes an inference, label it with `Inference:` and keep it short.

## Acceptance Criteria

A completed brief is acceptable only if:

- A reader can answer "Should we launch?" in under 2 minutes.
- Every critical claim is traceable to a source.
- Missing or conflicting context is obvious.
- The brief stays focused on launch readiness, blockers, and ownership.
