"""Challenge 1A — 2D float vector with __slots__, __repr__, __add__, __eq__.

Implement a class Vector with float x and y attributes that:
- Uses __slots__ = ('x', 'y') to eliminate the per-instance __dict__
  (Java: like a class with only fixed declared fields — no dynamic attributes)
- __repr__ returns 'Vector(x, y)' reflecting the float values (e.g. 'Vector(1.0, 2.0)')
- __add__ returns a new Vector whose components are the element-wise sum
- __eq__ compares component-wise (True only when both x and y match)

Constraints:
- __add__ only needs to handle Vector + Vector (other is always a Vector)
- __eq__ must return False (not NotImplemented) when other is not a Vector

Examples:
    v1 = Vector(1.0, 2.0)
    v2 = Vector(3.0, 4.0)
    repr(v1)               # 'Vector(1.0, 2.0)'
    v1 + v2                # Vector(4.0, 6.0)
    v1 == Vector(1.0, 2.0) # True
    v1 == v2               # False

Verify: uv run pytest tests/test_challenge_1a.py
"""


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
