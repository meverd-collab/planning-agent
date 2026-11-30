"""Public planning orchestration entry point."""

from __future__ import annotations
from .validator import validate_input
from .prioritizer import prioritize_tasks
from .scheduler import schedule_tasks
from .resource_planner import analyze_resources
from .performance import monitor_progress
from .scenarios import build_scenarios


def build_plan(payload: dict) -> dict:
    validation = validate_input(payload)
    if not validation["valid"]:
        return {"planning_status": "invalid_input", "validation": validation, "approval_required": True, "safety": {"mode": "recommend_only", "execution_authorized": False, "financial_commitment_authorized": False}}

    mission = payload["mission"]
    tasks = []
    for manager_plan in payload.get("manager_plans", []):
        manager_id = manager_plan.get("manager_id", "unspecified")
        for task in manager_plan.get("tasks", []):
            item = dict(task)
            item.setdefault("manager_id", manager_id)
            tasks.append(item)

    ranked = prioritize_tasks(tasks, payload.get("planning_settings", {}).get("priority_weights"))
    scheduling = schedule_tasks(ranked)
    resources = analyze_resources(tasks, payload.get("resource_constraints", {}))
    progress = monitor_progress(tasks, payload.get("actual_performance", []))

    assumptions = payload.get("assumptions", [])
    base = {"mission_id": mission["id"]}
    scenarios = build_scenarios(base, assumptions if isinstance(assumptions, list) else [])
    milestones = [{"task_id": t.get("id"), "title": t.get("title"), "due_date": t.get("due_date")} for t in tasks if t.get("milestone") is True or t.get("due_date")]
    conflicts = resources["capacity_conflicts"]
    if scheduling["missing_dependencies"]:
        conflicts.extend({"type": "missing_dependency", **item} for item in scheduling["missing_dependencies"])
    if scheduling["cycle_task_ids"]:
        conflicts.append({"type": "dependency_cycle", "task_ids": scheduling["cycle_task_ids"]})

    status = "proposed" if not conflicts else "proposed_with_warnings"
    return {
        "planning_status": status,
        "mission_id": mission["id"],
        "executive_summary": f"Planning proposal for {mission.get('title', mission['id'])}; {len(tasks)} tasks received.",
        "objectives": payload.get("company_goals", []),
        "prioritized_tasks": ranked,
        "schedule": scheduling["ordered_tasks"],
        "schedule_valid": scheduling["valid_order"],
        "dependencies": {"missing": scheduling["missing_dependencies"], "cycle_task_ids": scheduling["cycle_task_ids"]},
        "resource_analysis": resources,
        "resource_requirements": resources["required_totals"],
        "resource_conflicts": conflicts,
        "milestones": milestones,
        "performance": progress,
        "kpis": payload.get("kpis", []),
        "risks": payload.get("risks", []),
        "scenarios": scenarios,
        "assumptions": assumptions if isinstance(assumptions, list) else [],
        "unknowns": ["Task durations and calendar dates are not inferred when absent.", "Scenario outcomes remain illustrative until quantified assumptions are supplied."],
        "validation": validation,
        "approval_required": True,
        "recommended_decisions": ["Review this proposal and approve or revise it through the Coordinator."],
        "safety": {"mode": "recommend_only", "execution_authorized": False, "financial_commitment_authorized": False},
    }
