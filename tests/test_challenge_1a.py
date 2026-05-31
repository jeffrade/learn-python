import pytest

from solutions.challenge_1a import Vector


@pytest.mark.challenge("1A")
def test_repr() -> None:
    assert repr(Vector(1.0, 2.0)) == "Vector(1.0, 2.0)"


@pytest.mark.challenge("1A")
def test_add() -> None:
    assert Vector(1.0, 2.0) + Vector(3.0, 4.0) == Vector(4.0, 6.0)


@pytest.mark.challenge("1A")
def test_eq_and_neq() -> None:
    assert Vector(1.0, 2.0) == Vector(1.0, 2.0)
    assert Vector(1.0, 2.0) != Vector(1.0, 3.0)


@pytest.mark.challenge("1A")
def test_slots_block_new_attrs() -> None:
    v = Vector(1.0, 2.0)
    assert not hasattr(v, "__dict__")
    with pytest.raises(AttributeError):
        v.z = 3.0  # type: ignore[attr-defined]
