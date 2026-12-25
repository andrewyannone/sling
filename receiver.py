"""Receive files sent by the client."""

from typing import TYPE_CHECKING, BinaryIO

from hashing import file_size_and_digest
from network import Connection, recv_exactly

if TYPE_CHECKING:
    from pathlib import Path


def verify_file(received_file: Path, fingerprint: bytes) -> bool:
    """Verify a file's fingerprint."""
    with received_file.open("rb") as file_received:
        _, expected_file = file_size_and_digest(file_received)
    return fingerprint == expected_file

def receive_file_contents(conn: Connection, file: BinaryIO,
                          bytes_left: int) -> int:
    """Receive the contents of the file in chunks.

    Return the number of bytes that did not arrive
    or 0 if the file is complete.
    """
    while bytes_left != 0:
        data = recv_exactly(conn, (min(1024, bytes_left)))
        file.write(data)
        if not data:
            break
        bytes_left -= len(data)
    return bytes_left
