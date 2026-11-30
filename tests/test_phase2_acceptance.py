from planning_agent.core import build_plan
from planning_agent.validator import validate_input
from planning_agent.resource_planner import analyze_resources


def test_invalid_assumption_type_is_rejected_without_crash():
    result = build_plan({
        "mission": {"id": "m1", "title": "Mission"},
        "assumptions": ["not-an-object"],
    })
    assert result["planning_status"] == "invalid_input"
    assert any("assumptions[0]" in error for error in result["validation"]["errors"])


def test_invalid_task_progress_and_date_are_rejected():
    result = validate_input({
        "mission": {"id": "m1", "title": "Mission"},
        "manager_plans": [{"manager_id": "ops", "tasks": [{
            "id": "t1", "title": "Task", "planned_progress": 140,
            "due_date": "2026-02-31",
        }]}],
    })
    assert result["valid"] is False
    assert any("planned_progress" in error for error in result["errors"])
    assert any("due_date" in error for error in result["errors"])


def test_actual_progress_must_be_finite_and_unique():
    result = validate_input({
        "mission": {"id": "m1", "title": "Mission"},
        "actual_performance": [
            {"task_id": "t1", "progress": 20},
            {"task_id": "t1", "progress": float("nan")},
        ],
    })
    assert result["valid"] is False
    assert any("Duplicate actual_performance" in error for error in result["errors"])
    assert any("progress" in error for error in result["errors"])


def test_invalid_timezone_is_rejected():
    result = validate_input({
        "mission": {"id": "m1", "title": "Mission"},
        "planning_settings": {"timezone": "Mars/Olympus"},
    })
    assert result["valid"] is False
    assert any("IANA timezone" in error for error in result["errors"])


def test_missing_resource_capacity_is_reported_as_unknown():
    result = analyze_resources(
        [{"id": "t1", "resource_requirements": {"staff_hours": 3}}],
        {"available_capacity": {}},
    )
    assert result["capacity_coverage"]["complete"] is False
    assert result["capacity_coverage"]["missing_resources"] == ["staff_hours"]
    assert result["time_phased_leveling_performed"] is False


def test_planning_context_is_preserved_and_authority_is_restricted():
    result = build_plan({
        "mission": {"id": "m1", "title": "Mission"},
        "company_goals": [{"id": "g1", "title": "Grow sustainably"}],
        "manager_plans": [{"manager_id": "sales", "tasks": [
            {"id": "t1", "title": "Validate demand", "scores": {"urgency": 4}}
        ]}],
        "planning_settings": {
            "horizons": ["monthly", "weekly"],
            "timezone": "Asia/Tehran",
            "as_of_date": "2026-11-30",
        },
    })
    assert result["planning_context"]["requested_horizons"] == ["monthly", "weekly"]
    assert result["planning_context"]["source_manager_ids"] == ["sales"]
    assert result["approval_required"] is True
    assert result["safety"]["execution_authorized"] is False
    assert result["safety"]["financial_commitment_authorized"] is False



def test_missing_manager_ids_do_not_crash_or_invent_identity():
    result = build_plan({
        "mission": {"id": "m2", "title": "Mission"},
        "company_goals": [{"id": "g1", "title": "Goal"}],
        "manager_plans": [
            {"manager_id": None, "tasks": [{"id": "t1", "title": "Task one"}]},
            {"manager_id": {"unexpected": "object"}, "tasks": [{"id": "t2", "title": "Task two"}]},
        ],
    })
    assert result["planning_status"] == "proposed_with_warnings"
    assert result["planning_context"]["source_manager_ids"] == ["unspecified"]
