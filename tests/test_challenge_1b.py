import pytest

from solutions.challenge_1b import safe_append


@pytest.mark.challenge("1B")
def test_independent_lists() -> None:
    a = safe_append(1)
    b = safe_append(2)
    c = safe_append(3)
    assert a == [1]
    assert b == [2]
    assert c == [3]


@pytest.mark.challenge("1B")
def test_appends_to_given_list() -> None:
    assert safe_append(9, [1, 2]) == [1, 2, 9]
