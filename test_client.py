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


def test_client_send_file_denied_by_receiver(tmp_path: Path):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    reply = FakeSocket([b"0"])
    assert send_file(reply, note, "test") == True
    