"""Challenge 3B — TypedAttr descriptor that enforces a type on attribute set.

A descriptor is a reusable attribute with custom get/set logic, shared across
instances (Java: like a JavaBean property with a hand-written getter/setter,
but defined once and attached to many fields).

Implement a descriptor TypedAttr that:
- Is initialized with the expected type: TypedAttr(str) or TypedAttr(int)
- Uses __set_name__ to record which attribute name it manages
- __set__ raises TypeError if the assigned value is not an instance of expected_type
- __get__ returns the stored value (return None if it was never set)
- Stores values in the instance's __dict__ (keyed by self.name) to avoid recursion

Then demonstrate it on a Person class with:
  name = TypedAttr(str)
  age  = TypedAttr(int)

Requirements:
- p.name = "Alice"   → OK
- p.name = 42        → raises TypeError
- p.age  = 30        → OK
- p.age  = "thirty"  → raises TypeError

Examples:
    p = Person("Alice", 30)
    p.name              # "Alice"
    p.age               # 30
    p.name = 99         # raises TypeError

Verify: uv run pytest tests/test_challenge_3b.py
"""


class TypedAttr:
    def __init__(self, expected_type: type) -> None:
        self.expected_type = expected_type
        self.name = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name

    def __get__(self, obj: object, objtype: type | None = None) -> object:
        raise NotImplementedError

    def __set__(self, obj: object, value: object) -> None:
        raise NotImplementedError


class Person:
    name = TypedAttr(str)
    age = TypedAttr(int)

    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age
