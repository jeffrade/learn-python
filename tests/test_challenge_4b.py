import pytest

from solutions.challenge_4b import RegistryMeta


@pytest.mark.challenge("4B")
def test_subclasses_auto_register() -> None:
    class Plugin(metaclass=RegistryMeta):
        pass

    class Alpha(Plugin):
        pass

    class Beta(Plugin):
        pass

    assert "Alpha" in RegistryMeta.registry
    assert "Beta" in RegistryMeta.registry
    assert RegistryMeta.registry["Alpha"] is Alpha
    assert "Plugin" not in RegistryMeta.registry  # base not registered
