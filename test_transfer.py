import socket
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from client import send_file
from main import Outcome, receive_file


class FakePrompt:
    """Fake questionary prompt for transfer tests."""

    def __init__ (self, answer: str) -> None:
        """Save the answer that ask() returns."""
        self.answer = answer

    def ask(self) -> str:
        """Return the canned output answer."""
        return self.answer


def test_transfer_verified(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    destination = tmp_path / "dest"
    destination.mkdir()
    monkeypatch.setattr("builtins.input", lambda _: str(destination))
    monkeypatch.setattr(
        "main.questionary.select", lambda *_args, **_kwargs: FakePrompt("Accept"),
    )
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(receive_file, server, ("127.0.0.1", 0))
        sent = send_file(client, note, "test")
        outcome = future.result(timeout=5)
    assert sent is True
    assert outcome is Outcome.CONTINUE
    assert (destination / "note.txt").read_bytes() == b"hello"

def test_transfer_denied(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    destination = tmp_path / "dest"
    destination.mkdir()
    monkeypatch.setattr("builtins.input", lambda _: str(destination))
    monkeypatch.setattr(
        "main.questionary.select", lambda *_args, **_kwargs: FakePrompt("Decline"),
    )
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(receive_file, server, ("127.0.0.1", 0))
        sent = send_file(client, note, "test")
        outcome = future.result(timeout=5)
    assert sent is True
    assert outcome is Outcome.CONTINUE
    assert not (destination / "note.txt").exists()
