"""Helper for showing transfer progress."""

from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)


def file_progress() -> Progress:
    """Create visual file transfer progress."""
    return Progress(TextColumn("{task.description}"), BarColumn(),
                  TimeRemainingColumn(), TransferSpeedColumn())

def folder_progress() -> Progress:
    """Create visual folder transfer progress."""
    return Progress(TextColumn("{task.description}"), BarColumn(),
                      MofNCompleteColumn())
