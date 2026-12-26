"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""

import socket
from pathlib import Path

from network import Connection, recv_exactly
from paths import contained_path, unique_path
from prompts import ask_folder_path, ask_to_accept_file
from receiver import (
    Outcome,
    decline_transfer,
    receive_file_and_fingerprint,
    verify_file,
)

# Protocol (must match client.py): name (100 B, space-padded), y/n reply,
# size (100 B, space-padded), SHA-256 digest (32 B), file bytes.


def receive_file(conn: Connection,
                addr: tuple[str, int]) -> Outcome:
    """Receive file and verify the fingerprint."""
    file_received_path = None
    transfer_accepted = False
    try:
        received_file_name = recv_exactly(conn, 100)
        # Client closed the connection.
        if received_file_name == b"":
            return Outcome.DISCONNECTED
        try:
            received_file_name = received_file_name.decode("utf-8")
        except UnicodeDecodeError as e:
            msg = "Invalid filename encoding received."
            raise ConnectionError(msg) from e

        received_file = received_file_name.strip()  # strip padding
        file_accept = ask_to_accept_file(received_file)
        if file_accept == "Quit" or file_accept is None:
            return Outcome.QUIT
        if file_accept == "Accept":
            destination = ask_folder_path()
            try:
                received_file = contained_path(destination, received_file)
            except ValueError as e:
                print(f"Transfer declined: {e}")
                conn.sendall(b"0")
                return Outcome.CONTINUE
            received_file = unique_path(received_file)
            received_file.parent.mkdir(parents=True, exist_ok=True)
            with Path(received_file).open("wb") as file:
                file_received_path = received_file
                conn.sendall(b"1")
                transfer_accepted = True
                print("Receiving...")
                fingerprint = receive_file_and_fingerprint(conn, addr, file)

            # Verify only after the file is closed and flushed.
            print("Done Receiving.")
            file_verified = verify_file(received_file, fingerprint)
            if file_verified:
                print("Verified.")
                file_received_path = None
                conn.sendall(b"1")
            else:
                print("Corrupted File.")
                Path(file_received_path).unlink()
                conn.sendall(b"0")

        else:
            print("File Denied.")
            conn.sendall(b"0")

    except OSError as e:
        if (
            isinstance(e, PermissionError)
            and file_received_path is None
            and not transfer_accepted
        ):
            return decline_transfer(conn)
        print(f"Transfer failed: {e}")
        if file_received_path:
            Path(file_received_path).unlink(missing_ok=True)
        return Outcome.DISCONNECTED
    return Outcome.CONTINUE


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
                receiver = receive_file(conn, addr)
            conn.close()
            if receiver == Outcome.QUIT:
                server_active = False
    except KeyboardInterrupt:
        print("Server closed.")
    server_object.close()
