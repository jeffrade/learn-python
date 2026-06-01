"""Challenge 3A — @repeat(times=N) decorator factory.

Write a decorator factory repeat(times) that calls the decorated function
times times on each invocation and returns a list of all return values.

Structure (three layers):
  repeat(times) → decorator(func) → wrapper(*args, **kwargs)

Requirements:
- repeat(times=0) → always returns []
- repeat(times=1) → returns [result]
- repeat(times=N) → returns list of N results in order
- Forwards all positional and keyword arguments to the wrapped function each call
- Preserves the wrapped function's metadata (use functools.wraps)

Examples:
    @repeat(times=3)
    def greet(name: str) -> str:
        return f"Hello, {name}!"

    greet("Alice")  # ["Hello, Alice!", "Hello, Alice!", "Hello, Alice!"]

    @repeat(times=0)
    def noop() -> str:
        return "x"

    noop()  # []

Verify: uv run pytest tests/test_challenge_3a.py
"""

from collections.abc import Callable
from typing import Any


def repeat(times: int) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    raise NotImplementedError
