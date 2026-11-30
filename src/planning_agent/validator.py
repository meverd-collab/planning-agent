"""Input validation that reports problems without inventing missing data."""

from __future__ import annotations

from typing import Any
from .models import VALID_HORIZONS, as_list, parse_date


def validate_input(payload: Any) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Input must be a JSON object."], "warnings": []}

    mission = payload.get("mission")
    if not isinstance(mission, dict):
        errors.append("mission must be an object.")
    else:
        if not mission.get("id"):
            errors.append("mission.id is required.")
        if not mission.get("title"):
            errors.append("mission.title is required.")

    for key in ("company_goals", "manager_plans", "actual_performance", "risks"):
        if key in payload and not isinstance(payload[key], list):
            errors.append(f"{key} must be an array.")

    settings = payload.get("planning_settings", {})
    if not isinstance(settings, dict):
        errors.append("planning_settings must be an object.")
        settings = {}
    horizons = settings.get("horizons", sorted(VALID_HORIZONS))
    if not isinstance(horizons, list) or any(h not in VALID_HORIZONS for h in horizons):
        errors.append("planning_settings.horizons contains an unsupported horizon.")

    as_of = settings.get("as_of_date")
    if as_of is not None and parse_date(as_of) is None:
        errors.append("planning_settings.as_of_date must use YYYY-MM-DD.")

    for index, plan in enumerate(as_list(payload.get("manager_plans"))):
        if not isinstance(plan, dict):
            errors.append(f"manager_plans[{index}] must be an object.")
            continue
        if not plan.get("manager_id"):
            warnings.append(f"manager_plans[{index}] has no manager_id.")
        tasks = plan.get("tasks", [])
        if not isinstance(tasks, list):
            errors.append(f"manager_plans[{index}].tasks must be an array.")
            continue
        for task_index, task in enumerate(tasks):
            if not isinstance(task, dict):
                errors.append(f"manager_plans[{index}].tasks[{task_index}] must be an object.")
            elif not task.get("id") or not task.get("title"):
                errors.append(f"manager_plans[{index}].tasks[{task_index}] requires id and title.")

    constraints = payload.get("resource_constraints", {})
    if constraints is not None and not isinstance(constraints, dict):
        errors.append("resource_constraints must be an object.")

    if not as_list(payload.get("manager_plans")):
        warnings.append("No manager plans supplied; task-level scheduling will be empty.")
    return {"valid": not errors, "errors": errors, "warnings": warnings}
