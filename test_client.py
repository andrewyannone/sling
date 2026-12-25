import socket
from pathlib import Path
from typing import BinaryIO

import pytest

from client import send_file


class FakeSocket:
    """Fake connection that gives back replies you pick ahead of time."""

    def __init__(self, replies: list[bytes]) -> None:
        """Save the replies that recv() gives back."""
        self.replies = replies


    def sendall(self, data: bytes) -> None:
        """Ignore the data instead of sending it."""


    def sendfile(self, file: BinaryIO) -> None:
        """Ignore the file instead of sending it."""


    def recv(self, _size: int) -> bytes:
        """Return the next saved reply."""
        return self.replies.pop(0)

def test_client_filename_length_too_long(tmp_path: Path,
                                            capsys: pytest.CaptureFixture[str]):
    note = tmp_path / ("a" * 101)
    note.write_bytes(b"hello")
    reply = FakeSocket([])
    assert send_file(reply, note, "test") is True
    assert "Filename too long. Maximum is 100 bytes." in capsys.readouterr().out

def test_client_send_file_permissions_denied(tmp_path: Path,
                                            capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    note.chmod(0)
    reply = FakeSocket([])
    assert send_file(reply, note, "test") is True
    assert "Permission denied." in capsys.readouterr().out

def test_client_send_file_connection_lost(tmp_path: Path,
                                          capsys: pytest.CaptureFixture[str]):
    client, server = socket.socketpair()
    with client, server:
        server.close()
        note = tmp_path / "note.txt"
        note.write_bytes(b"hello")
        assert send_file(client, note, "test") is False
        assert "Connection lost while transferring file." in capsys.readouterr().out

def test_client_send_file_denied_by_receiver(tmp_path: Path,
                                             capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"0"])
    assert send_file(reply, note, "test") is True
    assert "File denied by test." in capsys.readouterr().out

def test_client_send_file_server_disconnects_before_reply(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b""])
    assert send_file(reply, note, "test") is False
    assert "Server disconnected." in capsys.readouterr().out

def test_client_send_file_server_protocol_error(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"x"])
    assert send_file(reply, note, "test") is False
    assert "Protocol Error." in capsys.readouterr().out

def test_client_send_file_accepted_by_receiver(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b"1"])
    assert send_file(reply, note, "test") is True
    assert "File verified by server." in capsys.readouterr().out

def test_client_send_file_accepted_corrupted_file(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b"0"])
    assert send_file(reply, note, "test") is True
    assert "File corrupted." in capsys.readouterr().out

def test_client_send_file_accepted_unable_to_verify_file(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b"x"])
    assert send_file(reply, note, "test") is False
    out = capsys.readouterr().out
    assert "Unable to verify file: unexpected server response." in out

def test_client_send_file_server_disconnects_before_verify(tmp_path: Path,
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b""])
    assert send_file(reply, note, "test") is False
    assert "Server disconnected before verification." in capsys.readouterr().out
