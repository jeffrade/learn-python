"""Challenge 6B — CPU-bound primality check used with ProcessPoolExecutor.

Write is_prime(n) that returns True if n is prime, False otherwise.
The test exercises it both directly and via ProcessPoolExecutor.

Requirements:
- is_prime(n) returns bool
- Correct for all non-negative integers (0 and 1 are not prime)
- Efficient enough for n up to ~10,000,000 (trial division up to sqrt(n) suffices)
- Must be importable at module level so ProcessPoolExecutor can pickle it

Examples:
    is_prime(2)        # True
    is_prime(7)        # True
    is_prime(1_000_003) # True  (a large prime)
    is_prime(0)        # False
    is_prime(1)        # False
    is_prime(4)        # False

Verify: uv run pytest tests/test_challenge_6b.py
"""


def is_prime(n: int) -> bool:
    raise NotImplementedError
