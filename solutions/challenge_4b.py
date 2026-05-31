"""Module 4B — RegistryMeta metaclass that auto-registers subclasses by name."""


class RegistryMeta(type):
    registry: dict[str, type] = {}

    def __init__(
        cls, name: str, bases: tuple[type, ...], namespace: dict[str, object]
    ) -> None:
        super().__init__(name, bases, namespace)
        raise NotImplementedError
