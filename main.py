"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""

import secrets
import socket
import ssl
import threading
from pathlib import Path

from certificate import certificate_fingerprint, make_certificate
from network import computer_name
from prompts import say
from receiver import Outcome, check_code, receive_transfer

# Protocol (must match client.py): name (100 B, space-padded), y/n reply,
# size (100 B, space-padded), SHA-256 digest (32 B), file bytes.
quitting = threading.Event()
def handle_client(conn: socket.socket, addr: tuple[str, int],
                context: ssl.SSLContext, code: str) -> None:
    """Handle the client."""
    try:
        conn = context.wrap_socket(conn, server_side=True)
        if not check_code(conn, code):
            say("Code authentication failed.")
            conn.sendall(b"0")
            conn.close()
            return
        conn.sendall(b"1")
        say(f"Got connection from {computer_name(addr[0])}")
    except ssl.SSLError:
        say("Connection not secure.")
        return
    except ConnectionError:
        conn.close()
        return
    receiver = Outcome.CONTINUE
    while receiver == Outcome.CONTINUE:
        receiver = receive_transfer(conn, addr)
    conn.close()
    if receiver == Outcome.QUIT:
        quitting.set()

if __name__ == "__main__":
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    make_certificate()
    context.load_cert_chain("cert.pem", "key.pem")
    server_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
    server_object.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # Bind to the hostname so other machines on the network can connect.
    host = socket.gethostname()
    port = 5555  # must match client.py
    server_object.bind((host, port))
    server_object.listen(1)
    server_object.settimeout(1)
    code = secrets.token_hex(3)
    print(f"Code: {code}")
    fingerprint = certificate_fingerprint(Path("cert.pem").read_text())
    print(f"Fingerprint: {fingerprint}")
    try:
        while not quitting.is_set():
            try:
                conn, addr = server_object.accept()
            except TimeoutError:
                continue
            threading.Thread(target=handle_client,
                              args=(conn, addr, context, code)).start()
    except KeyboardInterrupt:
        print("Server closed.")
    server_object.close()
