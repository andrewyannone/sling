"""Receive files sent by the client."""

from enum import Enum, auto
from typing import TYPE_CHECKING, BinaryIO

from hashing import file_size_and_digest
from network import Connection, parse_file_size, recv_exactly
from progress import transfer_progress

if TYPE_CHECKING:
    from pathlib import Path

class Outcome(Enum):
    """Tell server what to do after receive_file finishes."""

    CONTINUE = auto()
    DISCONNECTED = auto()
    QUIT = auto()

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
    with transfer_progress() as progress:
        task = progress.add_task("Receiving file...", total=bytes_left)
        while bytes_left != 0:
            data = recv_exactly(conn, (min(1024, bytes_left)))
            file.write(data)
            if not data:
                break
            bytes_left -= len(data)
            progress.update(task, advance=len(data))
    return bytes_left

def receive_file_and_fingerprint(conn: Connection, addr: tuple[str, int],
                                  file: BinaryIO) -> bytes:
    """Receive the file and fingerprint from the client."""
    file_size = recv_exactly(conn, 100)
    if file_size == b"":
        msg = f"Client {addr} disconnected."
        raise ConnectionError(msg)
    try:
        file_size = parse_file_size(file_size)
    except ValueError as e:
        msg = "Invalid file size received."
        raise ConnectionError(msg) from e
    bytes_left = file_size
    fingerprint = recv_exactly(conn, 32)
    # Read only file_size bytes; the rest is the next file's.
    bytes_left = receive_file_contents(conn, file, bytes_left)
    # Incomplete transfer: discard the partial file.
    if bytes_left:
        msg = f"Client {addr} disconnected."
        raise ConnectionError(msg)
    return fingerprint

def decline_transfer(conn: Connection) -> Outcome:
    """Decline the transfer from the client."""
    print("Transfer declined: Permission denied.")
    try:
        conn.sendall(b"0")
    except ConnectionError:
        print("Client disconnected before receiving the decline.")
        return Outcome.DISCONNECTED
    return Outcome.CONTINUE
