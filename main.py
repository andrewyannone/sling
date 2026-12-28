"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""

import secrets
import socket
import ssl

from certificate import make_certificate
from receiver import Outcome, check_code, receive_transfer

# Protocol (must match client.py): name (100 B, space-padded), y/n reply,
# size (100 B, space-padded), SHA-256 digest (32 B), file bytes.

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
    # Serve one client at a time.
    server_active = True
    code = secrets.token_hex(3)
    print(f"Code: {code}")
    try:
        while server_active:
            conn, addr = server_object.accept()
            try:
                conn = context.wrap_socket(conn, server_side=True)
                if not check_code(conn, code):
                    print("Code authentication failed.")
                    conn.sendall(b"0")
                    conn.close()
                    continue
                conn.sendall(b"1")
                print("Got connection from", addr)
            except ssl.SSLError:
                print("Connection not secure.")
                continue
            except ConnectionError:
                print("Client disconnected.")
                conn.close()
                continue
            receiver = Outcome.CONTINUE
            while receiver == Outcome.CONTINUE:
                receiver = receive_transfer(conn, addr)
            conn.close()
            if receiver == Outcome.QUIT:
                server_active = False
    except KeyboardInterrupt:
        print("Server closed.")
    server_object.close()
