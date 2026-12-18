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
