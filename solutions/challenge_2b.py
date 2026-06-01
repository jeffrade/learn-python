"""Challenge 2B — all 2-card hands using itertools (no explicit loops).

Write two_card_hands(ranks) that returns every unique 2-card hand (order
irrelevant) from the given list of rank strings. Implement using only itertools
— no for/while loops allowed.

Requirements:
- Returns a list of (rank1, rank2) tuples
- Order within a tuple must match order in ranks (earlier rank first)
- Each pair appears exactly once (combinations, not permutations)
- Input list may have any length; empty or single-element → []

Examples:
    two_card_hands(['A', 'K', 'Q', 'J', '10'])
    # [('A','K'), ('A','Q'), ('A','J'), ('A','10'),
    #  ('K','Q'), ('K','J'), ('K','10'),
    #  ('Q','J'), ('Q','10'), ('J','10')]  — 10 hands total

    two_card_hands(['A', 'K'])  # [('A', 'K')]
    two_card_hands(['A'])       # []

Verify: uv run pytest tests/test_challenge_2b.py
"""


def two_card_hands(ranks: list[str]) -> list[tuple[str, str]]:
    raise NotImplementedError
