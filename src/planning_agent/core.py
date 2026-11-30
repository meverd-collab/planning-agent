"""Public orchestration entry point for deterministic planning proposals."""
from __future__ import annotations

from typing import Any

from .validator import validate_input
from .prioritizer import prioritize_tasks
from .scheduler import schedule_tasks
from .resource_planner import analyze_resources
from .performance import monitor_progress
from .scenarios import build_scenarios
from .manager_report_adapter import prepare_manager_reports


def _invalid_result(errors: list[str], warnings: list[str] | None = None) -> dict:
    return {
        "contract_version": "1.2",
        "planning_status": "invalid_input",
        "validation": {"valid": False, "errors": errors, "warnings": warnings or []},
        "approval_required": True,
        "safety": {
            "mode": "recommend_only",
            "execution_authorized": False,
            "financial_commitment_authorized": False,
        },
    }


def build_plan(payload: Any) -> dict:
    if not isinstance(payload, dict):
        return _invalid_result(["Input must be a JSON object."])

    normalized = dict(payload)
    initial_validation = validate_input(normalized)
    if not initial_validation["valid"]:
        return _invalid_result(initial_validation["errors"], initial_validation["warnings"])

    report_metadata: list[dict] = []
    report_unknowns: list[dict] = []
    report_warnings: list[str] = []
    if "manager_reports" in normalized:
        prepared = prepare_manager_reports(normalized["manager_reports"])
        if not prepared["valid"]:
            return _invalid_result(prepared["errors"], prepared["warnings"])

        normalized["manager_plans"] = list(normalized.get("manager_plans", [])) + prepared["manager_plans"]
        for field in ("risks", "assumptions", "kpis", "actual_performance"):
            normalized[field] = list(normalized.get(field, [])) + prepared[field]
        constraints = dict(normalized.get("resource_constraints", {}) or {})
        capacities = dict(constraints.get("available_capacity", {}) or {})
        duplicates = sorted(set(capacities) & set(prepared["available_capacity"]))
        if duplicates:
            return _invalid_result([
                "Resource capacity supplied both at top level and in manager reports: "
                + ", ".join(duplicates)
            ], prepared["warnings"])
        capacities.update(prepared["available_capacity"])
        constraints["available_capacity"] = capacities
        normalized["resource_constraints"] = constraints
        report_metadata = prepared["source_reports"]
        report_unknowns = prepared["unknowns"]
        report_warnings = prepared["warnings"]

    validation = validate_input(normalized)
    if not validation["valid"]:
        return _invalid_result(validation["errors"], validation["warnings"])

    mission = normalized["mission"]
    settings = normalized.get("planning_settings", {})
    tasks = []
    source_managers = []
    for manager_plan in normalized.get("manager_plans", []):
        manager_id = manager_plan.get("manager_id")
        if not isinstance(manager_id, str) or not manager_id.strip():
            manager_id = "unspecified"
        source_managers.append(manager_id)
        for task in manager_plan.get("tasks", []):
            item = dict(task)
            item.setdefault("manager_id", manager_id)
            tasks.append(item)

    ranked = prioritize_tasks(tasks, settings.get("priority_weights"))
    scheduling = schedule_tasks(ranked)
    resources = analyze_resources(tasks, normalized.get("resource_constraints", {}))
    progress = monitor_progress(tasks, normalized.get("actual_performance", []))

    assumptions = normalized.get("assumptions", [])
    scenarios = build_scenarios({"mission_id": mission["id"]}, assumptions)
    milestones = [
        {"task_id": t.get("id"), "title": t.get("title"), "due_date": t.get("due_date")}
        for t in tasks
        if t.get("milestone") is True or t.get("due_date")
    ]

    conflicts = list(resources["capacity_conflicts"])
    conflicts.extend(
        {"type": "missing_dependency", **item}
        for item in scheduling["missing_dependencies"]
    )
    if scheduling["cycle_task_ids"]:
        conflicts.append({"type": "dependency_cycle", "task_ids": scheduling["cycle_task_ids"]})

    warnings = list(validation["warnings"]) + report_warnings
    if resources["capacity_coverage"]["missing_resources"]:
        warnings.append(
            "Capacity data is missing for resources: "
            + ", ".join(resources["capacity_coverage"]["missing_resources"])
        )
    unscored_count = sum(1 for task in ranked if task.get("priority_score") is None)
    if unscored_count:
        warnings.append(f"{unscored_count} task(s) have no valid priority score and remain unscored.")
    if not normalized.get("company_goals"):
        warnings.append("Strategic alignment is not assessable without supplied company goals.")

    status = "proposed" if not conflicts and not warnings else "proposed_with_warnings"
    return {
        "contract_version": "1.2",
        "planning_status": status,
        "mission_id": mission["id"],
        "executive_summary": (
            f"Planning proposal for {mission.get('title', mission['id'])}; "
            f"{len(tasks)} tasks received from {len(set(source_managers))} manager source(s)."
        ),
        "planning_context": {
            "requested_horizons": settings.get("horizons", []),
            "timezone": settings.get("timezone", "Asia/Tehran"),
            "as_of_date": settings.get("as_of_date"),
            "source_manager_ids": sorted(set(source_managers)),
        },
        "source_manager_reports": report_metadata,
        "objectives": normalized.get("company_goals", []),
        "prioritized_tasks": ranked,
        "schedule": scheduling["ordered_tasks"],
        "schedule_valid": scheduling["valid_order"],
        "dependencies": {
            "missing": scheduling["missing_dependencies"],
            "cycle_task_ids": scheduling["cycle_task_ids"],
        },
        "resource_analysis": resources,
        "resource_requirements": resources["required_totals"],
        "resource_conflicts": conflicts,
        "milestones": milestones,
        "performance": progress,
        "kpis": normalized.get("kpis", []),
        "risks": normalized.get("risks", []),
        "scenarios": scenarios,
        "assumptions": assumptions,
        "unknowns": [
            "Task durations and calendar start/end dates are not inferred when absent.",
            "Requested horizons are recorded as planning context; calendarized multi-horizon plans are not yet generated.",
            "Resource capacity comparisons are aggregate and do not perform time-phased resource leveling.",
            "Scenario outcomes remain illustrative, not quantitative forecasts.",
            "Evidence references are carried through but are not independently verified.",
        ] + report_unknowns,
        "warnings": warnings,
        "validation": validation,
        "approval_required": True,
        "recommended_decisions": [
            "Review this proposal and approve or revise it through the Coordinator.",
            "Resolve listed warnings and conflicts before assigning execution work.",
        ],
        "safety": {
            "mode": "recommend_only",
            "execution_authorized": False,
            "financial_commitment_authorized": False,
        },
    }
