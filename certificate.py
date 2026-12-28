"""Helper for creating a certificate."""

import socket
import subprocess
from pathlib import Path


def make_certificate() -> None:
    """Make a self-signed TLS certificate if one does not exist."""
    if Path("cert.pem").exists():
        return
    host = socket.gethostname()
    subprocess.run(
    [
        "openssl", "req", "-x509",
        "-newkey", "rsa:2048",
        "-nodes",
        "-days", "365",
        "-keyout", "key.pem",
        "-out", "cert.pem",
        "-subj", "/CN=sling",
        "-addext", f"subjectAltName=DNS:{host}",
    ],
    check=True,
)
