"""Receive files sent by the client."""

import secrets
from enum import Enum, auto
from pathlib import Path
from typing import BinaryIO

from hashing import file_size_and_digest
from network import Connection, computer_name, recv_exactly
from paths import contained_path, unique_path
from progress import file_progress
from prompts import (
    ask_folder_path,
    ask_to_accept_file,
    prompt_lock,
    say,
    say_held_messages,
)
from transfer import (
    FILE_MARKER,
    FOLDER_END,
    FOLDER_MARKER,
    parse_bytes_to_int,
    receive_name_and_name_length,
)


class Outcome(Enum):
    """Tell server what to do after receive_file finishes."""

    CONTINUE = auto()
    DISCONNECTED = auto()
    QUIT = auto()

def check_code(conn: Connection, code: str) -> bool:
    """Compare the authentication code."""
    code_receive = recv_exactly(conn, 100)
    if code_receive == b"":
        raise ConnectionError
    return secrets.compare_digest(code_receive.strip(), code.encode("utf-8"))

def verify_file(received_file: Path, fingerprint: bytes) -> bool:
    """Verify a file's fingerprint."""
    with received_file.open("rb") as file_received:
        _, expected_file = file_size_and_digest(file_received)
    return fingerprint == expected_file

def receive_file_contents(conn: Connection, file: BinaryIO,
                          bytes_left: int) -> int:
    """Receive the contents of the file in chunks.

    Return the number of bytes that did not arrive
    or 0 if the file is complete.
    """
    progress = file_progress()
    task = progress.add_task("Receiving file...", total=bytes_left)
    try:
        while bytes_left != 0:
            if prompt_lock.locked():
                progress.stop()
            else:
                progress.start()
            data = recv_exactly(conn, (min(1024, bytes_left)))
            file.write(data)
            if not data:
                break
            bytes_left -= len(data)
            progress.update(task, advance=len(data))
    finally:
        progress.stop()
    return bytes_left

def receive_file_and_fingerprint(conn: Connection, addr: tuple[str, int],
                                  file: BinaryIO, part_size: int) -> bytes:
    """Receive the file and fingerprint from the client."""
    file_size = recv_exactly(conn, 100)
    if file_size == b"":
        msg = f"Client {computer_name(addr[0])} disconnected."
        raise ConnectionError(msg)
    try:
        file_size = parse_bytes_to_int(file_size)
    except ValueError as e:
        msg = "Invalid file size received."
        raise ConnectionError(msg) from e
    bytes_left = max(0, file_size - part_size)
    fingerprint = recv_exactly(conn, 32)
    # Read only file_size bytes; the rest is the next file's.
    bytes_left = receive_file_contents(conn, file, bytes_left)
    # Incomplete transfer: discard the partial file.
    if bytes_left:
        msg = f"Client {computer_name(addr[0])} disconnected."
        raise ConnectionError(msg)
    return fingerprint

def decline_transfer(conn: Connection) -> Outcome:
    """Decline the transfer from the client."""
    say("Transfer declined: Permission denied.")
    try:
        conn.sendall(b"0")
    except ConnectionError:
        say("Client disconnected before receiving the decline.")
        return Outcome.DISCONNECTED
    return Outcome.CONTINUE


def save_file(conn: Connection, addr: tuple[str, int],
               destination: Path, file_name: str) -> Outcome:
    """Save and verify a file."""
    file_received_path = None
    transfer_accepted = False
    try:
        received_file = contained_path(destination, file_name)
        received_file = unique_path(received_file)
        part_file = received_file.with_name(received_file.name + ".part")
        received_file.parent.mkdir(parents=True, exist_ok=True)
        part_size = part_file.stat().st_size if part_file.exists() else 0
        with part_file.open("ab") as file:
            file_received_path = part_file
            conn.sendall(b"1")
            len_part_size = str(part_size).ljust(100).encode("utf-8")
            conn.sendall(len_part_size)
            transfer_accepted = True
            say("Receiving...")
            fingerprint = receive_file_and_fingerprint(conn, addr, file, part_size)

        # Verify only after the file is closed and flushed.
        say("Done Receiving.")
        file_verified = verify_file(part_file, fingerprint)
        if file_verified:
            say("Verified.")
            file_received_path = None
            part_file.rename(received_file)
            conn.sendall(b"1")
        else:
            say("Corrupted File.")
            Path(file_received_path).unlink()
            conn.sendall(b"0")

    except ValueError as e:
        say(f"Transfer declined: {e}")
        conn.sendall(b"0")
        return Outcome.CONTINUE

    except OSError as e:
        if (
            isinstance(e, PermissionError)
            and file_received_path is None
            and not transfer_accepted
        ):
            return decline_transfer(conn)
        say(f"Transfer failed: {e}")
        return Outcome.DISCONNECTED
    return Outcome.CONTINUE

def receive_file(conn: Connection,
                addr: tuple[str, int]) -> Outcome:
    """Receive file and verify the fingerprint."""
    try:
        received_file_name = receive_name_and_name_length(conn)
        received_file = received_file_name
        with prompt_lock:
            file_accept = ask_to_accept_file(received_file)
            if file_accept == "Accept":
                destination = ask_folder_path()
            say_held_messages()
        if file_accept == "Quit" or file_accept is None:
            return Outcome.QUIT
        if file_accept == "Accept":
            if destination is None:
                return Outcome.QUIT
            return save_file(conn, addr, destination, received_file)
        say("File Denied.")
        conn.sendall(b"0")
    except (OSError, ValueError) as e:
        say(f"Transfer failed: {e}")
        return Outcome.DISCONNECTED
    return Outcome.CONTINUE


def receive_folder(conn: Connection,
                   addr: tuple[str, int]) -> Outcome:
    """Receive every file in a folder."""
    try:
        folder_name = receive_name_and_name_length(conn)
        file_count = parse_bytes_to_int(recv_exactly(conn, 100))
        with prompt_lock:
            folder_accept = ask_to_accept_file(f"{folder_name} ({file_count} files)")
            if folder_accept == "Accept":
                destination = ask_folder_path()
            say_held_messages()
        if folder_accept == "Quit" or folder_accept is None:
            return Outcome.QUIT
        if folder_accept == "Accept":
            if destination is None:
                return Outcome.QUIT
            conn.sendall(b"1")
            file_number = 0
            while True:
                marker = recv_exactly(conn, 1)
                if marker == FOLDER_END:
                    break
                if marker != FILE_MARKER:
                    return Outcome.DISCONNECTED
                file_name = receive_name_and_name_length(conn)
                file_number += 1
                say(f"File {file_number} of {file_count}: {file_name}")
                file = save_file(conn, addr, destination, file_name)
                if file != Outcome.CONTINUE:
                    return file

        else:
            say("Folder Denied.")
            conn.sendall(b"0")
    except (OSError, ValueError) as e:
        say(f"Transfer failed: {e}")
        return Outcome.DISCONNECTED
    return Outcome.CONTINUE


def receive_transfer(conn: Connection,
                     addr: tuple[str, int]) -> Outcome:
    """Read what is coming, then receive it."""
    marker = recv_exactly(conn, 1)
    if marker == b"":
        return Outcome.DISCONNECTED
    if marker == FILE_MARKER:
        return receive_file(conn, addr)
    if marker == FOLDER_MARKER:
        return receive_folder(conn, addr)
    say("Protocol Error.")
    return Outcome.DISCONNECTED

