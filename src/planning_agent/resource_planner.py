"""Resource requirement aggregation with explicit coverage and time-window caveats."""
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
                if isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0:
                    totals[name] = totals.get(name, 0.0) + float(value)

    missing_capacity = sorted(set(totals) - set(capacities))
    covered_capacity = sorted(set(totals) & set(capacities))
    conflicts = detect_resource_conflicts(tasks, capacities)
    return {
        "required_totals": totals,
        "capacity_conflicts": conflicts,
        "capacity_coverage": {
            "covered_resources": covered_capacity,
            "missing_resources": missing_capacity,
            "complete": bool(totals) and not missing_capacity,
        },
        "capacity_data_complete": bool(totals) and not missing_capacity,
        "comparison_basis": "aggregate planning window supplied by caller",
        "time_phased_leveling_performed": False,
        "interpretation_note": (
            "Capacity comparisons are aggregate only. They do not prove simultaneous "
            "over-allocation unless task requirements and available capacity refer to "
            "the same resource units and planning window. No calendar-based resource "
            "leveling is performed."
        ),
    }
