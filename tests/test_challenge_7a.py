import pytest

from conftest import Clock
from solutions.challenge_7a import retry_call


@pytest.mark.challenge("7A")
def test_succeeds_after_retries(fake_clock: Clock) -> None:
    state = {"n": 0}

    def flaky() -> str:
        state["n"] += 1
        if state["n"] < 3:
            raise ValueError("not yet")
        return "ok"

    assert retry_call(flaky, exception=ValueError, attempts=5) == "ok"
    assert state["n"] == 3


@pytest.mark.challenge("7A")
def test_reraises_after_exhausting(fake_clock: Clock) -> None:
    def always_fail() -> str:
        raise ValueError("nope")

    with pytest.raises(ValueError):
        retry_call(always_fail, exception=ValueError, attempts=3)
