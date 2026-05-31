"""Module 5A — generic Result[T] holding a value or an error string."""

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
