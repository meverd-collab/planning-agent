"""Strict input validation for planning proposals.

Validation is intentionally conservative: malformed data is rejected and absent
business facts remain unknown rather than being inferred.
"""
from __future__ import annotations

import math
from datetime import date
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .models import VALID_HORIZONS


def _non_empty_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _finite_non_negative(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
        and value >= 0
    )


def _valid_iso_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def validate_input(payload: Any) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Input must be a JSON object."], "warnings": []}

    mission = payload.get("mission")
    if not isinstance(mission, dict):
        errors.append("mission must be an object.")
    else:
        if not _non_empty_text(mission.get("id")):
            errors.append("mission.id must be a non-empty string.")
        if not _non_empty_text(mission.get("title")):
            errors.append("mission.title must be a non-empty string.")

    array_fields = ("company_goals", "manager_plans", "actual_performance", "risks", "assumptions", "kpis")
    for key in array_fields:
        if key in payload and not isinstance(payload[key], list):
            errors.append(f"{key} must be an array.")

    settings = payload.get("planning_settings", {})
    if not isinstance(settings, dict):
        errors.append("planning_settings must be an object.")
        settings = {}

    horizons = settings.get("horizons", sorted(VALID_HORIZONS))
    if (
        not isinstance(horizons, list)
        or not horizons
        or any(not isinstance(h, str) or h not in VALID_HORIZONS for h in horizons)
    ):
        errors.append("planning_settings.horizons must be a non-empty array of supported horizons.")
    elif len(set(horizons)) != len(horizons):
        errors.append("planning_settings.horizons must not contain duplicates.")

    timezone = settings.get("timezone", "Asia/Tehran")
    if not _non_empty_text(timezone):
        errors.append("planning_settings.timezone must be a non-empty IANA timezone.")
    else:
        try:
            ZoneInfo(timezone)
        except (ZoneInfoNotFoundError, ValueError):
            errors.append("planning_settings.timezone must be a valid IANA timezone.")

    as_of = settings.get("as_of_date")
    if as_of is not None and not _valid_iso_date(as_of):
        errors.append("planning_settings.as_of_date must be a valid YYYY-MM-DD date.")

    weights = settings.get("priority_weights")
    if weights is not None:
        if not isinstance(weights, dict) or not weights:
            errors.append("planning_settings.priority_weights must be a non-empty object.")
        elif any(not _finite_non_negative(v) for v in weights.values()) or sum(weights.values()) <= 0:
            errors.append("priority_weights must contain finite non-negative numbers with a positive total.")

    manager_plans = payload.get("manager_plans", [])
    if not isinstance(manager_plans, list):
        manager_plans = []
    seen_task_ids: set[str] = set()
    for index, plan in enumerate(manager_plans):
        if not isinstance(plan, dict):
            errors.append(f"manager_plans[{index}] must be an object.")
            continue
        if not _non_empty_text(plan.get("manager_id")):
            warnings.append(f"manager_plans[{index}] has no non-empty manager_id.")
        tasks = plan.get("tasks", [])
        if not isinstance(tasks, list):
            errors.append(f"manager_plans[{index}].tasks must be an array.")
            continue
        for task_index, task in enumerate(tasks):
            prefix = f"manager_plans[{index}].tasks[{task_index}]"
            if not isinstance(task, dict):
                errors.append(f"{prefix} must be an object.")
                continue
            if not _non_empty_text(task.get("id")) or not _non_empty_text(task.get("title")):
                errors.append(f"{prefix} requires non-empty string id and title.")
                continue
            task_id = str(task["id"])
            if task_id in seen_task_ids:
                errors.append(f"Duplicate task id: {task_id}.")
            seen_task_ids.add(task_id)

            deps = task.get("depends_on", [])
            if not isinstance(deps, list) or any(not _non_empty_text(dep) for dep in deps):
                errors.append(f"Task {task_id} depends_on must be an array of non-empty task IDs.")
            elif len({str(dep) for dep in deps}) != len(deps):
                warnings.append(f"Task {task_id} contains duplicate dependency IDs.")

            scores = task.get("scores", {})
            if not isinstance(scores, dict):
                errors.append(f"Task {task_id} scores must be an object.")
            else:
                for criterion, score in scores.items():
                    if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 5:
                        errors.append(f"Task {task_id} score {criterion} must be a finite number from 0 to 5.")

            requirements = task.get("resource_requirements", {})
            if not isinstance(requirements, dict):
                errors.append(f"Task {task_id} resource_requirements must be an object.")
            elif any(not _finite_non_negative(v) for v in requirements.values()):
                errors.append(f"Task {task_id} resource requirements must be finite non-negative numbers.")

            if "planned_progress" in task:
                progress = task["planned_progress"]
                if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 100:
                    errors.append(f"Task {task_id} planned_progress must be a finite number from 0 to 100.")
            if "due_date" in task and task["due_date"] is not None and not _valid_iso_date(task["due_date"]):
                errors.append(f"Task {task_id} due_date must be a valid YYYY-MM-DD date.")
            if "milestone" in task and not isinstance(task["milestone"], bool):
                errors.append(f"Task {task_id} milestone must be boolean.")

    actuals = payload.get("actual_performance", [])
    if isinstance(actuals, list):
        seen_actuals: set[str] = set()
        for index, actual in enumerate(actuals):
            if not isinstance(actual, dict):
                errors.append(f"actual_performance[{index}] must be an object.")
                continue
            task_id = actual.get("task_id")
            progress = actual.get("progress")
            if not _non_empty_text(task_id):
                errors.append(f"actual_performance[{index}].task_id must be a non-empty string.")
            else:
                if task_id in seen_actuals:
                    errors.append(f"Duplicate actual_performance record for task_id {task_id}.")
                seen_actuals.add(task_id)
            if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 100:
                errors.append(f"actual_performance[{index}].progress must be a finite number from 0 to 100.")
            evidence = actual.get("evidence_reference")
            if evidence is not None and not _non_empty_text(evidence):
                errors.append(f"actual_performance[{index}].evidence_reference must be non-empty text when supplied.")

    assumptions = payload.get("assumptions", [])
    if isinstance(assumptions, list):
        for index, assumption in enumerate(assumptions):
            if not isinstance(assumption, dict):
                errors.append(f"assumptions[{index}] must be an object.")
                continue
            scenario = assumption.get("scenario")
            if scenario is not None and (not isinstance(scenario, str) or scenario not in {"optimistic", "baseline", "downside"}):
                errors.append(f"assumptions[{index}].scenario must be optimistic, baseline, or downside.")

    constraints = payload.get("resource_constraints", {})
    if constraints is not None and not isinstance(constraints, dict):
        errors.append("resource_constraints must be an object.")
    elif isinstance(constraints, dict):
        capacities = constraints.get("available_capacity", {})
        if not isinstance(capacities, dict):
            errors.append("resource_constraints.available_capacity must be an object.")
        elif any(not _finite_non_negative(v) for v in capacities.values()):
            errors.append("Available capacities must be finite non-negative numbers.")

    if not manager_plans:
        warnings.append("No manager plans supplied; task-level scheduling will be empty.")
    if not payload.get("company_goals"):
        warnings.append("No company goals supplied; strategic alignment cannot be verified from this input.")
    return {"valid": not errors, "errors": errors, "warnings": warnings}
