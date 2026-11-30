"""Explainable, configurable task ranking."""

from __future__ import annotations

DEFAULT_WEIGHTS = {
    "strategic_alignment": 0.25,
    "economic_value": 0.20,
    "urgency": 0.15,
    "readiness": 0.15,
    "risk_manageability": 0.10,
    "resource_fit": 0.15,
}


def prioritize_tasks(tasks: list[dict], weights: dict | None = None) -> list[dict]:
    weights = weights or DEFAULT_WEIGHTS
    total_weight = sum(float(v) for v in weights.values())
    if total_weight <= 0:
        raise ValueError("At least one positive prioritization weight is required.")
    ranked = []
    for task in tasks:
        scores = task.get("scores", {}) if isinstance(task.get("scores", {}), dict) else {}
        available = {k: float(scores[k]) for k in weights if isinstance(scores.get(k), (int, float)) and 0 <= scores[k] <= 5}
        denominator = sum(float(weights[k]) for k in available)
        score = (sum(available[k] * float(weights[k]) for k in available) / denominator) if denominator else None
        item = dict(task)
        item["priority_score"] = round(score, 4) if score is not None else None
        item["priority_explanation"] = "Weighted mean of supplied 0–5 criteria; missing criteria excluded." if score is not None else "Not scored: no valid criterion scores supplied."
        ranked.append(item)
    return sorted(ranked, key=lambda x: (x["priority_score"] is None, -(x["priority_score"] or 0), str(x.get("id", ""))))
