from pathlib import Path

from paths import expand_path, folder_path, safe_name, unique_path


def test_path_without_tilde_stays_the_same():
    assert expand_path("photos/test.txt") == Path("photos/test.txt")

def test_path_with_tilde_expands_path():
    assert expand_path("~/test.txt") == Path.home()/"test.txt"

def test_path_with_empty_text_gives_downloads():
    assert folder_path("") == Path.home() / "Downloads"

def test_path_with_tilde_gives_home_folder():
    assert folder_path("~/out") == Path.home() / "out"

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
