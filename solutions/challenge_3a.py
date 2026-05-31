"""Module 3A — @rate_limit(calls_per_second=N) decorator.

Raises RuntimeError if the wrapped function is called more than N times
within a rolling one-second window. Uses time.time().
"""

from collections.abc import Callable
from typing import Any


def rate_limit(
    calls_per_second: int,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    raise NotImplementedError
