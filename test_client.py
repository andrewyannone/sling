import pytest

from client import send_file

from typing import BinaryIO
from pathlib import Path

class FakeSocket:
    def __init__(self, replies: list[bytes]) -> None:
        self.replies = replies


    def sendall(self, data: bytes) -> None:
        pass

    def sendfile(self, file: BinaryIO) -> None:
        pass

    def recv(self, size: int) -> bytes:
        return self.replies.pop(0)


def test_client_send_file_denied_by_receiver(tmp_path: Path,
                                             capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"0"])
    assert send_file(reply, note, "test") == True
    assert "File denied by test." in capsys.readouterr().out

def test_client_send_file_server_disconnects_before_reply(tmp_path: Path, 
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b""])
    assert send_file(reply, note, "test") == False
    assert "Server disconnected." in capsys.readouterr().out

def test_client_send_file_server_protocol_error(tmp_path: Path, 
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"x"])
    assert send_file(reply, note, "test") == False
    assert "Protocol Error." in capsys.readouterr().out

def test_client_send_file_accepted_by_receiver(tmp_path: Path, 
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b"1"])
    assert send_file(reply, note, "test") == True
    assert "File verified by server." in capsys.readouterr().out

def test_client_send_file_accepted_corrupted_file(tmp_path: Path, 
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b"0"])
    assert send_file(reply, note, "test") == True
    assert "File corrupted." in capsys.readouterr().out

def test_client_send_file_accepted_unable_to_verify_file(tmp_path: Path, 
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b"x"])
    assert send_file(reply, note, "test") == False
    assert "Unable to verify file: unexpected server response." in capsys.readouterr().out

def test_client_send_file_server_disconnects_before_verify(tmp_path: Path, 
                                               capsys: pytest.CaptureFixture[str]):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"1", b""])
    assert send_file(reply, note, "test") == False
    assert "Server disconnected before verification." in capsys.readouterr().out