"""Helpers for prompts."""

import threading
from typing import TYPE_CHECKING

import questionary

from paths import existing_folder, folder_path

if TYPE_CHECKING:
    from pathlib import Path


prompt_lock = threading.Lock()
held_messages: list[str] = []


def say(message: str) -> None:
    """Print a message, or hold it while a question is up."""
    if prompt_lock.locked():
        held_messages.append(message)
    else:
        say_held_messages()
        print(message)

def say_held_messages() -> None:
    """Print the messages held during a question."""
    while held_messages:
        print(held_messages.pop(0))

def ask_to_accept_file(received_file: str) -> str | None:
    """Ask user to accept or decline the file or quit."""
    return questionary.select(
    f"Accept {received_file}?",
    choices=["Accept", "Decline", "Quit"],
    ).ask()

def ask_folder_path() -> Path:
    """Ask user where to save the file."""
    destination = folder_path(input("Where do you want to save?"))
    return existing_folder(destination)
