"""Only file-based evaluation is allowed in the desktop workflow."""
from .base import CheckpointStore


def create_evaluator(spec):
    raise RuntimeError("Missing desktop task queue. Run desktop.py from the project root.")
