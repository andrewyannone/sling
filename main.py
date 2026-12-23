"""Receives a file from a client.

Receives a request to send a file from a client, allows the user to approve
or deny the request, and if approved, receives the file and verifies it with a
sha-256 fingerprint.
"""

import socket
from pathlib import Path

import questionary

from hashing import file_size_and_digest
from network import parse_file_size, recv_exactly
from paths import contained_path, existing_folder, folder_path, safe_name, unique_path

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
            transfer_accepted = False
            try:
                received_file_name = recv_exactly(conn, 100)
                # Client closed the connection.
                if received_file_name == b"":
                    break
                try:
                    received_file_name = received_file_name.decode("utf-8")
                except UnicodeDecodeError:
                    print("Invalid filename encoding received.")
                    break
                received_file = safe_name(received_file_name.strip())  # strip padding
                file_accept = questionary.select(
                    f"Accept {received_file}?",
                    choices=["Accept", "Decline", "Quit"],
                ).ask()
                if file_accept == "Quit" or file_accept is None:
                    server_active = False
                    break
                if file_accept == "Accept":
                    destination = folder_path(input("Where do you want to save?"))
                    destination = existing_folder(destination)
                    try:
                        received_file = contained_path(destination, received_file)
                    except ValueError as e:
                        print(f"Transfer declined: {e}")
                        conn.sendall(b"0")
                        continue
                    received_file = unique_path(received_file)
                    with Path(received_file).open("wb") as file:
                        file_received_path = received_file
                        conn.sendall(b"1")
                        transfer_accepted = True
                        print("Receiving...")
                        file_size = recv_exactly(conn, 100)
                        if file_size == b"":
                            print(f"Client {addr} disconnected.")
                            Path(file_received_path).unlink()
                            break
                        else:
                            try:
                                file_size = parse_file_size(file_size)
                            except ValueError:
                                print("Invalid file size received.")
                                Path(file_received_path).unlink()
                                break
                        bytes_left = file_size
                        fingerprint = recv_exactly(conn, 32)
                        # Read only file_size bytes; the rest is the next file's.
                        while bytes_left != 0:
                            data = recv_exactly(conn, (min(1024, bytes_left)))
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
                        _, expected_file = file_size_and_digest(file_received)
                    if fingerprint == expected_file:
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
                    print("Transfer declined: Permission denied.")
                    try:
                        conn.sendall(b"0")
                    except ConnectionError:
                        print("Client disconnected before receiving the decline.")
                        break
                    continue
                print(f"Transfer failed: {e}")
                if file_received_path:
                    Path(file_received_path).unlink(missing_ok=True)
                break

        conn.close()
except KeyboardInterrupt:
    print("Server closed.")
server_object.close()
