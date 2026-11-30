# Planning Agent

A deterministic, structured-data planning engine for the meverd-collab AI Opportunity Company.

## Mission

Convert approved company goals and structured reports from manager agents into explainable planning proposals. The engine supports task ranking, dependency ordering, aggregate resource checks, progress variance reporting, and explicit warnings about missing information.

## Authority boundary

This agent is **recommend-only**. It may validate inputs, rank proposals, draft dependency-aware schedules, identify aggregate resource-capacity overruns, monitor explicitly reported progress, and recommend decisions.

It must never execute tasks, issue binding instructions, approve or spend budgets, purchase goods, place orders, sign contracts, send external messages, or claim progress without evidence.

The Coordinator retains decision authority. The Operations Manager coordinates execution only after approval.

## Current implementation

- Deterministic Python core; no paid model/API dependency.
- Strict validation for mission, manager plans, task scores, progress, dates, assumptions, resource requirements, and planning settings.
- Configurable, explainable priority ranking.
- Dependency-aware topological ordering with missing-dependency and cycle detection.
- Aggregate resource requirement/capacity comparison with missing-capacity coverage reporting.
- Versioned manager-report adapter for finance, sales, marketing, procurement, and operations reports.\n- Explicit separation of warnings and unknowns.
- Progress variance based only on supplied actual-performance records.
- JSON output and Markdown report rendering.
- Versioned input/output contract: v1.1.

## Known limitations

- Planning horizons are recorded as context; calendarized daily/weekly/monthly/quarterly/annual plans are not yet generated.
- Scheduling orders dependencies but does not calculate start/end dates or durations.
- Resource analysis is aggregate only; it does not perform time-phased resource leveling.
- Scenario records carry assumptions but do not produce quantitative forecasts.
- Evidence references are preserved but not independently verified.
- Manager reports can be ingested when supplied as JSON; automatic cross-repository fetching, agent invocation, and central Coordinator integration are not implemented yet.

## Development status

This branch is under staged validation. A successful CI run is necessary but does not by itself approve integration into the central company. The open pull request must remain unmerged until the acceptance suite and inter-agent contract review are complete.

## Local development

Requires Python 3.11 or newer.

```bash
python -m pip install -e ".[dev]"
pytest -q
```

## Safety defaults

Every valid proposal requires approval. The engine always returns `execution_authorized=false` and `financial_commitment_authorized=false`.
