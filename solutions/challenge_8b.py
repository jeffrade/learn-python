"""Module 8B — singledispatch serialize(obj)."""

from functools import singledispatch
from typing import Any


@singledispatch
def serialize(obj: Any) -> Any:  # noqa: ANN401
    raise TypeError(f"Cannot serialize {type(obj).__name__}")
