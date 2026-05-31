import pytest

from solutions.challenge_5a import Result


@pytest.mark.challenge("5A")
def test_ok_unwrap() -> None:
    assert Result.ok(42).unwrap() == 42


@pytest.mark.challenge("5A")
def test_err_unwrap_raises() -> None:
    with pytest.raises(ValueError):
        Result.err("boom").unwrap()
