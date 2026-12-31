import hashlib
import socket
from pathlib import Path

import pytest

from receiver import check_code, verify_file


def test_check_code_client_leaves_without_code():
    a, b = socket.socketpair()
    with a, b:
        a.close()
        with pytest.raises(ConnectionError):
            check_code(b, "test")

def test_check_code_rejects_blank_code():
    a, b = socket.socketpair()
    with a, b:
        a.sendall(b" " * 100)
        assert not check_code(b, "test")

def test_verify_file_matching_fingerprint_return_true(tmp_path: Path):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    fingerprint = hashlib.sha256(b"hello").digest()
    assert verify_file(note, fingerprint)

def test_verify_file_not_matching_fingerprint_return_false(tmp_path: Path):
    note = tmp_path / "note.txt"
    note.write_bytes(b"hello")
    fingerprint = hashlib.sha256(b"goodbye").digest()
    assert not verify_file(note, fingerprint)

def test_verify_file_matching_empty_file_return_true(tmp_path: Path):
    note = tmp_path / "note.txt"
    note.write_bytes(b"")
    fingerprint = hashlib.sha256(b"").digest()
    assert verify_file(note, fingerprint)

def test_check_code_authenticates_client():
    a, b = socket.socketpair()
    with a, b:
        a.sendall(b"test".ljust(100))
        assert check_code(b, "test")

def test_check_code_rejects_wrong_code():
    a, b = socket.socketpair()
    with a, b:
        a.sendall(b"fail".ljust(100))
        assert not check_code(b, "test")
