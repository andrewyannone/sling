"""Helpers for paths."""
from pathlib import Path


def expand_path(typed_path: str) -> Path:
    """Convert a typed path to an expanded Path object."""
    try:
        return Path(typed_path).expanduser()
    except RuntimeError:
        typed_path_user = typed_path.split("/", maxsplit=1)[0][1:]
        print(f'No user called "{typed_path_user}".')
        print(f'Did you mean {typed_path.replace("~","~/",1)}?')
        return Path(typed_path)

def folder_path(typed_path: str) -> Path:
    """Convert a typed path to the correct Path format."""
    if not typed_path:
        typed_path = str(Path.home()) + "/Downloads"
    return expand_path(typed_path)

def safe_name(received_name: str) -> str:
    """Return a file name without any folders attached."""
    return Path(received_name).name
