"""Challenge 2A — running_average generator using send().

Write a generator function running_average() that accepts numeric values via
send() and yields the cumulative mean after each value is received.

Requirements:
- Must be a generator function (uses yield)
- Prime with next(gen) before sending values — this first yield produces 0.0
- Each gen.send(x) yields the running mean of all values received so far
- Handles any sequence of floats/ints

Examples:
    gen = running_average()
    next(gen)       # 0.0  (prime the generator)
    gen.send(10.0)  # 10.0  (mean of [10])
    gen.send(20.0)  # 15.0  (mean of [10, 20])
    gen.send(30.0)  # 20.0  (mean of [10, 20, 30])

Verify: uv run pytest tests/test_challenge_2a.py
"""

from collections.abc import Generator


def running_average() -> Generator[float, float, None]:
    raise NotImplementedError
    yield 0.0  # makes this a generator function
