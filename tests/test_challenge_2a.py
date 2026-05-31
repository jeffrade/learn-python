import pytest

from solutions.challenge_2a import running_average


@pytest.mark.challenge("2A")
def test_running_mean_sequence() -> None:
    gen = running_average()
    assert next(gen) == 0.0
    assert gen.send(10) == 10.0
    assert gen.send(20) == 15.0
    assert gen.send(30) == 20.0
