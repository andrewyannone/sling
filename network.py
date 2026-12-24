"""Helper for reading from a connection."""

from typing import BinaryIO, Protocol


class Connection(Protocol):
    """What send_file requires from a socket."""

    def sendall(self, data: bytes, /) -> object:
        """Send all the data."""

    def sendfile(self, file: BinaryIO, /) -> object:
        """Send the file."""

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


def parse_file_size(raw_size: bytes) -> int:
    """Convert raw file size bytes to an integer.

    Raises:
        ValueError: If file_size is not a number or is negative.

    """
    file_size = int(raw_size.decode("utf-8").strip())
    if file_size < 0:
        raise ValueError
    return file_size
