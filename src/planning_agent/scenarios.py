"""Scenario descriptions based only on supplied assumptions."""

from __future__ import annotations


def build_scenarios(base_plan: dict, assumptions: list[dict] | None = None) -> list[dict]:
    assumptions = assumptions or []
    return [
        {"scenario": "optimistic", "plan_reference": base_plan.get("mission_id"), "assumptions": [a for a in assumptions if a.get("scenario") == "optimistic"], "status": "illustrative_not_forecast"},
        {"scenario": "baseline", "plan_reference": base_plan.get("mission_id"), "assumptions": [a for a in assumptions if a.get("scenario") == "baseline"], "status": "illustrative_not_forecast"},
        {"scenario": "downside", "plan_reference": base_plan.get("mission_id"), "assumptions": [a for a in assumptions if a.get("scenario") == "downside"], "status": "illustrative_not_forecast"},
    ]
