"""Challenge 8B — type-dispatching serialize() using functools.singledispatch.

singledispatch picks an implementation based on the type of the first argument
(Java: like method overloading by parameter type — but for standalone functions,
resolved at runtime instead of compile time).

The base @singledispatch function is already defined — it raises TypeError for
unknown types. Register type-specific implementations for: int, float, str,
list, and dict.

Requirements:
- serialize(42)          → 42     (int returned as-is)
- serialize(3.14)        → 3.14   (float returned as-is)
- serialize("hi")        → "hi"   (str returned as-is)
- serialize([1, "a"])    → [serialize(1), serialize("a")]  (recursive)
- serialize({"k": [1]})  → {serialize("k"): serialize([1])}  (recursive)
- serialize(object())    → raises TypeError("Cannot serialize object")
- Use @serialize.register(T) for each supported type — no isinstance chains

Examples:
    serialize(1)                  # 1
    serialize([1, 2.0, "x"])      # [1, 2.0, "x"]
    serialize({"a": [1, 2]})      # {"a": [1, 2]}
    serialize(None)               # raises TypeError

Verify: uv run pytest tests/test_challenge_8b.py
"""

from functools import singledispatch
from typing import Any


@singledispatch
def serialize(obj: Any) -> Any:  # noqa: ANN401
    raise TypeError(f"Cannot serialize {type(obj).__name__}")
