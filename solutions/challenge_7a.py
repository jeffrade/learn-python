"""Challenge 7A — retry_call: call func(), retry on exception with exponential backoff.

Write retry_call(func, *, exception, attempts) that:
- Calls func() (a zero-argument callable) up to `attempts` times
- Retries when func() raises the given exception type
- Sleeps time.sleep(2 ** attempt) between attempts (attempt 0 → sleep 1s on failure,
  attempt 1 → sleep 2s, etc.)
- Re-raises the exception after the final failed attempt
- Returns the result of func() on the first success

Note: a @contextmanager cannot re-run its with block, so retry is a callable
wrapper — not a context manager. That's the key lesson here.

Requirements:
- exception is the exact exception type to catch (e.g. ValueError)
- attempts=1 means one try, no retries (raises on first failure)
- On success, returns func()'s return value immediately
- Does NOT catch exceptions other than the specified type

Examples:
    call_count = 0
    def flaky():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise ValueError("not yet")
        return "ok"

    retry_call(flaky, exception=ValueError, attempts=3)  # "ok"
    # (called 3 times, succeeded on attempt 3)

    def always_fails() -> str:
        raise ValueError("nope")

    retry_call(always_fails, exception=ValueError, attempts=1)
    # raises ValueError (one attempt, no retry)

Verify: uv run pytest tests/test_challenge_7a.py
"""

from collections.abc import Callable
from typing import TypeVar

R = TypeVar("R")


def retry_call(
    func: Callable[[], R], *, exception: type[BaseException], attempts: int
) -> R:
    raise NotImplementedError
