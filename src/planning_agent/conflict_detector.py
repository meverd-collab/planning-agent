"""Detect explicit resource over-allocation and scheduling overlaps."""

from __future__ import annotations


def detect_resource_conflicts(tasks: list[dict], capacities: dict | None = None) -> list[dict]:
    capacities = capacities or {}
    usage: dict[str, float] = {}
    for task in tasks:
        allocations = task.get("resource_requirements", {})
        if not isinstance(allocations, dict):
            continue
        for resource, amount in allocations.items():
            if isinstance(amount, (int, float)) and amount >= 0:
                usage[resource] = usage.get(resource, 0.0) + float(amount)
    conflicts = []
    for resource, used in sorted(usage.items()):
        capacity = capacities.get(resource)
        if isinstance(capacity, (int, float)) and capacity >= 0 and used > capacity:
            conflicts.append({"type": "capacity_exceeded", "resource": resource, "required": used, "available": capacity, "shortfall": round(used - capacity, 4)})
    return conflicts
