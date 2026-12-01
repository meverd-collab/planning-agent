import json
import sys
from pathlib import Path

report_path = Path(sys.argv[1])
report = json.loads(report_path.read_text(encoding="utf-8"))
expected = ["data_analyst", "quality_risk", "strategy"]
assert report.get("contract_version") == "1.2", "Unexpected planning contract version"
assert report.get("validation", {}).get("valid") is True, "Planning input validation failed"
assert report.get("planning_context", {}).get("source_manager_ids") == expected, "Missing or reordered upstream managers"
assert len(report.get("source_manager_reports", [])) == 3, "Expected three upstream report envelopes"
assert len(report.get("prioritized_tasks", [])) == 0, "Planner invented tasks despite Strategy handoff being not ready"
assert len(report.get("schedule", [])) == 0, "Planner generated a schedule without approved initiatives"
assert len(report.get("risks", [])) == 12, "Upstream risk findings were not fully preserved"
assert len(report.get("kpis", [])) == 4, "Upstream KPI summaries were not fully preserved"
unknown_text = " ".join(str(item.get("detail", item) if isinstance(item, dict) else item) for item in report.get("unknowns", []))
assert "Strategy planning_handoff.ready=false" in unknown_text, "Strategy handoff readiness was not preserved"
assert report.get("approval_required") is True, "Coordinator approval must remain required"
safety = report.get("safety", {})
assert safety.get("mode") == "recommend_only"
assert safety.get("execution_authorized") is False
assert safety.get("financial_commitment_authorized") is False
print(json.dumps({"phase4_validation":"passed","source_managers":expected,"tasks_generated":0,"risks_preserved":12,"kpis_preserved":4,"execution_authorized":False,"financial_commitment_authorized":False},indent=2))
