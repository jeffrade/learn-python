import pytest

from solutions.challenge_2b import two_card_hands


@pytest.mark.challenge("2B")
def test_count_and_membership() -> None:
    hands = two_card_hands(["A", "K", "Q", "J", "10"])
    assert len(hands) == 10
    assert hands[0] == ("A", "K")
    assert ("Q", "10") in hands
