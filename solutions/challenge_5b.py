"""Challenge 5B — Serializable Protocol implemented by a Config dataclass.

Define a Protocol called Serializable with two methods:
  to_dict() -> dict[str, Any]
  from_dict(d: dict[str, Any]) -> Self  (classmethod)

Then implement the protocol on a Config dataclass with host: str and port: int.
No inheritance from Serializable is needed — Python Protocols are structural
(a class satisfies the protocol by having the right methods, not by inheriting).
Java: like an interface, but with no `implements` clause — matching is by shape
(duck typing), checked by the type checker and, here, at runtime.

Requirements:
- Serializable is decorated with @runtime_checkable so isinstance() works
- Config.to_dict() returns {'host': ..., 'port': ...}
- Config.from_dict({'host': 'localhost', 'port': 8080}) returns a Config instance
- isinstance(Config('x', 1), Serializable) is True (runtime check)
- Config satisfies the protocol without inheriting from it

Examples:
    cfg = Config(host='localhost', port=8080)
    cfg.to_dict()                         # {'host': 'localhost', 'port': 8080}
    Config.from_dict({'host': 'x', 'port': 9}) # Config(host='x', port=9)
    isinstance(cfg, Serializable)         # True

Verify: uv run pytest tests/test_challenge_5b.py
"""

from dataclasses import dataclass
from typing import Any, Protocol, Self, runtime_checkable


@runtime_checkable
class Serializable(Protocol):
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Self: ...


@dataclass
class Config:
    host: str
    port: int

    def to_dict(self) -> dict[str, Any]:
        raise NotImplementedError

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Self:
        raise NotImplementedError
