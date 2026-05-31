import pytest

from solutions.challenge_9b import parse_log_line


@pytest.mark.challenge("9B")
def test_parses_valid_line() -> None:
    assert parse_log_line("2024-01-15 10:30:00 ERROR disk full") == {
        "date": "2024-01-15",
        "time": "10:30:00",
        "level": "ERROR",
        "message": "disk full",
    }


@pytest.mark.challenge("9B")
def test_returns_none_on_no_match() -> None:
    assert parse_log_line("garbage") is None
