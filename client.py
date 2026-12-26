"""Sends a file to a server.

Sends a request to a server, waits for an approval,
and sends the file to the Server along with a sha-256 fingerprint
to allow the server to verify the file. Then asks the user if they
want to send more files and repeats the steps if yes.
"""

import socket
import sys
from typing import TYPE_CHECKING, BinaryIO

import questionary

from hashing import file_size_and_digest
from network import Connection, recv_exactly
from paths import existing_file, expand_path
from progress import transfer_progress

if TYPE_CHECKING:
    from pathlib import Path

MAX_FILENAME_BYTES = 100



def send_file_contents(conn: Connection, file: BinaryIO,
                       file_size: int) -> None:
    """Send the contents of the file in chunks."""
    with transfer_progress() as progress:
        task = progress.add_task("Sending file...", total=file_size)
        while True:
            data = file.read(1024)
            if data == b"":
                break
            conn.sendall(data)
            progress.update(task, advance=len(data))

def send_file(client_object: Connection,
               file_name: Path, host: str) -> bool:
    """Send one file to the receiver."""
    encoded_name = file_name.name.encode("utf-8")
    if len(encoded_name) > MAX_FILENAME_BYTES:
        print(f"Filename too long. Maximum is {MAX_FILENAME_BYTES} bytes.")
    else:
        file_name_sent = encoded_name.ljust(MAX_FILENAME_BYTES)
        try:
            with file_name.open("rb") as file:
                client_object.sendall(file_name_sent)
                data_receive = recv_exactly(client_object, 1)
                if data_receive == b"":
                    print("Server disconnected.")
                    return False
                if data_receive == b"1":
                    file_size, digest = file_size_and_digest(file)
                    len_file = str(file_size).ljust(100).encode("utf-8")
                    client_object.sendall(len_file)
                    print("Sending...")
                    client_object.sendall(digest)
                    file.seek(0)
                    send_file_contents(client_object, file, file_size)
                    verification = recv_exactly(client_object, 1)
                    if verification == b"1":
                        print("File verified by server.")
                    elif verification == b"0":
                        print("File corrupted.")
                    elif verification == b"":
                        print("Server disconnected before verification.")
                        return False
                    else:
                        print("Unable to verify file: unexpected server response.")
                        return False
                elif data_receive == b"0":
                    print(f"File denied by {host}.")
                else:
                    print("Protocol Error.")
                    return False
        except BrokenPipeError, ConnectionResetError:
            print("Connection lost while transferring file.")
            return False
        except PermissionError:
            print("Permission denied.")
    return True


if __name__ == "__main__":
    MIN_SYS_ARGV_LENGTH = 3
    if len(sys.argv) < MIN_SYS_ARGV_LENGTH:
        print("Usage: python3 client.py <server address> <file>")
        sys.exit(1)
    client_object = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)
    host = sys.argv[1]
    file_name = expand_path(sys.argv[2])
    port = 5555
    try:
        client_object.connect((host, port))
    except ConnectionRefusedError:
        print("Connection refused. Check if server is running.")
        client_object.close()
        sys.exit(1)
    except socket.gaierror:
        print("Address not found.")
        client_object.close()
        sys.exit(1)
    print("CLIENT CONNECTED TO SERVER")
    print("Server Address: ", host)
    print("File: ", file_name)
    while True:
        file_name = existing_file(file_name)
        connected = send_file(client_object, file_name, host)
        if not connected:
            break
        # Basename only, space-padded to 100 bytes.
        more_files = questionary.select(
            "Anything else to send?",
            choices=["Send more files", "Finish"],
        ).ask()
        if more_files == "Finish" or more_files is None:
            break
        else:
            file_name = expand_path(input("What file do you want to send next?"))
    print("Connection closed.")
    client_object.close()
