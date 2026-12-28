from pathlib import Path

import pytest

from certificate import make_certificate


def test_make_certificate_creates_files(tmp_path: Path,
                                    monkeypatch: pytest.MonkeyPatch):
    monkeypatch.chdir(tmp_path)
    make_certificate()
    assert (tmp_path / "cert.pem").exists()
    assert (tmp_path / "key.pem").exists()
