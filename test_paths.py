from paths import expand_path
from pathlib import Path

def test_path_without_tilde_stays_the_same():
    assert expand_path("photos/test.txt") == Path("photos/test.txt")