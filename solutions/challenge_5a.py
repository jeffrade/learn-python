"""Challenge 5A — generic Result[T] class holding either a value or an error string.

Implement Result[T] (no third-party library) using Generic[T] and TypeVar.
The class must have three methods:

  Result.ok(value)    — classmethod; wraps a success value of type T
  Result.err(message) — classmethod; wraps an error string
  result.unwrap()     — returns the value if ok; raises ValueError if error

Requirements:
- Result.ok(value).unwrap() returns value
- Result.err("boom").unwrap() raises ValueError (message should contain the error text)
- Result[int] and Result[str] are valid type annotations (Generic[T])
- ok and err are classmethods returning Result[T]
- Internal state is up to you (e.g., _value/_error fields)

Examples:
    r = Result.ok(42)
    r.unwrap()              # 42

    e = Result.err("not found")
    e.unwrap()              # raises ValueError: "not found"

    Result.ok("hello").unwrap()  # "hello"

Verify: uv run pytest tests/test_challenge_5a.py
"""

from typing import Generic, TypeVar

T = TypeVar("T")


class Result(Generic[T]):
    @classmethod
    def ok(cls, value: T) -> "Result[T]":
        raise NotImplementedError

    @classmethod
    def err(cls, message: str) -> "Result[T]":
        raise NotImplementedError

    def unwrap(self) -> T:
        raise NotImplementedError
