import pytest

from solutions.challenge_8b import serialize


@pytest.mark.challenge("8B")
def test_scalars() -> None:
    assert serialize(5) == 5
    assert serialize(3.5) == 3.5
    assert serialize("hi") == "hi"


@pytest.mark.challenge("8B")
def test_list_and_dict() -> None:
    assert serialize([1, "a"]) == [1, "a"]
    assert serialize({"k": 2}) == {"k": 2}


@pytest.mark.challenge("8B")
def test_unknown_raises() -> None:
    with pytest.raises(TypeError):
        serialize(object())
