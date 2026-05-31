import pytest

from solutions.challenge_5b import Config, Serializable


@pytest.mark.challenge("5B")
def test_roundtrip() -> None:
    c = Config(host="h", port=8080)
    d = c.to_dict()
    assert d == {"host": "h", "port": 8080}
    assert Config.from_dict(d) == c


@pytest.mark.challenge("5B")
def test_satisfies_protocol() -> None:
    assert isinstance(Config(host="h", port=1), Serializable)
