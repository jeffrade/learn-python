import pytest

from solutions.challenge_3a import repeat


@pytest.mark.challenge("3A")
def test_repeat_returns_list_of_results() -> None:
    @repeat(times=3)
    def greet(name: str) -> str:
        return f"Hello, {name}!"

    assert greet("Alice") == ["Hello, Alice!", "Hello, Alice!", "Hello, Alice!"]


@pytest.mark.challenge("3A")
def test_repeat_zero_times() -> None:
    @repeat(times=0)
    def f() -> int:
        return 42

    assert f() == []


@pytest.mark.challenge("3A")
def test_repeat_one_time() -> None:
    @repeat(times=1)
    def f() -> int:
        return 7

    assert f() == [7]


@pytest.mark.challenge("3A")
def test_repeat_forwards_args() -> None:
    @repeat(times=2)
    def add(x: int, y: int) -> int:
        return x + y

    assert add(3, 4) == [7, 7]
