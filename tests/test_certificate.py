import hashlib
import ssl
from pathlib import Path

import pytest

from certificate import certificate_fingerprint, make_certificate


def test_make_certificate_creates_files(tmp_path: Path,
                                    monkeypatch: pytest.MonkeyPatch):
    monkeypatch.chdir(tmp_path)
    make_certificate()
    assert (tmp_path / "cert.pem").exists()
    assert (tmp_path / "key.pem").exists()

def test_make_certificate_not_create_cert_if_exists(tmp_path: Path,
                                    monkeypatch: pytest.MonkeyPatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cert.pem").write_text("Test")
    make_certificate()
    assert (tmp_path / "cert.pem").read_text() == "Test"
    assert not (tmp_path / "key.pem").exists()

def test_certificate_fingerprint_is_start_of_sha256():
    certificate = ssl.DER_cert_to_PEM_cert(b"hello")
    expected = hashlib.sha256(b"hello").hexdigest()[:16]
    assert certificate_fingerprint(certificate) == expected

