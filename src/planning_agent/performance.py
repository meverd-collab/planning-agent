"""Progress monitoring from explicitly reported actuals."""

from __future__ import annotations


def monitor_progress(tasks: list[dict], actuals: list[dict] | None = None) -> dict:
    actuals_by_id = {str(a.get("task_id")): a for a in (actuals or []) if isinstance(a, dict) and a.get("task_id") is not None}
    rows = []
    for task in tasks:
        task_id = str(task.get("id", ""))
        actual = actuals_by_id.get(task_id)
        planned = task.get("planned_progress")
        reported = actual.get("progress") if actual else None
        valid = isinstance(reported, (int, float)) and 0 <= reported <= 100
        rows.append({"task_id": task_id, "planned_progress": planned if isinstance(planned, (int, float)) else None, "actual_progress": reported if valid else None, "variance": round(reported - planned, 2) if valid and isinstance(planned, (int, float)) else None, "evidence_reference": actual.get("evidence_reference") if actual else None, "status": "reported" if valid else "unknown"})
    return {"items": rows, "reported_count": sum(1 for r in rows if r["status"] == "reported"), "unknown_count": sum(1 for r in rows if r["status"] == "unknown")}
