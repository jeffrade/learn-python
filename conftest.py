"""Shared pytest fixtures for study-guide challenge tests."""

import time

import pytest


@pytest.fixture
def fake_clock(monkeypatch: pytest.MonkeyPatch) -> "Clock":
    """Deterministic, controllable clock. Patches time.time and time.sleep so
    rate-limit / retry-backoff challenges run instantly and reproducibly."""
    clock = Clock()
    monkeypatch.setattr(time, "time", clock.time)
    monkeypatch.setattr(time, "sleep", clock.sleep)
    return clock


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def time(self) -> float:
        return self.now

    def advance(self, dt: float) -> None:
        self.now += dt

    def sleep(self, dt: float) -> None:
        self.now += dt
