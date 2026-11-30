from planning_agent.performance import monitor_progress
from planning_agent.resource_planner import analyze_resources
from planning_agent.scenarios import build_scenarios
from planning_agent.report import render_markdown
from planning_agent.validator import validate_input


def test_resource_capacity_conflict():
    result = analyze_resources(
        [{"id": "a", "resource_requirements": {"hours": 6}}, {"id": "b", "resource_requirements": {"hours": 5}}],
        {"available_capacity": {"hours": 10}},
    )
    assert result["capacity_conflicts"][0]["shortfall"] == 1


def test_progress_unknown_without_report():
    result = monitor_progress([{"id": "a", "planned_progress": 50}], [])
    assert result["items"][0]["status"] == "unknown"
    assert result["items"][0]["actual_progress"] is None


def test_progress_uses_reported_evidence_reference():
    result = monitor_progress([{"id": "a", "planned_progress": 40}], [{"task_id": "a", "progress": 60, "evidence_reference": "r-1"}])
    assert result["items"][0]["variance"] == 20
    assert result["items"][0]["evidence_reference"] == "r-1"


def test_scenarios_do_not_claim_forecast():
    scenarios = build_scenarios({"mission_id": "m1"}, [])
    assert [s["scenario"] for s in scenarios] == ["optimistic", "baseline", "downside"]
    assert all(s["status"] == "illustrative_not_forecast" for s in scenarios)


def test_markdown_report_states_authority_boundary():
    report = render_markdown({"mission_id": "m1", "planning_status": "proposed", "prioritized_tasks": [], "resource_conflicts": []})
    assert "Coordinator approval is required" in report


def test_validator_rejects_bad_horizon():
    result = validate_input({"mission": {"id": "m1", "title": "x"}, "planning_settings": {"horizons": ["hourly"]}})
    assert result["valid"] is False


def test_validator_rejects_duplicate_task_ids():
    payload = {"mission": {"id": "m1", "title": "x"}, "manager_plans": [{"manager_id": "a", "tasks": [{"id": "same", "title": "one"}]}, {"manager_id": "b", "tasks": [{"id": "same", "title": "two"}]}]}
    result = validate_input(payload)
    assert result["valid"] is False
    assert any("Duplicate task id" in error for error in result["errors"])


def test_validator_rejects_invalid_priority_weights():
    payload = {"mission": {"id": "m1", "title": "x"}, "planning_settings": {"priority_weights": {"urgency": -1}}}
    result = validate_input(payload)
    assert result["valid"] is False
