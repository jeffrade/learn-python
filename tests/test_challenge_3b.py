import pytest

from solutions.challenge_3b import Person


@pytest.mark.challenge("3B")
def test_valid_assignment() -> None:
    p = Person("Ann", 30)
    assert p.name == "Ann"
    assert p.age == 30


@pytest.mark.challenge("3B")
def test_wrong_type_raises() -> None:
    with pytest.raises(TypeError):
        Person("Ann", "thirty")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Person(123, 30)  # type: ignore[arg-type]
