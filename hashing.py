"""Helpers for calculating file sizes and SHA-256 digests."""
import hashlib
from typing import BinaryIO


def file_size_and_digest(file: BinaryIO) -> tuple[int, bytes]:
    """Return the number of bytes read and their SHA-256 digest.

    Read from the current position and leave the file pointer at the end.
    """
    total_bytes = 0
    fingerprint = hashlib.sha256()
    while True:
        chunk = file.read(1024)
        if chunk == b"":
            break
        total_bytes += len(chunk)
        fingerprint.update(chunk)
    return total_bytes, fingerprint.digest()






