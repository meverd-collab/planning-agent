"""Versioned adapter for structured reports from company manager agents.

This module accepts report objects supplied by the caller. It does not connect to
GitHub repositories, call other agents, or verify evidence references.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

SUPPORTED_REPORT_VERSION = "1.0"
VALID_DATA_STATUSES = {"complete", "partial", "insufficient_data"}


def _non_empty_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _aware_datetime(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False


def prepare_manager_reports(reports: Any) -> dict:
    """Validate report envelopes and combine their supported business sections."""
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(reports, list):
        return {
            "valid": False, "errors": ["manager_reports must be an array."],
            "warnings": [], "manager_plans": [], "risks": [], "assumptions": [],
            "kpis": [], "actual_performance": [], "available_capacity": {},
            "source_reports": [], "unknowns": [],
        }

    manager_plans: list[dict] = []
    risks: list[dict] = []
    assumptions: list[dict] = []
    kpis: list[dict] = []
    actuals: list[dict] = []
    capacities: dict[str, float] = {}
    source_reports: list[dict] = []
    unknowns: list[dict] = []
    seen_report_ids: set[str] = set()
    seen_manager_reports: set[tuple[str, str]] = set()

    for index, report in enumerate(reports):
        prefix = f"manager_reports[{index}]"
        if not isinstance(report, dict):
            errors.append(f"{prefix} must be an object.")
            continue

        report_id = report.get("report_id")
        manager_id = report.get("manager_id")
        if not _non_empty_text(report_id):
            errors.append(f"{prefix}.report_id must be non-empty text.")
        elif report_id in seen_report_ids:
            errors.append(f"Duplicate manager report_id: {report_id}.")
        else:
            seen_report_ids.add(report_id)

        if not _non_empty_text(manager_id):
            errors.append(f"{prefix}.manager_id must be non-empty text.")
        if report.get("schema_version") != SUPPORTED_REPORT_VERSION:
            errors.append(
                f"{prefix}.schema_version must equal {SUPPORTED_REPORT_VERSION}."
            )
        if not _aware_datetime(report.get("generated_at")):
            errors.append(f"{prefix}.generated_at must be an ISO-8601 datetime with timezone.")
        status = report.get("data_status")
        if not isinstance(status, str) or status not in VALID_DATA_STATUSES:
            errors.append(f"{prefix}.data_status must be complete, partial, or insufficient_data.")

        key = (manager_id, report_id) if _non_empty_text(manager_id) and _non_empty_text(report_id) else None
        if key and key in seen_manager_reports:
            errors.append(f"Duplicate report for manager/report pair: {manager_id}/{report_id}.")
        if key:
            seen_manager_reports.add(key)

        tasks = report.get("tasks", [])
        if not isinstance(tasks, list):
            errors.append(f"{prefix}.tasks must be an array.")
            tasks = []
        if _non_empty_text(manager_id):
            manager_plans.append({"manager_id": manager_id, "tasks": tasks})

        for field, destination in (
            ("risks", risks), ("assumptions", assumptions), ("kpis", kpis),
            ("actual_performance", actuals),
        ):
            values = report.get(field, [])
            if not isinstance(values, list):
                errors.append(f"{prefix}.{field} must be an array.")
            else:
                for item_index, value in enumerate(values):
                    if not isinstance(value, dict):
                        errors.append(f"{prefix}.{field}[{item_index}] must be an object.")
                        continue
                    if isinstance(value, dict):
                        destination.append({**value, "source_manager_id": manager_id})
                    else:
                        destination.append(value)

        report_capacities = report.get("available_capacity", {})
        if not isinstance(report_capacities, dict):
            errors.append(f"{prefix}.available_capacity must be an object.")
        else:
            for resource, amount in report_capacities.items():
                if not _non_empty_text(resource):
                    errors.append(f"{prefix}.available_capacity keys must be non-empty strings.")
                    continue
                if resource in capacities:
                    errors.append(
                        f"Resource capacity '{resource}' is supplied by more than one manager report; "
                        "provide one authoritative capacity value."
                    )
                else:
                    capacities[resource] = amount

        report_unknowns = report.get("unknowns", [])
        if not isinstance(report_unknowns, list):
            errors.append(f"{prefix}.unknowns must be an array.")
        else:
            for item in report_unknowns:
                unknowns.append({
                    "source_manager_id": manager_id,
                    "report_id": report_id,
                    "detail": item,
                })

        refs = report.get("evidence_references", [])
        if not isinstance(refs, list) or any(not _non_empty_text(ref) for ref in refs):
            errors.append(f"{prefix}.evidence_references must be an array of non-empty strings.")
            refs = []

        if status == "partial":
            warnings.append(f"Manager report {report_id} from {manager_id} is marked partial.")
        elif status == "insufficient_data":
            warnings.append(f"Manager report {report_id} from {manager_id} is marked insufficient_data; missing values remain unknown.")
        source_reports.append({
            "report_id": report_id,
            "manager_id": manager_id,
            "schema_version": report.get("schema_version"),
            "generated_at": report.get("generated_at"),
            "data_status": status,
            "evidence_references": refs,
        })

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "manager_plans": manager_plans,
        "risks": risks,
        "assumptions": assumptions,
        "kpis": kpis,
        "actual_performance": actuals,
        "available_capacity": capacities,
        "source_reports": source_reports,
        "unknowns": unknowns,
    }
