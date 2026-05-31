"""Module 7A — retry_call: run a callable, retrying on a given exception.

Reworded from a @contextmanager: a `with` block cannot re-run itself, so retry
is modeled as a callable wrapper. Exponential backoff via time.sleep(2 ** attempt).
"""

from collections.abc import Callable
from typing import TypeVar

R = TypeVar("R")


def retry_call(
    func: Callable[[], R], *, exception: type[BaseException], attempts: int
) -> R:
    raise NotImplementedError
