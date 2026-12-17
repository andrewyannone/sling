"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""

import hashlib
import socket
from pathlib import Path

from paths import expand_path

# Protocol (must match client.py): name (100 B, space-padded), y/n reply,
# size (100 B, space-padded), SHA-256 digest (32 B), file bytes.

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
        while True:
            file_received_path = None
            try:
                received_file_name = conn.recv(100)
                # Client closed the connection.
                if received_file_name == b"":
                    break
                received_file_name = received_file_name.decode("utf-8")
                received_file = received_file_name.strip()  # strip padding
                file_accept = input(f"Accept {received_file}? (y/n/q)")
                if file_accept.lower() == "q":
                    server_active = False
                    break
                conn.sendall(file_accept.encode("utf-8"))
                if file_accept.lower() == "y":
                    destination = input("Where do you want to save?")
                    if not destination:
                        destination = str(Path.home()) + "/Downloads"
                    destination = expand_path(destination)
                    while not destination.is_dir():
                        destination = expand_path(
                            input("Folder does not exist. Enter a new folder name. "),
                        )
                    received_file = expand_path(destination) / received_file
                    with Path(received_file).open("wb") as file:
                        file_received_path = received_file
                        print("Receiving...")
                        file_size = conn.recv(100)
                        if file_size == b"":
                            print(f"Client {addr} disconnected.")
                            Path(file_received_path).unlink()
                            break
                        else:
                            file_size = int(file_size.decode("utf-8").strip())
                        bytes_left = file_size
                        fingerprint = conn.recv(32)
                        # Read only file_size bytes; the rest is the next file's.
                        while bytes_left != 0:
                            data = conn.recv(min(1024, bytes_left))
                            file.write(data)
                            if not data:
                                break
                            bytes_left -= len(data)
                        # Incomplete transfer: discard the partial file.
                        if bytes_left:
                            print(f"Client {addr} disconnected.")
                            Path(file_received_path).unlink()
                            break

                    # Verify only after the file is closed and flushed.
                    print("Done Receiving.")
                    with Path(received_file).open("rb") as file_received:
                        expected_file = hashlib.sha256(file_received.read()).digest()
                        if fingerprint == expected_file:
                            print("Verified.")
                        else:
                            print("Corrupted File.")

                else:
                    print("Done.")

            except ConnectionResetError:
                print(f"Client {addr} disconnected before the transfer finished.")
                if file_received_path:
                    Path(file_received_path).unlink()
                break

        conn.close()
except KeyboardInterrupt:
    print("Server closed.")
server_object.close()
