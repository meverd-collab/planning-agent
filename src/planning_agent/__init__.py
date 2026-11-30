"""Deterministic recommend-only planning engine."""

from .core import build_plan
from .manager_report_adapter import prepare_manager_reports

__all__ = ["build_plan", "prepare_manager_reports"]
