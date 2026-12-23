"""Helper for reading from a connection."""

import socket


def recv_exactly(conn: socket.socket, size: int) -> bytes:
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
