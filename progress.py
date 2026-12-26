"""Helper for showing transfer progress."""

from rich.progress import (
    BarColumn,
    Progress,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)


def transfer_progress() -> Progress:
    """Create visual transfer progress."""
    return Progress(TextColumn("{task.description}"), BarColumn(),
                  TimeRemainingColumn(), TransferSpeedColumn())
