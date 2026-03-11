# Launch Brief

`Launch Brief` is a ChatGPT app concept for turning scattered launch context into a single decision-ready brief.

The v1 product pulls read-only context from Jira and Google Drive, then produces:

- current launch status
- key risks and blockers
- owners and next actions
- open decisions
- a concise executive summary
- explicit citations and confidence signals

## Why This Exists

Teams already have tools for tickets, chat, and docs. What they often lack is a clean synthesis layer that turns fragmented updates into a brief that leadership and operators can actually use.

## V1 Product Definition

The product is narrowly scoped to launch readiness.

It should answer three questions well:

- Are we ready to launch?
- What is most likely to delay or derail the launch?
- Who owns the next actions and open decisions?

It should not behave like a general-purpose summarizer across every system.

## Initial Scope

- Start with read-only data access
- Support a narrow set of launch-oriented prompts
- Produce a consistent brief format instead of open-ended chat output
- Emphasize traceability to source material
- Limit connectors to Jira and Google Drive for v1
- Restrict access to approved projects, filters, folders, and docs

## Non-Goals

- No project management replacement
- No write-back to source systems in v1
- No broad enterprise search product
- No attempt to summarize every channel or every document
- No Slack ingestion in v1
- No GitHub ingestion in v1

## Potential Users

- founders
- chiefs of staff
- product managers
- engineering managers
- launch and operations teams

## Long-Term Direction

Later versions can add optional workflows such as follow-up reminders, stakeholder variants of the brief, and scheduled brief generation.

## Working Artifacts

- See `BRIEF_TEMPLATE.md` for the default brief structure.
- See `PHASE1_DECISIONS.md` for connector choice, source ranking, citation rules, and confidence policy.

## Prototype

A minimal Python prototype now lives in `launch_brief/`.

It includes:

- a shared internal model for Jira issues and Google Drive findings
- connector-specific normalization
- markdown brief generation
- sample fixtures under `examples/`
- tests under `tests/`

Run the demo brief:

```bash
python3 -m launch_brief
```

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```
