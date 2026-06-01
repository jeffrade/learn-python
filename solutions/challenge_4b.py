"""Challenge 4B — RegistryMeta metaclass that auto-registers every subclass by name.

A metaclass is the "class of a class": its __init__ runs once each time a class
is *defined* (not when instances are created). That makes it a registration
hook (Java: closest to annotation processing / classpath scanning at load time).

Implement a metaclass RegistryMeta (subclass of type) that automatically adds
each subclass of the base Plugin class to a class-level registry dict keyed by
class name. The base Plugin class itself must NOT appear in the registry.

Structure:
  class RegistryMeta(type):
      registry: dict[str, type] = {}
      def __init__(cls, name, bases, namespace): ...

  class Plugin(metaclass=RegistryMeta): ...

  class AudioPlugin(Plugin): ...   # auto-registered
  class VideoPlugin(Plugin): ...   # auto-registered

Requirements:
- RegistryMeta.registry['AudioPlugin'] is AudioPlugin  → True
- RegistryMeta.registry['VideoPlugin'] is VideoPlugin  → True
- Plugin itself is NOT in registry (only subclasses register)
- Registration happens automatically at class-definition time (no manual call)

Tip: the base Plugin is defined with empty `bases`; its subclasses have
non-empty `bases`. Use that to skip registering the base class.

Examples:
    class AudioPlugin(Plugin): pass
    class VideoPlugin(Plugin): pass

    'AudioPlugin' in RegistryMeta.registry  # True
    'VideoPlugin' in RegistryMeta.registry  # True
    'Plugin' in RegistryMeta.registry       # False

Verify: uv run pytest tests/test_challenge_4b.py
"""


class RegistryMeta(type):
    registry: dict[str, type] = {}

    def __init__(
        cls, name: str, bases: tuple[type, ...], namespace: dict[str, object]
    ) -> None:
        super().__init__(name, bases, namespace)
        raise NotImplementedError
