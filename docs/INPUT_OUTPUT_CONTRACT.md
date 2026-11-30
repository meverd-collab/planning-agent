# Input and Output Contract (v1)

## Input

The public entry point is planning_agent.build_plan(payload: dict) -> dict.

Required: mission object with non-empty id and title.

Optional top-level arrays: company_goals, manager_plans, actual_performance, risks, assumptions, kpis.

Each manager plan may contain manager_id and tasks. Every task requires id and title. Supported task fields include depends_on (task IDs), scores (criterion scores 0–5), resource_requirements (non-negative numeric amounts by resource key), due_date (supplied date), milestone (boolean), and planned_progress (0–100).

resource_constraints.available_capacity must use the same resource keys and compatible units/time window as task requirements. The v1 engine aggregates requirements; it does not solve time-phased resource leveling. Do not interpret aggregate totals as proof of simultaneous overload unless the supplied capacity uses the same aggregate planning window.

## Determinism

The engine does not read the system clock, make network calls, or invoke an LLM. Given the same JSON-compatible input and software version, the output is deterministic.

## Output

Successful plans have planning_status equal to proposed or proposed_with_warnings. Invalid input returns invalid_input and validation errors. Every output requires Coordinator approval and explicitly denies execution and financial commitment authorization.

## Limitations

- Scheduling computes a deterministic dependency order, not calendar start/end dates.
- Missing duration, due date, capacity, price, or budget values remain unknown.
- Scenario entries are assumption containers, not quantitative forecasts.
- Progress is accepted only from explicit actual-performance records; evidence references are carried through, not independently verified.
- Priority scores use only supplied valid criteria. Missing criteria are excluded from the weighted mean and disclosed.
- No task execution, external communication, purchase, payment, contract, or budget approval is performed.
