from planning_agent.core import build_plan
from planning_agent.manager_report_adapter import prepare_manager_reports


def report(manager_id, report_id, task_id, title, *, tasks_extra=None, **extra):
    tasks = [{"id": task_id, "title": title, "scores": {"urgency": 3}}]
    if tasks_extra:
        tasks.extend(tasks_extra)
    return {
        "schema_version": "1.0",
        "report_id": report_id,
        "manager_id": manager_id,
        "generated_at": "2026-11-30T10:00:00+03:30",
        "data_status": "complete",
        "tasks": tasks,
        **extra,
    }


def five_manager_reports():
    return [
        report("finance", "fin-001", "fin-cash", "Prepare cash-flow limits",
               tasks_extra=[{"id": "fin-budget", "title": "Reserve pilot budget", "resource_requirements": {"cash_budget_toman": 12000000}}],
               available_capacity={"cash_budget_toman": 20000000},
               kpis=[{"id": "cash-cycle", "name": "Cash conversion cycle"}]),
        report("sales", "sales-001", "sales-validate", "Validate customer demand"),
        report("marketing", "mkt-001", "mkt-campaign", "Prepare low-cost test campaign",
               risks=[{"id": "mkt-risk", "title": "Low campaign response"}]),
        report("procurement", "proc-001", "proc-supplier", "Validate supplier quotations"),
        report("operations", "ops-001", "ops-process", "Prepare order fulfilment process",
               actual_performance=[{"task_id": "ops-process", "progress": 10,
                                    "evidence_reference": "ops-weekly-report-01"}]),
    ]


def test_five_manager_reports_are_combined_into_one_planning_proposal():
    result = build_plan({
        "mission": {"id": "company-q4", "title": "Validate a low-risk commercial pilot"},
        "company_goals": [{"id": "goal-1", "title": "Validate demand before inventory purchase"}],
        "manager_reports": five_manager_reports(),
    })

    assert result["contract_version"] == "1.2"
    assert result["planning_status"] in {"proposed", "proposed_with_warnings"}
    assert set(result["planning_context"]["source_manager_ids"]) == {
        "finance", "sales", "marketing", "procurement", "operations"
    }
    assert len(result["source_manager_reports"]) == 5
    assert len(result["prioritized_tasks"]) == 6
    assert result["resource_requirements"]["cash_budget_toman"] == 12000000
    assert "cash_budget_toman" in result["resource_analysis"]["capacity_coverage"]["covered_resources"]
    assert result["risks"][0]["source_manager_id"] == "marketing"
    assert result["kpis"][0]["source_manager_id"] == "finance"
    assert result["performance"]
    assert result["approval_required"] is True
    assert result["safety"]["execution_authorized"] is False
    assert result["safety"]["financial_commitment_authorized"] is False


def test_manager_report_schema_and_timezone_are_mandatory():
    bad = report("sales", "bad-001", "task-1", "Task")
    bad["generated_at"] = "2026-11-30T10:00:00"
    bad["schema_version"] = "99"
    result = prepare_manager_reports([bad])
    assert result["valid"] is False
    assert any("schema_version" in error for error in result["errors"])
    assert any("timezone" in error for error in result["errors"])


def test_unhashable_data_status_is_rejected_without_exception():
    bad = report("sales", "bad-002", "task-2", "Task")
    bad["data_status"] = []
    result = prepare_manager_reports([bad])
    assert result["valid"] is False
    assert any("data_status" in error for error in result["errors"])


def test_duplicate_capacity_authority_is_rejected():
    reports = [
        report("finance", "fin-002", "t-fin", "Finance task",
               available_capacity={"staff_hours": 20}),
        report("operations", "ops-002", "t-ops", "Operations task",
               available_capacity={"staff_hours": 12}),
    ]
    result = prepare_manager_reports(reports)
    assert result["valid"] is False
    assert any("more than one manager report" in error for error in result["errors"])


def test_top_level_and_report_capacity_collision_is_rejected():
    result = build_plan({
        "mission": {"id": "m", "title": "Mission"},
        "manager_reports": [
            report("finance", "fin-003", "t-fin", "Finance task",
                   available_capacity={"staff_hours": 20})
        ],
        "resource_constraints": {"available_capacity": {"staff_hours": 10}},
    })
    assert result["planning_status"] == "invalid_input"
    assert any("both at top level" in error for error in result["validation"]["errors"])


def test_partial_report_is_preserved_and_warned():
    partial = report("marketing", "mkt-partial", "t-mkt", "Test message")
    partial["data_status"] = "partial"
    result = build_plan({
        "mission": {"id": "m", "title": "Mission"},
        "company_goals": [{"id": "g", "title": "Goal"}],
        "manager_reports": [partial],
    })
    assert result["planning_status"] == "proposed_with_warnings"
    assert any("marked partial" in warning for warning in result["warnings"])


def test_insufficient_data_report_is_retained_and_warned_without_imputation():
    report_data = report("data_analyst", "da-insufficient", "t-da", "Request missing inputs")
    report_data["data_status"] = "insufficient_data"
    result = prepare_manager_reports([report_data])
    assert result["valid"] is True
    assert result["source_reports"][0]["data_status"] == "insufficient_data"
    assert any("insufficient_data" in warning for warning in result["warnings"])
