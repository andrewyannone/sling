"""Helpers for paths."""
from pathlib import Path


def expand_path(typed_path: str) -> Path:
    """Convert a typed path to an expanded Path object."""
    return Path(typed_path).expanduser()
