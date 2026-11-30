"""Detect aggregate resource-capacity overruns without implying time overlap."""
from __future__ import annotations

import math


def detect_resource_conflicts(tasks: list[dict], capacities: dict | None = None) -> list[dict]:
    capacities = capacities or {}
    usage: dict[str, float] = {}
    for task in tasks:
        allocations = task.get("resource_requirements", {})
        if not isinstance(allocations, dict):
            continue
        for resource, amount in allocations.items():
            if (
                isinstance(amount, (int, float))
                and not isinstance(amount, bool)
                and math.isfinite(amount)
                and amount >= 0
            ):
                usage[resource] = usage.get(resource, 0.0) + float(amount)

    conflicts = []
    for resource, used in sorted(usage.items()):
        capacity = capacities.get(resource)
        if (
            isinstance(capacity, (int, float))
            and not isinstance(capacity, bool)
            and math.isfinite(capacity)
            and capacity >= 0
            and used > capacity
        ):
            conflicts.append({
                "type": "aggregate_capacity_exceeded",
                "resource": resource,
                "required": used,
                "available": float(capacity),
                "shortfall": round(used - capacity, 4),
                "interpretation": "aggregate comparison; not proof of simultaneous overload",
            })
    return conflicts
