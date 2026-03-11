# Launch Brief Plan

## Phase 1

- Define the exact launch brief template
- Pick the first connectors for v1
- Define source ranking and citation rules
- Narrow the app to launch readiness rather than generic summarization

### Phase 1 Deliverables

- `BRIEF_TEMPLATE.md`
- `PHASE1_DECISIONS.md`
- `README.md` updated to match the v1 scope

### Phase 1 Decisions

- v1 connectors: Jira and Google Drive
- Launch Brief is a launch-readiness product, not a generic summarizer
- Citations are required for every material claim
- Confidence must degrade when context is stale, missing, or conflicting

## Phase 2

- Build connector ingestion for a minimal source set
- Normalize Jira issues and Google Drive docs into one internal model
- Generate a structured brief with citations
- Add confidence signals for incomplete context

### Phase 2 Deliverables

- `launch_brief/` Python prototype with a shared internal model
- Jira and Google Drive normalizers
- Markdown brief generation aligned to `BRIEF_TEMPLATE.md`
- Demo fixtures under `examples/`
- Tests under `tests/`

### Phase 2 Status

- A runnable prototype now generates a launch brief from sample Jira and Google Drive inputs
- The prototype handles citations, launch-date conflicts, required approvals, and confidence degradation

## Phase 3

- Improve entity resolution for owners, dates, and milestones
- Add stakeholder-specific views such as exec, engineering, and marketing
- Add optional scheduled brief generation

## Phase 4

- Validate summary accuracy and citation quality
- Tune prompt boundaries to reduce overreach
- Prepare submission assets and review documentation

## Resolved Questions

- Resolved: Jira and Google Drive provide the best v1 signal with the lowest approval risk when access is tightly scoped.
- Resolved: Use field-specific source authority, then recency, then explicit conflict labeling.
- Resolved: The brief should emphasize launch decision, risk, and owner accountability before chronology.
