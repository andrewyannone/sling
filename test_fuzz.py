from hypothesis import given
from hypothesis import strategies as st

import paths


@given(typed_path=st.text())
def test_fuzz_expand_path(typed_path: str) -> None:
    paths.expand_path(typed_path=typed_path)
