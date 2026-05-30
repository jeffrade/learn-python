# Study Guide pytest-Verification Redesign — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **GIT NOTE (project rule):** This repo's CLAUDE.md forbids the agent from running any git write command (`add`/`commit`/etc.). Every "Commit" step below is a **checkpoint for the human user to run**. The agent stages nothing; it pauses and tells the user what to commit.

**Goal:** Replace non-deterministic CC verification with pytest-verified challenges (pre-written stub + test) for 22 deterministic challenges, plus fixed acceptance-criteria checklists for the 17 app/process challenges, and remove numeric scoring in favor of a pass/fail completion count.

**Architecture:** Flat per-challenge `solutions/challenge_XX.py` (stub: signature + `raise NotImplementedError`) paired with `tests/test_challenge_XX.py` (pre-written, imports the stub, asserts hardcoded values). Shared `conftest.py` provides a `fake_clock` fixture (timing challenges) and relies on pytest's built-in `tmp_path` (filesystem challenges). Async challenges use `asyncio_mode = "auto"` + `httpx.MockTransport`. The guide (`python3_study_day.md`) gains per-challenge verdict callouts (🧪 pytest-verified / 👁 CC-verified), 17 `## Acceptance` checklists, and loses the scoring tables.

**Tech Stack:** Python 3.11, pytest, pytest-asyncio, httpx (MockTransport), pydantic v2, mypy strict, uv.

**Spec:** `docs/superpowers/specs/2026-05-30-pytest-test-redesign-design.md`

---

## Session Handoff & Resume State

> **This section is the single source of truth for resuming. It assumes zero conversation context.**

**Status as of 2026-05-30:** Plan approved by user. **Nothing implemented yet.** Start at Task 1.

**Execution mode chosen:** INLINE, with the user committing at each `USER COMMIT` step (the agent must not run git writes — project/global rule). Resume by working this plan top-to-bottom; the recommended sub-skill is `superpowers:executing-plans`.

**How to resume (fresh or compacted session):**
1. Read this plan and the spec (paths above). They contain every decision, signature, test, and reference solution — no other context is needed.
2. Determine progress by inspecting the repo, not memory:
   - `ls solutions/challenge_*.py 2>/dev/null | wc -l` and `ls tests/test_challenge_*.py 2>/dev/null | wc -l` — how many of the 22 pairs exist.
   - `grep -c "pytest-verified" python3_study_day.md` (target 22) and `grep -c "Acceptance:" python3_study_day.md` (target 17) — guide-edit progress.
   - `grep -q "markers" pyproject.toml` — Task 1 done?
   - `ls conftest.py 2>/dev/null` — Task 2 done?
   - `ls vector.py safe_append.py 2>/dev/null` — if absent, Task 3 migration done.
3. Pick up at the first task whose artifacts are missing/incomplete.

**Offline note (user is relocating / may be offline):** Execution only needs `uv run pytest` and `uv run mypy`. The project `.venv` is already populated from Module 0 (uv 0.9.17, Python 3.11.14; pytest, httpx 0.28.1, pydantic 2.13.4, fastapi 0.136.3, mypy, ruff, pytest-asyncio all installed). These run offline. **Do NOT run `uv add`** (needs network) — no new dependencies are required by this plan. If `uv run` attempts a network sync, pass `--offline`.

**Git rule:** The agent must NEVER run git write commands (`add`/`commit`/`rm`/etc.). Every `USER COMMIT` step is for the human to run. The agent creates/edits/deletes files with its own tools and pauses for the user to commit.

**Reworded challenges (decided this session, override the old "no content change" rule):** 2B → `two_card_hands`, 7A → `retry_call` (was a `@contextmanager`), 7B → `describe_payment_error` returns a string (was `print`). 6A is pytest-verified with structure-only assertions. Full rationale in the spec.

---

## File Structure

```
learn-python/
├── python3_study_day.md          # MODIFY: callouts, acceptance blocks, scoring removal, reworded 2B/7A/7B
├── pyproject.toml                # MODIFY: register `challenge` marker
├── conftest.py                   # CREATE: fake_clock fixture
├── solutions/
│   ├── __init__.py               # CREATE (empty)
│   └── challenge_<id>.py          # CREATE: 22 stubs
├── tests/
│   ├── __init__.py               # CREATE (empty)
│   └── test_challenge_<id>.py     # CREATE: 22 tests
├── vector.py                     # DELETE (migrated to solutions/challenge_1a.py)
└── safe_append.py                # DELETE (migrated to solutions/challenge_1b.py)
```

22 pytest challenge IDs: `1a 1b 2a 2b 3a 3b 4a 4b 5a 5b 6a 6b 7a 7b 8b 9a 9b 9c 9e 12b 12c 12d`.

**Validation protocol (every challenge):** write stub → write test → run test (FAIL, unimplemented) → paste the reference solution into the stub → run test (PASS) → revert stub to `raise NotImplementedError` → run test (FAIL again) → that confirms the test actually gates the solution. Reference solutions are NOT shipped — they live only in this plan as the build-time check.

---

## Task 1: Scaffolding — directories, packages, pytest marker

**Files:**
- Create: `solutions/__init__.py`, `tests/__init__.py`
- Modify: `pyproject.toml`

- [ ] **Step 1: Create package dirs**

```bash
mkdir -p solutions tests
touch solutions/__init__.py tests/__init__.py
```

- [ ] **Step 2: Register the `challenge` marker in pyproject.toml**

Replace the existing `[tool.pytest.ini_options]` block (currently just `asyncio_mode = "auto"`) with:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
markers = [
    "challenge: tags a study-guide challenge test by its ID (e.g. 1A)",
]
```

- [ ] **Step 3: Verify marker registered (no warnings)**

Run: `uv run pytest --markers | grep challenge`
Expected: prints the `@pytest.mark.challenge` line.

- [ ] **Step 4: USER COMMIT**

Tell the user to run:
```bash
git add solutions/__init__.py tests/__init__.py pyproject.toml
git commit -m "chore: scaffold solutions/ + tests/ and register challenge marker"
```

---

## Task 2: Shared fixtures — `conftest.py`

**Files:**
- Create: `conftest.py`

- [ ] **Step 1: Write conftest.py**

```python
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
```

- [ ] **Step 2: Verify it imports (collection succeeds)**

Run: `uv run pytest --collect-only -q`
Expected: no collection errors (0 tests yet is fine).

- [ ] **Step 3: USER COMMIT**

```bash
git add conftest.py
git commit -m "test: add fake_clock fixture for timing challenges"
```

---

## Task 3: Module 1 challenges (1A Vector, 1B safe_append) + migrate root files

**Files:**
- Create: `solutions/challenge_1a.py`, `tests/test_challenge_1a.py`
- Create: `solutions/challenge_1b.py`, `tests/test_challenge_1b.py`
- Delete: `vector.py`, `safe_append.py`

- [ ] **Step 1: Write stub `solutions/challenge_1a.py`**

```python
"""Module 1A — 2D float vector. See python3_study_day.md."""


class Vector:
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def __add__(self, other: "Vector") -> "Vector":
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError
```

- [ ] **Step 2: Write test `tests/test_challenge_1a.py`**

```python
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
```

- [ ] **Step 3: Run — expect FAIL**

Run: `uv run pytest tests/test_challenge_1a.py -q`
Expected: FAIL (`NotImplementedError`).

- [ ] **Step 4: Validate with reference solution**

Temporarily replace the stub body with:
```python
class Vector:
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Vector({self.x}, {self.y})"

    def __add__(self, other: "Vector") -> "Vector":
        return Vector(self.x + other.x, self.y + other.y)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x == other.x and self.y == other.y
```
Run: `uv run pytest tests/test_challenge_1a.py -q` → expect PASS. Then revert to the Step 1 stub and re-run → expect FAIL.

- [ ] **Step 5: Write stub `solutions/challenge_1b.py`**

```python
"""Module 1B — safe_append without the mutable-default bug."""


def safe_append(val: object, lst: list | None = None) -> list:
    raise NotImplementedError
```

- [ ] **Step 6: Write test `tests/test_challenge_1b.py`**

```python
import pytest

from solutions.challenge_1b import safe_append


@pytest.mark.challenge("1B")
def test_independent_lists() -> None:
    a = safe_append(1)
    b = safe_append(2)
    c = safe_append(3)
    assert a == [1]
    assert b == [2]
    assert c == [3]


@pytest.mark.challenge("1B")
def test_appends_to_given_list() -> None:
    assert safe_append(9, [1, 2]) == [1, 2, 9]
```

- [ ] **Step 7: Run — expect FAIL, then validate**

Run: `uv run pytest tests/test_challenge_1b.py -q` → FAIL.
Reference solution:
```python
def safe_append(val: object, lst: list | None = None) -> list:
    if lst is None:
        lst = []
    lst.append(val)
    return lst
```
Paste → PASS. Revert → FAIL.

- [ ] **Step 8: Delete migrated root files**

```bash
rm vector.py safe_append.py
```

- [ ] **Step 9: USER COMMIT**

```bash
git add solutions/challenge_1a.py tests/test_challenge_1a.py \
        solutions/challenge_1b.py tests/test_challenge_1b.py
git rm vector.py safe_append.py
git commit -m "test: pytest-verify Module 1 (1A Vector, 1B safe_append); migrate root solutions"
```

---

## Task 4: Module 2 challenges (2A running_average, 2B two_card_hands)

**Files:**
- Create: `solutions/challenge_2a.py`, `tests/test_challenge_2a.py`
- Create: `solutions/challenge_2b.py`, `tests/test_challenge_2b.py`

- [ ] **Step 1: Write stub `solutions/challenge_2a.py`**

```python
"""Module 2A — running_average generator.

Prime with next() (yields 0.0). Each send(x) yields the new running mean.
"""
from collections.abc import Generator


def running_average() -> Generator[float, float, None]:
    raise NotImplementedError
    yield 0.0  # unreachable; makes this a generator function
```

- [ ] **Step 2: Write test `tests/test_challenge_2a.py`**

```python
import pytest

from solutions.challenge_2a import running_average


@pytest.mark.challenge("2A")
def test_running_mean_sequence() -> None:
    gen = running_average()
    assert next(gen) == 0.0
    assert gen.send(10) == 10.0
    assert gen.send(20) == 15.0
    assert gen.send(30) == 20.0
```

- [ ] **Step 3: Run — FAIL, then validate**

Run: `uv run pytest tests/test_challenge_2a.py -q` → FAIL.
Reference:
```python
def running_average():
    total = 0.0
    count = 0
    mean = 0.0
    while True:
        x = yield mean
        total += x
        count += 1
        mean = total / count
```
Paste → PASS. Revert → FAIL.

- [ ] **Step 4: Write stub `solutions/challenge_2b.py`**

```python
"""Module 2B — all 2-card hands (order irrelevant), using itertools."""


def two_card_hands(ranks: list[str]) -> list[tuple[str, str]]:
    raise NotImplementedError
```

- [ ] **Step 5: Write test `tests/test_challenge_2b.py`**

```python
import pytest

from solutions.challenge_2b import two_card_hands


@pytest.mark.challenge("2B")
def test_count_and_membership() -> None:
    hands = two_card_hands(["A", "K", "Q", "J", "10"])
    assert len(hands) == 10
    assert hands[0] == ("A", "K")
    assert ("Q", "10") in hands
```

- [ ] **Step 6: Run — FAIL, then validate**

Reference:
```python
import itertools


def two_card_hands(ranks):
    return list(itertools.combinations(ranks, 2))
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 7: USER COMMIT**

```bash
git add solutions/challenge_2a.py tests/test_challenge_2a.py \
        solutions/challenge_2b.py tests/test_challenge_2b.py
git commit -m "test: pytest-verify Module 2 (2A running_average, 2B two_card_hands)"
```

---

## Task 5: Module 3 challenges (3A rate_limit, 3B TypedAttr)

**Files:**
- Create: `solutions/challenge_3a.py`, `tests/test_challenge_3a.py`
- Create: `solutions/challenge_3b.py`, `tests/test_challenge_3b.py`

- [ ] **Step 1: Write stub `solutions/challenge_3a.py`**

```python
"""Module 3A — @rate_limit(calls_per_second=N) decorator.

Raises RuntimeError if the wrapped function is called more than N times
within a rolling one-second window. Uses time.time().
"""
from collections.abc import Callable
from typing import Any


def rate_limit(calls_per_second: int) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    raise NotImplementedError
```

- [ ] **Step 2: Write test `tests/test_challenge_3a.py`**

```python
import pytest

from solutions.challenge_3a import rate_limit


@pytest.mark.challenge("3A")
def test_allows_up_to_limit_then_raises(fake_clock) -> None:
    @rate_limit(calls_per_second=2)
    def f() -> str:
        return "ok"

    assert f() == "ok"
    assert f() == "ok"
    with pytest.raises(RuntimeError):
        f()


@pytest.mark.challenge("3A")
def test_window_resets_after_one_second(fake_clock) -> None:
    @rate_limit(calls_per_second=1)
    def f() -> str:
        return "ok"

    assert f() == "ok"
    fake_clock.advance(1.1)
    assert f() == "ok"
```

- [ ] **Step 3: Run — FAIL, then validate**

Reference:
```python
import time
from collections import deque
from functools import wraps


def rate_limit(calls_per_second):
    def decorator(func):
        calls: deque[float] = deque()

        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            while calls and now - calls[0] >= 1.0:
                calls.popleft()
            if len(calls) >= calls_per_second:
                raise RuntimeError("rate limit exceeded")
            calls.append(now)
            return func(*args, **kwargs)

        return wrapper

    return decorator
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: Write stub `solutions/challenge_3b.py`**

Note: `__init__` and `__set_name__` are pre-filled so the `Person` class body imports cleanly; the user implements `__get__`/`__set__`.

```python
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
```

- [ ] **Step 5: Write test `tests/test_challenge_3b.py`**

```python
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
```

- [ ] **Step 6: Run — FAIL, then validate**

Reference (replace only `__get__`/`__set__`):
```python
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return obj.__dict__.get(self.name)

    def __set__(self, obj, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(f"{self.name} must be {self.expected_type.__name__}")
        obj.__dict__[self.name] = value
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 7: USER COMMIT**

```bash
git add solutions/challenge_3a.py tests/test_challenge_3a.py \
        solutions/challenge_3b.py tests/test_challenge_3b.py
git commit -m "test: pytest-verify Module 3 (3A rate_limit, 3B TypedAttr)"
```

---

## Task 6: Module 4 challenges (4A BankAccount, 4B RegistryMeta)

**Files:**
- Create: `solutions/challenge_4a.py`, `tests/test_challenge_4a.py`
- Create: `solutions/challenge_4b.py`, `tests/test_challenge_4b.py`

- [ ] **Step 1: Write stub `solutions/challenge_4a.py`**

```python
"""Module 4A — BankAccount dataclass with overdraft protection."""
from dataclasses import dataclass


@dataclass
class BankAccount:
    owner: str
    balance: float = 0.0

    def deposit(self, amount: float) -> None:
        raise NotImplementedError

    def withdraw(self, amount: float) -> None:
        raise NotImplementedError
```

- [ ] **Step 2: Write test `tests/test_challenge_4a.py`**

```python
import pytest

from solutions.challenge_4a import BankAccount


@pytest.mark.challenge("4A")
def test_deposit_and_withdraw() -> None:
    acc = BankAccount("Ann")
    acc.deposit(100.0)
    assert acc.balance == 100.0
    acc.withdraw(40.0)
    assert acc.balance == 60.0


@pytest.mark.challenge("4A")
def test_overdraft_raises() -> None:
    acc = BankAccount("Ann", 10.0)
    with pytest.raises(ValueError):
        acc.withdraw(50.0)
```

- [ ] **Step 3: Run — FAIL, then validate**

Reference (method bodies):
```python
    def deposit(self, amount: float) -> None:
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError("overdraft")
        self.balance -= amount
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: Write stub `solutions/challenge_4b.py`**

Note: the solution file defines ONLY the metaclass (so import never triggers its `__init__`). The test defines `Plugin` + subclasses.

```python
"""Module 4B — RegistryMeta metaclass that auto-registers subclasses by name."""


class RegistryMeta(type):
    registry: dict[str, type] = {}

    def __init__(cls, name: str, bases: tuple[type, ...], namespace: dict[str, object]) -> None:
        super().__init__(name, bases, namespace)
        raise NotImplementedError
```

- [ ] **Step 5: Write test `tests/test_challenge_4b.py`**

```python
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
```

- [ ] **Step 6: Run — FAIL, then validate**

Reference:
```python
class RegistryMeta(type):
    registry: dict[str, type] = {}

    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)
        if bases:
            RegistryMeta.registry[name] = cls
```
FAIL (the `class Plugin` line raises in the test until implemented) → paste → PASS → revert → FAIL.

- [ ] **Step 7: USER COMMIT**

```bash
git add solutions/challenge_4a.py tests/test_challenge_4a.py \
        solutions/challenge_4b.py tests/test_challenge_4b.py
git commit -m "test: pytest-verify Module 4 (4A BankAccount, 4B RegistryMeta)"
```

---

## Task 7: Module 5 challenges (5A Result[T], 5B Serializable)

**Files:**
- Create: `solutions/challenge_5a.py`, `tests/test_challenge_5a.py`
- Create: `solutions/challenge_5b.py`, `tests/test_challenge_5b.py`

- [ ] **Step 1: Write stub `solutions/challenge_5a.py`**

```python
"""Module 5A — generic Result[T] holding a value or an error string."""
from typing import Generic, TypeVar

T = TypeVar("T")


class Result(Generic[T]):
    @classmethod
    def ok(cls, value: T) -> "Result[T]":
        raise NotImplementedError

    @classmethod
    def err(cls, message: str) -> "Result[T]":
        raise NotImplementedError

    def unwrap(self) -> T:
        raise NotImplementedError
```

- [ ] **Step 2: Write test `tests/test_challenge_5a.py`**

```python
import pytest

from solutions.challenge_5a import Result


@pytest.mark.challenge("5A")
def test_ok_unwrap() -> None:
    assert Result.ok(42).unwrap() == 42


@pytest.mark.challenge("5A")
def test_err_unwrap_raises() -> None:
    with pytest.raises(ValueError):
        Result.err("boom").unwrap()
```

- [ ] **Step 3: Run — FAIL, then validate**

Reference:
```python
class Result(Generic[T]):
    def __init__(self, value: T | None = None, error: str | None = None) -> None:
        self._value = value
        self._error = error

    @classmethod
    def ok(cls, value):
        return cls(value=value)

    @classmethod
    def err(cls, message):
        return cls(error=message)

    def unwrap(self):
        if self._error is not None:
            raise ValueError(self._error)
        return self._value
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: Write stub `solutions/challenge_5b.py`**

```python
"""Module 5B — Serializable Protocol implemented by a Config dataclass."""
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
```

- [ ] **Step 5: Write test `tests/test_challenge_5b.py`**

```python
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
```

- [ ] **Step 6: Run — FAIL, then validate**

Reference (method bodies):
```python
    def to_dict(self) -> dict[str, Any]:
        return {"host": self.host, "port": self.port}

    @classmethod
    def from_dict(cls, d):
        return cls(host=d["host"], port=d["port"])
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 7: USER COMMIT**

```bash
git add solutions/challenge_5a.py tests/test_challenge_5a.py \
        solutions/challenge_5b.py tests/test_challenge_5b.py
git commit -m "test: pytest-verify Module 5 (5A Result, 5B Serializable)"
```

---

## Task 8: Module 6 challenges (6A download_all, 6B is_prime)

**Files:**
- Create: `solutions/challenge_6a.py`, `tests/test_challenge_6a.py`
- Create: `solutions/challenge_6b.py`, `tests/test_challenge_6b.py`

- [ ] **Step 1: Write stub `solutions/challenge_6a.py`**

```python
"""Module 6A — bounded-concurrency async downloader (simulated)."""


async def download_all(urls: list[str], concurrency: int = 5) -> list[tuple[str, float]]:
    raise NotImplementedError
```

- [ ] **Step 2: Write test `tests/test_challenge_6a.py`**

Structure-only assertions (random timings are not asserted).

```python
import pytest

from solutions.challenge_6a import download_all


@pytest.mark.challenge("6A")
async def test_returns_one_tuple_per_url() -> None:
    urls = [f"u{i}" for i in range(8)]
    results = await download_all(urls, concurrency=3)
    assert len(results) == 8
    assert {u for u, _ in results} == set(urls)
    assert all(isinstance(elapsed, float) and elapsed >= 0 for _, elapsed in results)
```

- [ ] **Step 3: Run — FAIL, then validate**

Reference:
```python
import asyncio
import random
import time


async def download_all(urls, concurrency=5):
    sem = asyncio.Semaphore(concurrency)

    async def fetch(url):
        async with sem:
            t0 = time.perf_counter()
            await asyncio.sleep(random.random() * 0.01)
            return (url, time.perf_counter() - t0)

    return list(await asyncio.gather(*[fetch(u) for u in urls]))
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: Write stub `solutions/challenge_6b.py`**

```python
"""Module 6B — CPU-bound primality test (used with ProcessPoolExecutor in the guide)."""


def is_prime(n: int) -> bool:
    raise NotImplementedError
```

- [ ] **Step 5: Write test `tests/test_challenge_6b.py`**

```python
import pytest

from solutions.challenge_6b import is_prime


@pytest.mark.challenge("6B")
@pytest.mark.parametrize(
    "n,expected",
    [
        (0, False),
        (1, False),
        (2, True),
        (3, True),
        (4, False),
        (17, True),
        (1_299_709, True),   # the 100,000th prime
        (1_299_710, False),  # even
    ],
)
def test_is_prime(n: int, expected: bool) -> None:
    assert is_prime(n) is expected
```

- [ ] **Step 6: Run — FAIL, then validate**

Reference:
```python
def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 7: USER COMMIT**

```bash
git add solutions/challenge_6a.py tests/test_challenge_6a.py \
        solutions/challenge_6b.py tests/test_challenge_6b.py
git commit -m "test: pytest-verify Module 6 (6A download_all, 6B is_prime)"
```

---

## Task 9: Module 7 challenges (7A retry_call, 7B payment hierarchy)

**Files:**
- Create: `solutions/challenge_7a.py`, `tests/test_challenge_7a.py`
- Create: `solutions/challenge_7b.py`, `tests/test_challenge_7b.py`

- [ ] **Step 1: Write stub `solutions/challenge_7a.py`**

```python
"""Module 7A — retry_call: run a callable, retrying on a given exception.

Reworded from a @contextmanager: a `with` block cannot re-run itself, so retry
is modeled as a callable wrapper. Exponential backoff via time.sleep(2 ** attempt).
"""
from collections.abc import Callable
from typing import TypeVar

R = TypeVar("R")


def retry_call(func: Callable[[], R], *, exception: type[BaseException], attempts: int) -> R:
    raise NotImplementedError
```

- [ ] **Step 2: Write test `tests/test_challenge_7a.py`**

```python
import pytest

from solutions.challenge_7a import retry_call


@pytest.mark.challenge("7A")
def test_succeeds_after_retries(fake_clock) -> None:
    state = {"n": 0}

    def flaky() -> str:
        state["n"] += 1
        if state["n"] < 3:
            raise ValueError("not yet")
        return "ok"

    assert retry_call(flaky, exception=ValueError, attempts=5) == "ok"
    assert state["n"] == 3


@pytest.mark.challenge("7A")
def test_reraises_after_exhausting(fake_clock) -> None:
    def always_fail() -> str:
        raise ValueError("nope")

    with pytest.raises(ValueError):
        retry_call(always_fail, exception=ValueError, attempts=3)
```

- [ ] **Step 3: Run — FAIL, then validate**

Reference:
```python
import time


def retry_call(func, *, exception, attempts):
    for attempt in range(attempts):
        try:
            return func()
        except exception:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: Write stub `solutions/challenge_7b.py`**

Reworded: dispatcher returns the message string (was `print`).

```python
"""Module 7B — payment exception hierarchy + dispatcher.

Hierarchy: PaymentError > CardDeclinedError > InsufficientFundsError;
           PaymentError > FraudDetectedError.
describe_payment_error returns a distinct message per type, most-specific first.
"""


class PaymentError(Exception):
    pass


class CardDeclinedError(PaymentError):
    pass


class FraudDetectedError(PaymentError):
    pass


class InsufficientFundsError(CardDeclinedError):
    pass


def describe_payment_error(error: PaymentError) -> str:
    raise NotImplementedError
```

- [ ] **Step 5: Write test `tests/test_challenge_7b.py`**

```python
import pytest

from solutions.challenge_7b import (
    CardDeclinedError,
    FraudDetectedError,
    InsufficientFundsError,
    PaymentError,
    describe_payment_error,
)


@pytest.mark.challenge("7B")
def test_hierarchy() -> None:
    assert issubclass(InsufficientFundsError, CardDeclinedError)
    assert issubclass(CardDeclinedError, PaymentError)
    assert issubclass(FraudDetectedError, PaymentError)


@pytest.mark.challenge("7B")
@pytest.mark.parametrize(
    "error,fragment",
    [
        (InsufficientFundsError(), "insufficient"),
        (CardDeclinedError(), "declined"),
        (FraudDetectedError(), "fraud"),
        (PaymentError(), "payment"),
    ],
)
def test_distinct_messages(error: PaymentError, fragment: str) -> None:
    assert fragment in describe_payment_error(error).lower()
```

- [ ] **Step 6: Run — FAIL, then validate**

Reference (most-specific first):
```python
def describe_payment_error(error):
    if isinstance(error, InsufficientFundsError):
        return "Insufficient funds"
    if isinstance(error, CardDeclinedError):
        return "Card declined"
    if isinstance(error, FraudDetectedError):
        return "Fraud detected"
    if isinstance(error, PaymentError):
        return "Payment error"
    raise TypeError("not a PaymentError")
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 7: USER COMMIT**

```bash
git add solutions/challenge_7a.py tests/test_challenge_7a.py \
        solutions/challenge_7b.py tests/test_challenge_7b.py
git commit -m "test: pytest-verify Module 7 (7A retry_call, 7B payment hierarchy)"
```

---

## Task 10: Module 8 challenge (8B serialize)

**Files:**
- Create: `solutions/challenge_8b.py`, `tests/test_challenge_8b.py`

(8A stays CC-verified — see Task 14 acceptance block.)

- [ ] **Step 1: Write stub `solutions/challenge_8b.py`**

The base function is the unknown-type handler (final behavior); the user registers `int/float/str/list/dict`.

```python
"""Module 8B — singledispatch serialize(obj)."""
from functools import singledispatch
from typing import Any


@singledispatch
def serialize(obj: Any) -> Any:
    raise TypeError(f"Cannot serialize {type(obj).__name__}")
```

- [ ] **Step 2: Write test `tests/test_challenge_8b.py`**

```python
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
```

- [ ] **Step 3: Run — partial FAIL, then validate**

In the stub, `test_unknown_raises` passes but `test_scalars`/`test_list_and_dict` FAIL.
Reference (append after the base function):
```python
@serialize.register
def _(obj: int) -> int:
    return obj


@serialize.register
def _(obj: float) -> float:
    return obj


@serialize.register
def _(obj: str) -> str:
    return obj


@serialize.register
def _(obj: list) -> list:
    return [serialize(item) for item in obj]


@serialize.register
def _(obj: dict) -> dict:
    return {serialize(k): serialize(v) for k, v in obj.items()}
```
All PASS → revert → scalars/list/dict FAIL again.

- [ ] **Step 4: USER COMMIT**

```bash
git add solutions/challenge_8b.py tests/test_challenge_8b.py
git commit -m "test: pytest-verify Module 8 (8B serialize)"
```

---

## Task 11: Module 9 challenges (9A, 9B, 9C, 9E)

**Files:**
- Create: `solutions/challenge_9a.py`, `tests/test_challenge_9a.py`
- Create: `solutions/challenge_9b.py`, `tests/test_challenge_9b.py`
- Create: `solutions/challenge_9c.py`, `tests/test_challenge_9c.py`
- Create: `solutions/challenge_9e.py`, `tests/test_challenge_9e.py`

(9D subprocess stays CC-verified — see Task 14.)

- [ ] **Step 1: Stub + test 9A (`list_python_files`)**

`solutions/challenge_9a.py`:
```python
"""Module 9A — recursive .py file listing, sorted by size descending."""


def list_python_files(root: str) -> list[tuple[str, int]]:
    raise NotImplementedError
```
`tests/test_challenge_9a.py`:
```python
import pytest

from solutions.challenge_9a import list_python_files


@pytest.mark.challenge("9A")
def test_lists_py_files_by_size_desc(tmp_path) -> None:
    (tmp_path / "a.py").write_text("x" * 10)
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.py").write_text("y" * 30)
    (tmp_path / "c.txt").write_text("z" * 50)  # ignored — not .py
    assert list_python_files(str(tmp_path)) == [("b.py", 30), ("a.py", 10)]
```
Reference:
```python
from pathlib import Path


def list_python_files(root):
    files = [(p.name, p.stat().st_size) for p in Path(root).rglob("*.py")]
    return sorted(files, key=lambda t: t[1], reverse=True)
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 2: Stub + test 9B (`parse_log_line`)**

`solutions/challenge_9b.py`:
```python
"""Module 9B — parse 'YYYY-MM-DD HH:MM:SS LEVEL message' into a dict."""


def parse_log_line(line: str) -> dict[str, str] | None:
    raise NotImplementedError
```
`tests/test_challenge_9b.py`:
```python
import pytest

from solutions.challenge_9b import parse_log_line


@pytest.mark.challenge("9B")
def test_parses_valid_line() -> None:
    assert parse_log_line("2024-01-15 10:30:00 ERROR disk full") == {
        "date": "2024-01-15",
        "time": "10:30:00",
        "level": "ERROR",
        "message": "disk full",
    }


@pytest.mark.challenge("9B")
def test_returns_none_on_no_match() -> None:
    assert parse_log_line("garbage") is None
```
Reference:
```python
import re

_PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>INFO|WARN|ERROR) (?P<message>.*)"
)


def parse_log_line(line):
    m = _PATTERN.search(line)
    return m.groupdict() if m else None
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 3: Stub + test 9C (`normalize_timestamp`)**

`solutions/challenge_9c.py`:
```python
"""Module 9C — parse naive timestamp, apply offset, return UTC ISO 8601."""


def normalize_timestamp(s: str, offset_hours: int) -> str:
    raise NotImplementedError
```
`tests/test_challenge_9c.py`:
```python
import pytest

from solutions.challenge_9c import normalize_timestamp


@pytest.mark.challenge("9C")
def test_normalize() -> None:
    assert normalize_timestamp("2024-01-15 10:30", 2) == "2024-01-15T12:30:00+00:00"
```
Reference:
```python
from datetime import datetime, timedelta, timezone


def normalize_timestamp(s, offset_hours):
    dt = datetime.strptime(s, "%Y-%m-%d %H:%M")
    dt = dt + timedelta(hours=offset_hours)
    return dt.replace(tzinfo=timezone.utc).isoformat()
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: Stub + test 9E (`find_dated_files`)**

`solutions/challenge_9e.py`:
```python
"""Module 9E — walk a tree, keep files whose name matches a date regex, newest first."""
from datetime import datetime
from pathlib import Path


def find_dated_files(root: str, pattern: str) -> list[tuple[datetime, Path]]:
    raise NotImplementedError
```
`tests/test_challenge_9e.py`:
```python
from datetime import datetime

import pytest

from solutions.challenge_9e import find_dated_files


@pytest.mark.challenge("9E")
def test_dated_files_newest_first(tmp_path) -> None:
    (tmp_path / "log-2024-01-15.txt").write_text("a")
    (tmp_path / "log-2024-03-20.txt").write_text("b")
    (tmp_path / "nodate.txt").write_text("c")  # ignored
    result = find_dated_files(str(tmp_path), r"log-(?P<date>\d{4}-\d{2}-\d{2})")
    assert [dt for dt, _ in result] == [datetime(2024, 3, 20), datetime(2024, 1, 15)]
```
Reference:
```python
import re
from datetime import datetime
from pathlib import Path


def find_dated_files(root, pattern):
    compiled = re.compile(pattern)
    out: list[tuple[datetime, Path]] = []
    for p in Path(root).rglob("*"):
        if not p.is_file():
            continue
        m = compiled.search(p.name)
        if m and "date" in m.groupdict():
            out.append((datetime.strptime(m.group("date"), "%Y-%m-%d"), p))
    return sorted(out, key=lambda t: t[0], reverse=True)
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 5: USER COMMIT**

```bash
git add solutions/challenge_9a.py tests/test_challenge_9a.py \
        solutions/challenge_9b.py tests/test_challenge_9b.py \
        solutions/challenge_9c.py tests/test_challenge_9c.py \
        solutions/challenge_9e.py tests/test_challenge_9e.py
git commit -m "test: pytest-verify Module 9 (9A, 9B, 9C, 9E)"
```

---

## Task 12: Module 12 capstone challenges (12B, 12C, 12D)

**Files:**
- Create: `solutions/challenge_12b.py`, `tests/test_challenge_12b.py`
- Create: `solutions/challenge_12c.py`, `tests/test_challenge_12c.py`
- Create: `solutions/challenge_12d.py`, `tests/test_challenge_12d.py`

(12A CLI scaffold and 12E mypy stay CC-verified — see Task 14.)

- [ ] **Step 1: Stub + test 12B (`scan_directory`)**

`solutions/challenge_12b.py`:
```python
"""Module 12B — return files under root whose name matches a regex."""
from pathlib import Path


def scan_directory(root: str, pattern: str) -> list[Path]:
    raise NotImplementedError
```
`tests/test_challenge_12b.py`:
```python
import pytest

from solutions.challenge_12b import scan_directory


@pytest.mark.challenge("12B")
def test_scan_filters_by_regex(tmp_path) -> None:
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "b.log").write_text("y")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "c.txt").write_text("z")
    result = scan_directory(str(tmp_path), r"\.txt$")
    assert sorted(p.name for p in result) == ["a.txt", "c.txt"]
```
Reference:
```python
import re
from pathlib import Path


def scan_directory(root, pattern):
    compiled = re.compile(pattern)
    return [p for p in Path(root).rglob("*") if p.is_file() and compiled.search(p.name)]
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 2: Stub + test 12C (`upload_file` + `UploadResult`)**

`solutions/challenge_12c.py`:
```python
"""Module 12C — async file upload returning a validated UploadResult."""
from pathlib import Path

import httpx
from pydantic import BaseModel


class UploadResult(BaseModel):
    ok: bool
    bytes_received: int


async def upload_file(client: httpx.AsyncClient, path: Path, endpoint: str) -> UploadResult:
    raise NotImplementedError
```
`tests/test_challenge_12c.py`:
```python
import httpx
import pytest

from solutions.challenge_12c import upload_file


@pytest.mark.challenge("12C")
async def test_upload_file(tmp_path) -> None:
    f = tmp_path / "x.txt"
    f.write_text("hello")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "bytes_received": 5})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await upload_file(client, f, "http://fake/upload")

    assert result.ok is True
    assert result.bytes_received == 5
```
Reference:
```python
    r = await client.post(endpoint, json={"name": path.name, "size": path.stat().st_size})
    return UploadResult.model_validate(r.json())
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 3: Stub + test 12D (`sync_all`)**

Note: `sync_all` takes an optional `transport` so tests can inject a `MockTransport` deterministically (determinism goal). In real use, `transport=None` → a normal `AsyncClient`.

`solutions/challenge_12d.py`:
```python
"""Module 12D — upload many files with bounded concurrency."""
from pathlib import Path

import httpx

from solutions.challenge_12c import UploadResult, upload_file


async def sync_all(
    paths: list[Path],
    endpoint: str,
    concurrency: int,
    transport: httpx.BaseTransport | None = None,
) -> list[UploadResult]:
    raise NotImplementedError
```
`tests/test_challenge_12d.py`:
```python
import httpx
import pytest

from solutions.challenge_12d import sync_all


@pytest.mark.challenge("12D")
async def test_sync_all(tmp_path) -> None:
    paths = []
    for i in range(5):
        p = tmp_path / f"f{i}.txt"
        p.write_text("data")
        paths.append(p)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "bytes_received": 4})

    results = await sync_all(
        paths, "http://fake/upload", concurrency=2, transport=httpx.MockTransport(handler)
    )
    assert len(results) == 5
    assert all(r.ok for r in results)
```
Reference:
```python
import asyncio


async def sync_all(paths, endpoint, concurrency, transport=None):
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(transport=transport) as client:
        async def bounded(p):
            async with sem:
                return await upload_file(client, p, endpoint)

        return list(await asyncio.gather(*[bounded(p) for p in paths]))
```
FAIL → paste → PASS → revert → FAIL.

- [ ] **Step 4: USER COMMIT**

```bash
git add solutions/challenge_12b.py tests/test_challenge_12b.py \
        solutions/challenge_12c.py tests/test_challenge_12c.py \
        solutions/challenge_12d.py tests/test_challenge_12d.py
git commit -m "test: pytest-verify Module 12 capstone (12B, 12C, 12D)"
```

---

## Task 13: Full-suite verification (mypy + collection count)

**Files:** none (verification only)

- [ ] **Step 1: All 22 challenge tests collect**

Run: `uv run pytest -m challenge --collect-only -q | tail -5`
Expected: tests from exactly 22 files collected.

- [ ] **Step 2: Progress run reports failures (stubs unimplemented)**

Run: `uv run pytest -m challenge -q`
Expected: all challenge tests FAIL/ERROR (every stub raises `NotImplementedError`) — this is the correct fresh-start state for a learner. Confirm the count of failing files is 22.

- [ ] **Step 3: mypy strict passes on stubs + tests + conftest**

Run: `uv run mypy solutions/ tests/ conftest.py`
Expected: exit 0. If a stub raises before a typed return, mypy is satisfied by the annotations; fix any genuine annotation errors inline.

- [ ] **Step 4: USER COMMIT** (only if Step 3 required fixes)

```bash
git add solutions/ tests/ conftest.py
git commit -m "test: mypy-clean challenge stubs and tests"
```

---

## Task 14: Guide edits — verdict callouts + 17 acceptance blocks + reworded prompts

**Files:**
- Modify: `python3_study_day.md`

This task edits the guide. Work top-to-bottom. For each challenge, add a verdict line immediately under its `### Challenge` heading (before the `**Hints**` block).

- [ ] **Step 1: Reword the three challenge prompts**

**Challenge 2B** — replace the prompt sentence with:
```
Write `two_card_hands(ranks: list[str]) -> list[tuple[str, str]]` that returns every
2-card hand (order irrelevant) using only `itertools` (no loops). For the deck
`['A','K','Q','J','10']` it returns 10 hands, first `('A','K')`.
```

**Challenge 7A** — replace the prompt sentence with:
```
Write `retry_call(func, *, exception, attempts)` that calls `func()`, retries on
`exception` up to `attempts` times with exponential backoff (`time.sleep(2 ** attempt)`),
and re-raises after the last attempt. (A `@contextmanager` can't re-run its `with` block,
so retry is a callable wrapper, not a context manager — that's the lesson here.)
```

**Challenge 7B** — replace "prints a distinct message" with:
```
Write `describe_payment_error(error: PaymentError) -> str` that returns a distinct message
per error type, matched most-specific first. Hierarchy: `PaymentError > CardDeclinedError >
InsufficientFundsError`; `PaymentError > FraudDetectedError`.
```

- [ ] **Step 2: Add pytest-verified callouts (22 challenges)**

Under each of the 22 pytest challenge headings, insert (substituting the lowercase id):
```
> 🧪 **pytest-verified.** Fill `solutions/challenge_<id>.py`. Verify: `uv run pytest tests/test_challenge_<id>.py`. Don't read the test's expected values before attempting (honor system).
```
IDs: 1A,1B,2A,2B,3A,3B,4A,4B,5A,5B,6A,6B,7A,7B,8B,9A,9B,9C,9E,12B,12C,12D.

- [ ] **Step 3: Add CC-verified callout + acceptance block (17 challenges)**

Under each CC-verified challenge heading insert `> 👁 **CC-verified.**` followed by an `**Acceptance:**` checklist. Use the exact criteria from the spec (`docs/superpowers/specs/2026-05-30-pytest-test-redesign-design.md`, "CC-verified Challenges (17) — Acceptance Criteria"). The 17 and their checklists:

**8A** (ShoppingCart, user writes tests):
```
**Acceptance:**
- [ ] Test file has ≥1 `@pytest.fixture`, ≥1 `@pytest.mark.parametrize`, ≥1 `pytest.raises`.
- [ ] `uv run pytest <their_file>` → all green.
- [ ] Covers add-item, total, and an error/overdraft case.
```

**9D** (`run_cmd`):
```
**Acceptance:**
- [ ] `run_cmd(["echo", "hi"])` returns `"hi"` (stripped).
- [ ] `run_cmd(["false"])` raises `RuntimeError` carrying stderr.
```

**10A** (`get_json`, MockTransport):
```
**Acceptance:**
- [ ] MockTransport `200 json={"ok": true}` → returns `{"ok": True}`.
- [ ] MockTransport `404` → raises `RuntimeError` whose message contains `404`.
```

**10B** (`Product`):
```
**Acceptance:**
- [ ] Valid construction succeeds.
- [ ] `price <= 0` raises `ValidationError`.
- [ ] `name == ""` raises `ValidationError`.
- [ ] `tags` defaults to `[]`.
```

**10C** (CRUD, TestClient):
```
**Acceptance:**
- [ ] `GET /items` on empty store → `200`, body `[]`.
- [ ] `POST /items {"name":"x","price":1.0}` → stores, echoes body.
- [ ] `GET /items/999` → `404`.
```

**10D** (Pydantic models on routes):
```
**Acceptance:**
- [ ] `POST` returns `ItemOut` including an `id`.
- [ ] Response excludes fields not in `ItemOut`.
- [ ] Status `201`.
```

**10E** (auth dependency):
```
**Acceptance:**
- [ ] Missing `X-API-Key` → `401`.
- [ ] Wrong key → `401`.
- [ ] Correct key `test-key` → `200`.
```

**10F** (timing middleware, sync TestClient):
```
**Acceptance:**
- [ ] Response carries header `x-process-time`.
- [ ] Value parses as `float >= 0`.
```

**10G** (async test client, ASGITransport):
```
**Acceptance:**
- [ ] Async test asserts `x-process-time` present.
- [ ] `uv run pytest` on that test → green.
```

**11A** (scaffold):
```
**Acceptance:**
- [ ] `file-auditor/pyproject.toml` has a `[build-system]` table.
- [ ] `src/file_auditor/` exists.
- [ ] `httpx` + `pydantic` in `[project] dependencies`; `pytest` + `mypy` in `[dependency-groups] dev`.
```

**11B** (entry point):
```
**Acceptance:**
- [ ] `uv run file-auditor` → exit 0, prints the message.
- [ ] After moving `main()`, `[project.scripts]` reads `file-auditor = "file_auditor.main:main"`.
- [ ] `uv run file-auditor` still exit 0.
```

**11C** (dev/runtime split):
```
**Acceptance:**
- [ ] `uv run --no-dev python -c "import pytest"` → nonzero exit (`ModuleNotFoundError`).
- [ ] `uv run python -c "import pytest"` → exit 0.
```

**11D** (ruff + mypy config):
```
**Acceptance:**
- [ ] `uv run mypy file_auditor/` → exit 0.
- [ ] `uv run ruff check file_auditor/` → exit 0.
```

**11E** (version from metadata):
```
**Acceptance:**
- [ ] `uv run file-auditor --version` prints the installed version string.
- [ ] When the package isn't installed, the code path yields `"dev"`.
```

**11F** (package 9E as CLI):
```
**Acceptance:**
- [ ] `uv run dated-walker <dir> <pattern>` runs and lists matches.
- [ ] `uv run mypy .` → exit 0.
- [ ] `[project.scripts]` entry point present.
```

**12A** (CLI scaffold):
```
**Acceptance:**
- [ ] `argparse` defines `--dir`, `--pattern`, `--endpoint` (required), `--concurrency` (default 5), `--version`.
- [ ] Invoking with a required arg missing → nonzero exit (`SystemExit`).
```

**12E** (mypy strict):
```
**Acceptance:**
- [ ] `uv run mypy file_sync/` → exit 0.
```

- [ ] **Step 4: Verify callout coverage**

Run: `grep -c "pytest-verified" python3_study_day.md` → expect 22.
Run: `grep -c "CC-verified" python3_study_day.md` → expect 17.
Run: `grep -c "Acceptance:" python3_study_day.md` → expect 17.

- [ ] **Step 5: USER COMMIT**

```bash
git add python3_study_day.md
git commit -m "docs: add per-challenge verdict callouts + 17 acceptance checklists; reword 2B/7A/7B"
```

---

## Task 15: Guide edits — remove scoring, update Ground Rules + CC tutor instruction

**Files:**
- Modify: `python3_study_day.md`

- [ ] **Step 1: Remove the scoring tables**

Delete the "## Scoring" / "## Scoring Reference" section(s) and the points math (the `1 pt per challenge without hints; 0.5 with hints` table and the "Max score … 34 points" lines).

- [ ] **Step 2: Replace the Ground-Rules score tracker line**

Find the line `> CC: Keep a running score: [Modules Done / 11 required + 1 optional].` (or the current tracker line) and replace with:
```
> CC: Track completion, not points. Report `[pytest-verified passing / 22] + [CC-verified done / 17]`. A challenge counts done only when its pytest test is green or every Acceptance item passes.
```

- [ ] **Step 3: Add the honor-system note to Ground Rules**

Append one bullet to the Ground Rules list:
```
- **Honor system:** pytest challenge tests live in `tests/` and are readable. Don't open a challenge's test to read its expected values before attempting it.
```

- [ ] **Step 4: Update the CC tutor verify instruction**

In the Ground Rules / "CC tutor behavior" area, replace any instruction that says CC judges correctness with:
```
- **Verify step:** CC does NOT judge correctness. For 🧪 pytest-verified challenges, run `uv run pytest tests/test_challenge_<id>.py` and report green/red — on red, name the failing case (expected vs actual); the user retries. For 👁 CC-verified challenges, run the `Acceptance` checklist probes and mark done only when all pass. CC never edits the user's solution.
```

- [ ] **Step 5: Verify scoring removed**

Run: `grep -in "1 point\|34 points\|0.5 with hints\|Scoring Reference" python3_study_day.md`
Expected: zero results.

- [ ] **Step 6: USER COMMIT**

```bash
git add python3_study_day.md
git commit -m "docs: drop numeric scoring for pass/fail completion count; update CC verify rules"
```

---

## Task 16: Final integrity check

**Files:** none (verification only)

- [ ] **Step 1: 22 challenge test files present**

Run: `ls tests/test_challenge_*.py | wc -l` → expect 22.
Run: `ls solutions/challenge_*.py | wc -l` → expect 22.

- [ ] **Step 2: Marker count matches**

Run: `grep -rc "pytest.mark.challenge" tests/ | grep -v ":0" | wc -l` → expect 22 files tagged.

- [ ] **Step 3: mypy strict clean**

Run: `uv run mypy solutions/ tests/ conftest.py` → exit 0.

- [ ] **Step 4: Suite collects and runs (all red as expected)**

Run: `uv run pytest -m challenge -q`
Expected: collection succeeds; every challenge red (unimplemented). No collection ERRORS (import-time failures) — only assertion/NotImplementedError FAILs.

- [ ] **Step 5: Guide counts final**

Run: `grep -c "pytest-verified" python3_study_day.md` → 22.
Run: `grep -c "Acceptance:" python3_study_day.md` → 17.

- [ ] **Step 6: USER COMMIT (final)**

```bash
git add -A
git commit -m "test: finalize pytest-verification redesign"
```

---

## Self-Review

**Spec coverage:**
- 22 pytest-verified challenges → Tasks 3–12 (one stub+test+validation each). ✓
- 17 CC-verified acceptance checklists → Task 14 Step 3 (all 17 enumerated). ✓
- Scaffolding (dirs, marker) → Task 1. ✓
- conftest fixtures (fake_clock; tmp_path is built-in) → Task 2. ✓
- Guide callouts (🧪/👁) → Task 14. ✓
- Scoring removal + Ground Rules + CC tutor instruction → Task 15. ✓
- Honor-system note → Task 15 Step 3. ✓
- Root file migration (vector.py, safe_append.py) → Task 3 Steps 8–9. ✓
- Reworded prompts (2B, 7A, 7B) → Task 14 Step 1. ✓
- Testing-the-redesign protocol (reference-solution gate) → embedded in every challenge task. ✓

**Placeholder scan:** No TBD/TODO. Every code step shows full code; every command shows expected output.

**Type consistency:** `UploadResult` defined in `challenge_12c.py`, imported by `challenge_12d.py`. `retry_call` signature identical in stub, test, and reference. `RegistryMeta.registry` name consistent. Marker string `"challenge"` consistent across pyproject, conftest usage, and all tests.

**Known intentional behaviors:**
- `running_average` stub has unreachable `yield` to remain a generator function. ✓
- `serialize` stub leaves `test_unknown_raises` green in the unimplemented state (base handler is the final behavior); the other two 8B tests gate the solution. ✓
- `TypedAttr`/`RegistryMeta` stubs pre-fill the minimum needed for import to succeed; the graded behavior (`__get__`/`__set__`, registration) still raises. ✓
