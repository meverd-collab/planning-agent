import json
from pathlib import Path

from planning_agent.core import build_plan

FIXTURE = Path(__file__).parents[1] / "examples" / "demo_phase4_input.json"


def test_data_analyst_quality_strategy_planning_chain_is_preserved_without_task_invention():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    result = build_plan(payload)

    assert result["validation"]["valid"] is True
    assert result["contract_version"] == "1.2"
    assert result["planning_status"] == "proposed_with_warnings"
    assert result["planning_context"]["source_manager_ids"] == ["data_analyst", "quality_risk", "strategy"]
    assert len(result["source_manager_reports"]) == 3
    assert len(result["prioritized_tasks"]) == 0
    assert len(result["schedule"]) == 0
    assert len(result["risks"]) == 12
    assert len(result["kpis"]) == 4
    assert any("marked partial" in warning for warning in result["warnings"])
    assert any("Strategy planning_handoff.ready=false" in str(item.get("detail", item) if isinstance(item, dict) else item) for item in result["unknowns"])
    assert result["approval_required"] is True
    assert result["safety"]["mode"] == "recommend_only"
    assert result["safety"]["execution_authorized"] is False
    assert result["safety"]["financial_commitment_authorized"] is False


def test_phase4_rejects_duplicate_or_missing_source_envelopes():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    payload["manager_reports"].append(dict(payload["manager_reports"][0]))
    result = build_plan(payload)
    assert result["planning_status"] == "invalid_input"
    assert any("Duplicate manager report_id" in error for error in result["validation"]["errors"])
