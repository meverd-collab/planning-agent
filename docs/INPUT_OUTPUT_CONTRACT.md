# Input and Output Contract (v1.2)

## Public entry point

`planning_agent.build_plan(payload: dict) -> dict`

The engine is deterministic and recommend-only. It consumes structured reports supplied by manager agents; it does not fetch reports or communicate with other repositories by itself.

## Required input

- `mission`: object with non-empty string `id` and `title`.

## Optional top-level input

- `company_goals`, `manager_plans`, `manager_reports`, `actual_performance`, `risks`, `assumptions`, and `kpis`: arrays.
- `resource_constraints.available_capacity`: resource-key to non-negative numeric capacity mapping.
- `planning_settings.horizons`: non-empty subset of `long_term`, `annual`, `quarterly`, `monthly`, `weekly`, `daily`.
- `planning_settings.timezone`: valid IANA timezone; defaults to `Asia/Tehran`.
- `planning_settings.as_of_date`: optional strict `YYYY-MM-DD` date.
- `planning_settings.priority_weights`: non-empty mapping of criteria to finite non-negative weights, with a positive total.

## Manager report shape

Each manager plan may contain `manager_id` and a `tasks` array. Every task requires non-empty string `id` and `title`. Task IDs must be unique across all manager plans.

Supported task fields:
- `depends_on`: array of task IDs.
- `scores`: mapping of criterion names to finite numbers from 0 to 5.
- `resource_requirements`: mapping of resource keys to finite non-negative amounts.
- `due_date`: optional strict `YYYY-MM-DD` date supplied by the source manager.
- `milestone`: optional boolean.
- `planned_progress`: optional finite number from 0 to 100.

Actual performance records require `task_id` and a finite `progress` from 0 to 100. Duplicate actual records for the same task are rejected. An optional `evidence_reference` is carried through but is not independently verified.

Assumptions must be objects. If `scenario` is supplied, it must be `optimistic`, `baseline`, or `downside`.

## Versioned manager report envelope

Each item in `manager_reports` must contain:
- `schema_version`: exactly `1.0`.
- `report_id`: unique non-empty string.
- `manager_id`: non-empty stable manager identifier, such as `finance`, `sales`, `marketing`, `procurement`, or `operations`.
- `generated_at`: ISO-8601 datetime including a timezone offset.
- `data_status`: `complete` or `partial`.
- `tasks`: array of task objects (may be empty).

Optional report sections are arrays of objects: `risks`, `assumptions`, `kpis`, and `actual_performance`. Optional `available_capacity` is a resource-key to capacity mapping; each resource must have one authoritative capacity provider across all reports and top-level input. Optional `unknowns` is an array and `evidence_references` is an array of non-empty strings.

Partial reports are accepted but produce warnings. Source manager, report ID, version, timestamp, status, and evidence references are retained in the output. The adapter does not fetch reports from GitHub or invoke manager agents; callers must supply the JSON objects. Evidence references are not independently verified.

## Resource analysis semantics

Resource requirements and capacities must use matching resource keys, compatible units, and the same aggregate planning window. The engine reports aggregate comparisons only. It does **not** perform time-phased resource leveling, and an aggregate overrun is not proof that tasks overlap in time. Missing capacity for a used resource is reported as missing coverage, never treated as zero capacity.

## Output

- `contract_version`: currently `1.2`.
- `planning_status`: `proposed`, `proposed_with_warnings`, or `invalid_input`.
- `planning_context`: requested horizons, timezone, supplied as-of date, and source manager IDs.
- `source_manager_reports`: metadata for each ingested manager report.
- `prioritized_tasks`: weighted scores using only supplied valid criteria; missing criteria are excluded and disclosed.
- `schedule`: deterministic dependency order, not calendar start/end dates.
- `resource_analysis`: aggregate requirements, capacity coverage, conflicts, and explicit time-phasing limitation.
- `warnings` and `unknowns`: missing context and capabilities that are not inferred.
- Every output requires Coordinator approval and explicitly denies execution and financial commitment authorization.

## Determinism and limitations

The engine does not read the system clock, make network calls, or invoke an LLM. Given the same JSON-compatible input and software version, the output is deterministic.

- Requested planning horizons are preserved as context; separate calendarized plans for each horizon are not yet generated.
- Missing duration, due date, capacity, price, or budget values remain unknown.
- Scenarios are assumption containers, not quantitative forecasts.
- Evidence references are carried through, not independently verified.
- No task execution, external communication, purchase, payment, contract, or budget approval is performed.

## Inter-agent integration boundary

Manager agents should provide a versioned JSON report conforming to this contract. The Coordinator remains the authority that approves or rejects the resulting proposal. The Operations Manager may coordinate execution only after that approval. No direct agent-to-agent calls or cross-repository automation are implemented in this version.
