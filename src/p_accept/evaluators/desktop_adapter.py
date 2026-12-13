"""Compatibility exports for early desktop integrations. Use p_accept_desktop directly."""
from p_accept_desktop.evaluators.desktop_adapter import (
    DesktopEvaluator, Pending, read_json, validate, write_json,
)

__all__ = ["DesktopEvaluator", "Pending", "read_json", "validate", "write_json"]
