from planning_agent.core import build_plan
from planning_agent.scheduler import schedule_tasks
from planning_agent.prioritizer import prioritize_tasks


def sample():
    return {
        "mission": {"id": "M-1", "title": "Test mission"},
        "company_goals": [],
        "manager_plans": [{"manager_id": "sales", "tasks": [
            {"id": "b", "title": "Second", "depends_on": ["a"], "scores": {"urgency": 4}},
            {"id": "a", "title": "First", "scores": {"urgency": 3}},
        ]}],
        "resource_constraints": {"available_capacity": {"staff_hours": 8}},
        "actual_performance": [{"task_id": "a", "progress": 50, "evidence_reference": "report-1"}],
        "planning_settings": {"horizons": ["monthly", "weekly"], "as_of_date": "2026-11-30"},
    }


def test_build_plan_is_advisory_and_deterministic():
    payload = sample()
    first = build_plan(payload)
    second = build_plan(payload)
    assert first == second
    assert first["planning_status"] == "proposed_with_warnings"
    assert first["safety"]["execution_authorized"] is False
    assert first["safety"]["financial_commitment_authorized"] is False


def test_dependency_order():
    result = schedule_tasks([{"id": "b", "depends_on": ["a"]}, {"id": "a"}])
    assert [x["id"] for x in result["ordered_tasks"]] == ["a", "b"]
    assert result["valid_order"] is True


def test_dependency_cycle_detected():
    result = schedule_tasks([{"id": "a", "depends_on": ["b"]}, {"id": "b", "depends_on": ["a"]}])
    assert result["cycle_task_ids"] == ["a", "b"]


def test_missing_dependency_detected():
    result = schedule_tasks([{"id": "a", "depends_on": ["missing"]}])
    assert result["missing_dependencies"] == [{"task_id": "a", "missing_dependency": "missing"}]


def test_priority_order_is_stable():
    ranked = prioritize_tasks([
        {"id": "z", "scores": {"urgency": 5}},
        {"id": "a", "scores": {"urgency": 5}},
    ])
    assert [x["id"] for x in ranked] == ["a", "z"]


def test_invalid_input_never_creates_plan():
    result = build_plan({"mission": {"title": "Missing id"}})
    assert result["planning_status"] == "invalid_input"
    assert result["safety"]["execution_authorized"] is False
