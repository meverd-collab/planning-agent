# Planning Agent

A deterministic, structured-data planning engine for the meverd-collab AI Opportunity Company.

## Mission

Turn approved company goals and structured reports from manager agents into explainable, resource-aware, dependency-aware planning proposals across long-term, annual, quarterly, monthly, weekly, and daily horizons. Requested horizons are currently retained as planning context; calendarized plans for each horizon are not yet generated.

## Authority boundary

This agent is **recommend-only**. It may validate inputs, rank proposals, draft dependency-aware schedules, identify aggregate resource-capacity overruns, monitor explicitly reported progress, and recommend decisions.

It must never execute tasks, issue binding instructions, approve or spend budgets, purchase goods, place orders, sign contracts, send external messages, or claim progress without evidence.

The Coordinator retains decision authority. The Operations Manager coordinates execution only after approval.

## Design principles

- Deterministic core: identical normalized inputs produce identical outputs.
- No paid model/API dependency in the core.
- Structured JSON input and JSON output, with a human-readable Markdown report.
- Explicit separation of facts, assumptions, estimates, and unknowns.
- No fabricated dates, capacities, costs, or performance values.
- Configurable and explainable prioritization; no hidden financial thresholds.
- Timezone is validated and retained; default timezone is Asia/Tehran.
- Versionable outputs and traceable input identifiers.

## Current implementation

- Strict validation for mission, manager plans, task scores, progress, dates, assumptions, resource requirements, and planning settings.
- Configurable, explainable priority ranking.
- Dependency-aware topological ordering with missing-dependency and cycle detection.
- Aggregate resource requirement/capacity comparison with missing-capacity coverage reporting.
- Versioned manager-report adapter for finance, sales, marketing, procurement, and operations reports (schema v1.0).
- Explicit separation of warnings and unknowns.
- Progress variance based only on supplied actual-performance records.
- JSON output and Markdown report rendering.
- Versioned input/output contract: v1.2.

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

## Input/output contract

See [docs/INPUT_OUTPUT_CONTRACT.md](docs/INPUT_OUTPUT_CONTRACT.md) for the v1.2 contract, including the versioned manager-report envelope and resource-analysis semantics. Missing values remain unknown; they must not be silently replaced with invented defaults.

## Safety defaults

Every valid proposal requires approval. The engine always returns `execution_authorized=false` and `financial_commitment_authorized=false`.
