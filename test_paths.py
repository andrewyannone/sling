from paths import expand_path
from pathlib import Path

def test_path_without_tilde_stays_the_same():
    assert expand_path("photos/test.txt") == Path("photos/test.txt")

def test_path_with_tilde_expands_path():
    assert expand_path("~/test.txt") == Path.home()/"test.txt"