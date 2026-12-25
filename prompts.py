"""Helpers for prompts."""


from typing import TYPE_CHECKING

import questionary

from paths import existing_folder, folder_path

if TYPE_CHECKING:
    from pathlib import Path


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
