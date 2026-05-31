import pytest

from solutions.challenge_6b import is_prime


@pytest.mark.challenge("6B")
@pytest.mark.parametrize(
    "n,expected",
    [
        (0, False),
        (1, False),
        (2, True),
        (3, True),
        (4, False),
        (17, True),
        (1_299_709, True),  # the 100,000th prime
        (1_299_710, False),  # even
    ],
)
def test_is_prime(n: int, expected: bool) -> None:
    assert is_prime(n) is expected
