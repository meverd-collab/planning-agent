"""Resource requirement aggregation and capacity checks."""

from __future__ import annotations
from .conflict_detector import detect_resource_conflicts


def analyze_resources(tasks: list[dict], constraints: dict | None = None) -> dict:
    constraints = constraints or {}
    capacities = constraints.get("available_capacity", {})
    if not isinstance(capacities, dict):
        capacities = {}
    totals: dict[str, float] = {}
    for task in tasks:
        req = task.get("resource_requirements", {})
        if isinstance(req, dict):
            for name, value in req.items():
                if isinstance(value, (int, float)) and value >= 0:
                    totals[name] = totals.get(name, 0.0) + float(value)
    return {"required_totals": totals, "capacity_conflicts": detect_resource_conflicts(tasks, capacities), "capacity_data_complete": bool(capacities)}
