"""Module 2A — running_average generator.

Prime with next() (yields 0.0). Each send(x) yields the new running mean.
"""

from collections.abc import Generator


def running_average() -> Generator[float, float, None]:
    raise NotImplementedError
    yield 0.0  # unreachable; makes this a generator function
