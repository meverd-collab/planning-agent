"""Explainable, configurable task ranking."""

from __future__ import annotations
import math

DEFAULT_WEIGHTS = {
    "strategic_alignment": 0.25,
    "economic_value": 0.20,
    "urgency": 0.15,
    "readiness": 0.15,
    "risk_manageability": 0.10,
    "resource_fit": 0.15,
}


def prioritize_tasks(tasks: list[dict], weights: dict | None = None) -> list[dict]:
    weights = DEFAULT_WEIGHTS if weights is None else weights
    if not isinstance(weights, dict) or not weights:
        raise ValueError("Priority weights must be a non-empty object.")
    normalized = {}
    for key, value in weights.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"Priority weight for {key} must be a finite non-negative number.")
        normalized[str(key)] = float(value)
    if sum(normalized.values()) <= 0:
        raise ValueError("At least one positive prioritization weight is required.")

    ranked = []
    for task in tasks:
        scores = task.get("scores", {}) if isinstance(task.get("scores", {}), dict) else {}
        available = {k: float(scores[k]) for k in normalized if isinstance(scores.get(k), (int, float)) and not isinstance(scores.get(k), bool) and math.isfinite(scores[k]) and 0 <= scores[k] <= 5 and normalized[k] > 0}
        denominator = sum(normalized[k] for k in available)
        score = sum(available[k] * normalized[k] for k in available) / denominator if denominator else None
        item = dict(task)
        item["priority_score"] = round(score, 4) if score is not None else None
        item["priority_explanation"] = "Weighted mean of supplied valid 0–5 criteria; missing criteria excluded." if score is not None else "Not scored: no valid positively weighted criterion scores supplied."
        ranked.append(item)
    return sorted(ranked, key=lambda x: (x["priority_score"] is None, -(x["priority_score"] or 0), str(x.get("id", ""))))
