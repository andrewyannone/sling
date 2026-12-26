from pathlib import Path

import pytest

from paths import (
    contained_path,
    existing_file,
    existing_folder,
    expand_path,
    folder_path,
    get_files_from_folder,
    safe_name,
    unique_path,
)


def test_path_without_tilde_stays_the_same():
    assert expand_path("photos/test.txt") == Path("photos/test.txt")


def test_path_with_tilde_expands_path():
    assert expand_path("~/test.txt") == Path.home() / "test.txt"


def test_path_with_empty_text_gives_downloads():
    assert folder_path("") == Path.home() / "Downloads"


def test_path_with_tilde_gives_home_folder():
    assert folder_path("~/out") == Path.home() / "out"


def test_path_with_unknown_user_stays_the_same(capsys: pytest.CaptureFixture[str]):
    assert folder_path("~fake") == Path("~fake")
    assert 'No user called "fake".' in capsys.readouterr().out


def test_plain_folder_stays_the_same():
    assert folder_path("photos") == Path("photos")


def test_name_with_folders_returns_only_the_name():
    assert safe_name("../../x.txt") == "x.txt"


def test_unique_path_adds_number(tmp_path: Path):
    (tmp_path / "test.txt").write_text("Test")
    test_path = unique_path(tmp_path / "test.txt")
    assert test_path == tmp_path / "test(2).txt"


def test_unique_path_skips_taken_numbers(tmp_path: Path):
    (tmp_path / "test.txt").write_text("Test")
    (tmp_path / "test(2).txt").write_text("Test")
    result = unique_path(tmp_path / "test.txt")
    assert result == tmp_path / "test(3).txt"


def test_existing_file_reasks_file_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    test_file = tmp_path / "test.txt"
    test_file.write_text("Test")
    monkeypatch.setattr("builtins.input", lambda _: str(test_file))
    result = existing_file(tmp_path / "failed.txt")
    assert result == test_file


def test_existing_folder_reasks_folder_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    test_folder = tmp_path / "saves"
    test_folder.mkdir()
    monkeypatch.setattr("builtins.input", lambda _: str(test_folder))
    result = existing_folder(tmp_path / "failed")
    assert result == test_folder


def test_contained_path_rejects_parent(tmp_path: Path):
    with pytest.raises(ValueError, match="outside"):
        contained_path(tmp_path, "..")

def test_contained_path_rejects_the_folder_itself(tmp_path: Path):
    with pytest.raises(ValueError, match="outside"):
        contained_path(tmp_path, ".")

def test_contained_path_allows_subfolders(tmp_path: Path):
    result = contained_path(tmp_path, "pets/cats/1.jpg")
    assert result == tmp_path / "pets/cats/1.jpg"

def test_get_files_from_folder_include_subfolders(tmp_path: Path):
    test_folder = tmp_path / "saves"
    test_folder.mkdir()
    test_file = test_folder / "test.txt"
    test_file.write_text("Test")
    test_subfolder = test_folder / "test"
    test_subfolder.mkdir()
    subfolder_test_file = test_subfolder / "test.txt"
    subfolder_test_file.write_text("Test")
    result = get_files_from_folder(test_folder)
    assert set(result) == {test_file, subfolder_test_file}
