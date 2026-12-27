"""Helper for sending files and folders."""

from typing import TYPE_CHECKING, BinaryIO

from hashing import file_size_and_digest
from network import (
    FILE_MARKER,
    FOLDER_END,
    FOLDER_MARKER,
    Connection,
    parse_file_size,
    recv_exactly,
)
from paths import get_files_from_folder
from progress import file_progress, folder_progress

if TYPE_CHECKING:
    from pathlib import Path


MAX_FILENAME_BYTES = 100

def read_verification(client_object: Connection) -> bool:
    """Read whether the receiver verified the file."""
    verification = recv_exactly(client_object, 1)
    if verification == b"1":
        print("File verified by server.")
        return True
    if verification == b"0":
        print("File corrupted.")
        return True
    if verification == b"":
        print("Server disconnected before verification.")
        return False
    print("Unable to verify file: unexpected server response.")
    return False

def send_file_and_fingerprint(client_object: Connection, file: BinaryIO,
                              part_size: int) -> None:
    """Send the file and fingerprint to the receiver."""
    file_size, digest = file_size_and_digest(file)
    len_file = str(file_size).ljust(100).encode("utf-8")
    client_object.sendall(len_file)
    print("Sending...")
    client_object.sendall(digest)
    file.seek(part_size)
    send_file_contents(client_object, file, file_size, part_size)

def send_file_contents(conn: Connection, file: BinaryIO,
                       file_size: int, part_size: int) -> None:
    """Send the contents of the file in chunks."""
    with file_progress() as progress:
        task = progress.add_task("Sending file...", total=file_size,
                                 completed=part_size)
        while True:
            data = file.read(1024)
            if data == b"":
                break
            conn.sendall(data)
            progress.update(task, advance=len(data))

def send_file(client_object: Connection, file_name: Path,
                host: str, sent_name: str | None = None) -> bool:
    """Send one file to the receiver."""
    if sent_name is None:
        sent_name = file_name.name
    encoded_name = sent_name.encode("utf-8")
    if len(encoded_name) > MAX_FILENAME_BYTES:
        print(f"Filename too long. Maximum is {MAX_FILENAME_BYTES} bytes.")
    else:
        file_name_sent = encoded_name.ljust(MAX_FILENAME_BYTES)
        try:
            with file_name.open("rb") as file:
                client_object.sendall(FILE_MARKER)
                client_object.sendall(file_name_sent)
                data_receive = recv_exactly(client_object, 1)
                if data_receive == b"":
                    print("Server disconnected.")
                    return False
                if data_receive == b"1":
                    part_size = recv_exactly(client_object, 100)
                    part_size = parse_file_size(part_size)
                    send_file_and_fingerprint(client_object, file, part_size)
                    return read_verification(client_object)
                if data_receive == b"0":
                    print(f"File denied by {host}.")
                    return True
                print("Protocol Error.")
                return False
        except BrokenPipeError, ConnectionResetError:
            print("Connection lost while transferring file.")
            return False
        except PermissionError:
            print("Permission denied.")
    return True


def send_folder(client_object: Connection,
                folder: Path, host: str) -> bool:
    """Send one folder to the receiver."""
    files = get_files_from_folder(folder)
    client_object.sendall(FOLDER_MARKER)
    folder_name = folder.name.encode("utf-8").ljust(MAX_FILENAME_BYTES)
    client_object.sendall(folder_name)
    file_count = str(len(files)).ljust(100).encode("utf-8")
    client_object.sendall(file_count)
    answer = recv_exactly(client_object, 1)
    if answer == b"":
        print("Server disconnected.")
        return False
    if answer == b"0":
        print(f"Folder denied by {host}.")
        return True
    with folder_progress() as progress:
        task = progress.add_task("Sending folder...",total=len(files))
        for file in files:
            relative_name = file.relative_to(folder.parent)
            connected = send_file(client_object, file, host, relative_name.as_posix())
            if not connected:
                return False
            progress.update(task, advance=1)
        client_object.sendall(FOLDER_END)
        return True
