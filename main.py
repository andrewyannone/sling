"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""

import socket

from receiver import Outcome, receive_transfer

# Protocol (must match client.py): name (100 B, space-padded), y/n reply,
# size (100 B, space-padded), SHA-256 digest (32 B), file bytes.

if __name__ == "__main__":
    server_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
    server_object.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # Bind to the hostname so other machines on the network can connect.
    host = socket.gethostname()
    port = 5555  # must match client.py
    server_object.bind((host, port))
    server_object.listen(1)
    # Serve one client at a time.
    server_active = True
    try:
        while server_active:
            conn, addr = server_object.accept()
            print("Got connection from", addr)
            receiver = Outcome.CONTINUE
            while receiver == Outcome.CONTINUE:
                receiver = receive_transfer(conn, addr)
            conn.close()
            if receiver == Outcome.QUIT:
                server_active = False
    except KeyboardInterrupt:
        print("Server closed.")
    server_object.close()
