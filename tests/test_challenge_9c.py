import pytest

from solutions.challenge_9c import normalize_timestamp


@pytest.mark.challenge("9C")
def test_normalize() -> None:
    assert normalize_timestamp("2024-01-15 10:30", 2) == "2024-01-15T12:30:00+00:00"
