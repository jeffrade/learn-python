"""Module 1A — 2D float vector. See python3_study_day.md."""


class Vector:
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def __add__(self, other: "Vector") -> "Vector":
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError
