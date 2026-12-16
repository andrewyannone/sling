import paths
from hypothesis import given, strategies as st


@given(typed_path=st.text())
def test_fuzz_expand_path(typed_path: str) -> None:
    paths.expand_path(typed_path=typed_path)
