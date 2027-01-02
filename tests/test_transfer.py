import socket
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from main import Outcome
from network import recv_exactly
from receiver import receive_file, receive_transfer
from sender import send_file, send_folder
from transfer import send_name_and_name_length


class FakePrompt:
    """Fake questionary prompt for transfer tests."""

    def __init__(self, answer: str) -> None:
        """Save the answer that ask() returns."""
        self.answer = answer

    def ask(self) -> str:
        """Return the canned output answer."""
        return self.answer


@pytest.mark.parametrize("name", ["note.txt", "a" * 150])
def test_transfer_verified(tmp_path: Path, name: str,
                           monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        note = tmp_path / name
        note.write_bytes(b"hello")
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_transfer, server, ("127.0.0.1", 0))
            sent = send_file(client, note, "test")
            outcome = future.result(timeout=5)
        assert sent is True
        assert outcome is Outcome.CONTINUE
        assert (destination / name).read_bytes() == b"hello"

def test_transfer_resumes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        note = tmp_path / "note.txt"
        note.write_bytes(b"hello")
        destination = tmp_path / "dest"
        destination.mkdir()
        (destination / "note.txt.part").write_bytes(b"hel")
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_transfer, server, ("127.0.0.1", 0))
            sent = send_file(client, note, "test")
            outcome = future.result(timeout=5)
        assert sent is True
        assert outcome is Outcome.CONTINUE
        assert (destination / "note.txt").read_bytes() == b"hello"
        assert not (destination / "note.txt.part").exists()

def test_transfer_deletes_bad_part(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        note = tmp_path / "note.txt"
        note.write_bytes(b"hello")
        destination = tmp_path / "dest"
        destination.mkdir()
        (destination / "note.txt.part").write_bytes(b"hellothere")
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_transfer, server, ("127.0.0.1", 0))
            sent = send_file(client, note, "test")
            outcome = future.result(timeout=5)
        assert sent is True
        assert outcome is Outcome.CONTINUE
        assert not (destination / "note.txt").exists()
        assert not (destination / "note.txt.part").exists()

def test_transfer_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        test = tmp_path / "test"
        test.mkdir()
        note = test / "note.txt"
        note.write_bytes(b"hello")
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_transfer, server, ("127.0.0.1", 0))
            sent = send_folder(client, test, "test")
            outcome = future.result(timeout=5)
        assert sent is True
        assert outcome is Outcome.CONTINUE
        assert (destination / "test" / "note.txt").read_bytes() == b"hello"


def test_transfer_denied(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        note = tmp_path / "note.txt"
        note.write_bytes(b"hello")
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Decline"),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_transfer, server, ("127.0.0.1", 0))
            sent = send_file(client, note, "test")
            outcome = future.result(timeout=5)
        assert sent is True
        assert outcome is Outcome.CONTINUE
        assert not (destination / "note.txt").exists()


def test_transfer_accepted_file_corrupted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
):
    client, server = socket.socketpair()
    with client, server:
        note = tmp_path / "note.txt"
        note.write_bytes(b"hello")
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        monkeypatch.setattr(
            "sender.file_size_and_digest",
            lambda *_args, **_kwargs: (5, b"\x00" * 32),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_transfer, server, ("127.0.0.1", 0))
            sent = send_file(client, note, "test")
            outcome = future.result(timeout=5)
        out = capsys.readouterr().out
        assert sent is True
        assert outcome is Outcome.CONTINUE
        assert not (destination / "note.txt").exists()
        assert "File corrupted." in out
        assert "Corrupted File." in out


def test_transfer_disconnected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(receive_file, server, ("127.0.0.1", 0))
            send_name_and_name_length(client, "note.txt")
            recv_exactly(client, 1)
            client.sendall(b"5".ljust(100))
            client.sendall(b"\x00" * 32)
            client.sendall(b"hel")
            client.close()
            outcome = future.result(timeout=5)
        assert outcome is Outcome.DISCONNECTED
        assert not (destination / "note.txt").exists()
        assert (destination / "note.txt.part").exists()

def test_transfer_quit(monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Quit"),
        )
        send_name_and_name_length(client, "note.txt")
        outcome = receive_file(server, ("127.0.0.1", 0))
        assert outcome is Outcome.QUIT

def test_transfer_filename_outside_folder(tmp_path: Path,
                                          monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]):
    client, server = socket.socketpair()
    with client, server:
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        send_name_and_name_length(client, "..")
        outcome = receive_file(server, ("127.0.0.1", 0))
        out = capsys.readouterr().out
        assert recv_exactly(client, 1) == b"0"
        assert outcome is Outcome.CONTINUE
        assert "Transfer declined: File name points outside the destination." in out

def test_transfer_folder_not_writable(tmp_path: Path,
                                          monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]):
    client, server = socket.socketpair()
    with client, server:
        destination = tmp_path / "dest"
        destination.mkdir()
        destination.chmod(0)
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        send_name_and_name_length(client, "note.txt")
        outcome = receive_file(server, ("127.0.0.1", 0))
        out = capsys.readouterr().out
        assert recv_exactly(client, 1) == b"0"
        assert outcome is Outcome.CONTINUE
        assert "Transfer declined: Permission denied." in out

@pytest.mark.parametrize("filesize", [b"abc", b"-5"])
def test_transfer_invalid_filesize(tmp_path: Path, filesize: bytes,
                                    monkeypatch: pytest.MonkeyPatch):
    client, server = socket.socketpair()
    with client, server:
        destination = tmp_path / "dest"
        destination.mkdir()
        monkeypatch.setattr(
            "prompts.questionary.path",
            lambda *_args, **_kwargs: FakePrompt(str(destination)),
        )
        monkeypatch.setattr(
            "prompts.questionary.select",
            lambda *_args, **_kwargs: FakePrompt("Accept"),
        )
        send_name_and_name_length(client, "note.txt")
        client.sendall(filesize.ljust(100))
        outcome = receive_file(server, ("127.0.0.1", 0))
        assert recv_exactly(client, 1) == b"1"
        assert outcome is Outcome.DISCONNECTED
        assert not (destination / "note.txt").exists()


def test_transfer_invalid_filename_encoding():
    client, server = socket.socketpair()
    with client, server:
        client.sendall(b"\xff".ljust(100))
        outcome = receive_file(server, ("127.0.0.1", 0))
        assert outcome is Outcome.DISCONNECTED


def test_transfer_sender_finished():
    client, server = socket.socketpair()
    with client, server:
        client.close()
        outcome = receive_file(server, ("127.0.0.1", 0))
        assert outcome is Outcome.DISCONNECTED


