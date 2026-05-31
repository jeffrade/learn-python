"""Module 3B — TypedAttr descriptor enforcing a type on set."""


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
