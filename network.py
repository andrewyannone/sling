"""Helper for reading from a connection."""

from typing import Protocol


class Connection(Protocol):
    """What send_file requires from a socket."""

    def sendall(self, data: bytes, /) -> object:
        """Send all the data."""

    def recv(self, size: int, /) -> bytes:
        """Receive up to size bytes."""
        ...


def recv_exactly(conn: Connection, size: int) -> bytes:
    """Receive exactly size bytes from the connection."""
    data = b""
    while len(data) < size:
        piece = conn.recv(size - len(data))
        if not piece:
            return b""
        data += piece
    return data
