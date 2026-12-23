"""Receive files sent by the client."""

from pathlib import Path

from hashing import file_size_and_digest


def verify_file(received_file: Path, fingerprint: bytes) -> bool:
    """Verify a file's fingerprint."""
    with received_file.open("rb") as file_received:
        _, expected_file = file_size_and_digest(file_received)
    return fingerprint == expected_file
