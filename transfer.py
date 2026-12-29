"""Helpers for transferring folders and files."""

FILE_MARKER = b"F"
FOLDER_MARKER = b"D"
FOLDER_END = b"E"

def parse_file_size(raw_size: bytes) -> int:
    """Convert raw file size bytes to an integer.

    Raises:
        ValueError: If file_size is not a number or is negative.

    """
    file_size = int(raw_size.decode("utf-8").strip())
    if file_size < 0:
        raise ValueError
    return file_size
