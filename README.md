# Planning Agent

A deterministic, structured-data planning engine for the meverd-collab AI Opportunity Company.

## Mission

Turn approved company goals and structured manager reports into explainable, resource-aware, dependency-aware planning proposals across long-term, annual, quarterly, monthly, weekly, and daily horizons.

## Authority boundary

This agent is **recommend-only**. It may validate inputs, rank proposals, draft schedules, identify resource conflicts, monitor reported progress, and recommend changes. It must never execute tasks, issue binding instructions, approve or spend budgets, purchase goods, place orders, sign contracts, send external messages, or claim progress without evidence.

Every plan is a proposal. The Coordinator retains decision authority; the Operations Manager coordinates execution only after approval.

## Design principles

- Deterministic core: identical normalized inputs produce identical outputs.
- No paid model/API dependency in the core.
- Structured JSON input and JSON output, with a human-readable Markdown report.
- Explicit separation of facts, assumptions, estimates, and unknowns.
- No fabricated dates, capacities, costs, or performance values.
- Configurable and explainable prioritization; no hidden financial thresholds.
- Timezone-aware planning; default timezone is Asia/Tehran.
- Versionable outputs and traceable input identifiers.

## Planned capabilities

1. Input validation and normalization.
2. Strategic and operational objective mapping.
3. Explainable task prioritization.
4. Resource and budget constraint analysis.
5. Dependency-aware scheduling and milestone planning.
6. Conflict detection.
7. Scenario analysis with explicit assumptions.
8. Progress and variance monitoring.
9. JSON and Markdown reporting.

## Development status

Repository initialized. Implementation is being delivered in staged, independently tested increments. Until the acceptance suite passes, this project is not approved for integration into the central company.

## Local development

Requires Python 3.11 or newer.

```bash
python -m pip install -e ".[dev]"
pytest
```

## Input/output contract

The detailed schema and examples will be documented alongside the implementation. Missing values must remain unknown; they must not be silently replaced with invented defaults.

## Safety

All outputs default to planning_status=proposed, approval_required=true, and execution_authorized=false. The engine is advisory software, not an autonomous execution agent.
