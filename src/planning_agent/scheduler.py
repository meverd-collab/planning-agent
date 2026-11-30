"""Dependency-aware deterministic topological ordering."""

from __future__ import annotations


def schedule_tasks(tasks: list[dict]) -> dict:
    by_id = {str(t["id"]): t for t in tasks if isinstance(t, dict) and t.get("id") is not None}
    indegree = {key: 0 for key in by_id}
    children = {key: [] for key in by_id}
    missing = []
    for key, task in by_id.items():
        deps = task.get("depends_on", [])
        if not isinstance(deps, list):
            deps = []
        for dep in sorted({str(d) for d in deps}):
            if dep not in by_id:
                missing.append({"task_id": key, "missing_dependency": dep})
            else:
                indegree[key] += 1
                children[dep].append(key)
    ready = sorted(k for k, degree in indegree.items() if degree == 0)
    ordered = []
    while ready:
        current = ready.pop(0)
        ordered.append(by_id[current])
        for child in sorted(children[current]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()
    cyclic = sorted(k for k, degree in indegree.items() if degree > 0)
    return {"ordered_tasks": ordered, "missing_dependencies": missing, "cycle_task_ids": cyclic, "valid_order": not missing and not cyclic}
