"""Helper for creating a certificate."""

import hashlib
import socket
import ssl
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

def certificate_fingerprint(certificate: str) -> str:
    """Return a short fingerprint of a certificate."""
    certificate_bytes = ssl.PEM_cert_to_DER_cert(certificate)
    return hashlib.sha256(certificate_bytes).hexdigest()[:16]
