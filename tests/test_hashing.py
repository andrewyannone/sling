import hashlib
from io import BytesIO

from hashing import file_size_and_digest


def test_file_size_and_digest_handles_empty_file():
    empty_file = BytesIO()
    result = file_size_and_digest(empty_file)
    assert result == (0, hashlib.sha256(b"").digest())


def test_file_size_and_digest_handles_multiple_chunks():
    data = b"a" * 2500
    file = BytesIO(data)
    result = file_size_and_digest(file)
    assert result == (2500, hashlib.sha256(data).digest())
