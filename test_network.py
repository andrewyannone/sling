import socket

from network import recv_exactly


def test_recv_accepts_correct_byte_amount():
    a, b = socket.socketpair()
    test = b"test"
    a.sendall(test)
    test_recv = recv_exactly(b, len(test))
    assert test_recv == test

def test_empty_recv_returns_empty():
    a, b = socket.socketpair()
    a.close()
    test_recv = recv_exactly(b, 1)
    assert test_recv == b""


