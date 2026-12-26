import hashlib
from pathlib import Path

from receiver import verify_file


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
