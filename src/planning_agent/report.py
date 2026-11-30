"""Human-readable Markdown rendering for planning proposals."""

from __future__ import annotations


def render_markdown(plan: dict) -> str:
    lines = [f"# Planning proposal: {plan.get('mission_id', 'unknown')}", "", f"**Status:** {plan.get('planning_status', 'unknown')}", "", plan.get("executive_summary", ""), "", "## Prioritized tasks"]
    for task in plan.get("prioritized_tasks", []):
        score = task.get("priority_score")
        score_text = f" — score {score}" if score is not None else " — unscored"
        lines.append(f"- **{task.get('title', task.get('id', 'Untitled'))}** ({task.get('id', 'no-id')}){score_text}")
    lines.extend(["", "## Conflicts and warnings"])
    for conflict in plan.get("resource_conflicts", []):
        lines.append(f"- {conflict.get('type', 'warning')}: {conflict}")
    if not plan.get("resource_conflicts"):
        lines.append("- No conflicts detected from supplied data.")
    lines.extend(["", "## Authority", "This is an advisory proposal. Coordinator approval is required; no task or financial commitment is authorized."])
    return "\n".join(lines) + "\n"
