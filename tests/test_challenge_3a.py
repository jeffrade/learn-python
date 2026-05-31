import pytest

from conftest import Clock
from solutions.challenge_3a import rate_limit


@pytest.mark.challenge("3A")
def test_allows_up_to_limit_then_raises(fake_clock: Clock) -> None:
    @rate_limit(calls_per_second=2)
    def f() -> str:
        return "ok"

    assert f() == "ok"
    assert f() == "ok"
    with pytest.raises(RuntimeError):
        f()


@pytest.mark.challenge("3A")
def test_window_resets_after_one_second(fake_clock: Clock) -> None:
    @rate_limit(calls_per_second=1)
    def f() -> str:
        return "ok"

    assert f() == "ok"
    fake_clock.advance(1.1)
    assert f() == "ok"
