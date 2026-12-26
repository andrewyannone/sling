"""Helpers for paths."""

from pathlib import Path


def expand_path(typed_path: str) -> Path:
    """Convert a typed path to an expanded Path object."""
    try:
        return Path(typed_path).expanduser()
    except RuntimeError:
        typed_path_user = typed_path.split("/", maxsplit=1)[0][1:]
        print(f'No user called "{typed_path_user}".')
        print(f"Did you mean {typed_path.replace('~', '~/', 1)}?")
        return Path(typed_path)


def folder_path(typed_path: str) -> Path:
    """Convert a typed path to the correct Path format."""
    if not typed_path:
        typed_path = str(Path.home()) + "/Downloads"
    return expand_path(typed_path)


def safe_name(received_name: str) -> str:
    """Return a file name without any folders attached."""
    return Path(received_name).name


def unique_path(path: Path) -> Path:
    """Return the path, or a numbered version of it, that does not exist yet."""
    original_received_file = path
    duplicate_file = 2
    while path.exists():
        new_stem = f"{original_received_file.stem}({duplicate_file})"
        path = original_received_file.with_stem(new_stem)
        duplicate_file += 1
    return path


def existing_file(file_name: Path) -> Path:
    """Return a file name that exists."""
    while not file_name.is_file():
        file_name = expand_path(input("File does not exist. Enter a new file name. "))
    return file_name


def existing_folder(folder_name: Path) -> Path:
    """Return a folder name that exists."""
    while not folder_name.is_dir():
        folder_name = folder_path(
            input("Folder does not exist. Enter a new folder name. "),
        )
    return folder_name


def contained_path(destination_folder: Path, received_name: str) -> Path:
    """Return the save path, or raise ValueError if it escapes."""
    destination_folder = destination_folder.resolve()
    target = (destination_folder / received_name).resolve()
    if destination_folder not in target.parents:
        msg = "File name points outside the destination."
        raise ValueError(msg)
    return target

def get_files_from_folder(folder: Path) -> list[Path]:
    """Get every file in a folder and its subfolders."""
    return [path for path in folder.rglob("*") if path.is_file()]
