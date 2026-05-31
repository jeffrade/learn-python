# Python3 Proficiency: One-Day Interactive Study with Claude Code

> **How to use this file with Claude Code:**
> Drop into any directory, run `claude` in your terminal, and say:
> `"Let's work through python3_study_day.md — start at Module 1 and run me through it interactively."`
>
> CC will present each concept, show code, then give you a challenge to write. It will verify your code, correct mistakes, and explain the delta before moving on.
>
> **Pace:** Module 0 (setup, ~45 min) + Modules 1–8 (~6 hrs) = Day 1. Modules 9–11 (~3 hrs) = Day 2. Module 12 (optional capstone, ~2 hrs).

---

## Ground Rules for Claude Code

> CC: For each module:
> **Hint system (applies to all challenges):** When the user says "hint", deliver the NEXT pre-defined hint in sequence — one at a time, do not skip ahead. Track hint index per challenge; reset on new challenge. On session resume, restart at hint 1 for the current challenge. When all hints exhausted: "All hints used — here's the solution walkthrough:" and explain step by step.
> 1. Read the concept summary aloud (concise, no padding).
> 2. Show the reference snippet(s).
> 3. Issue the challenge — wait for the user to write and paste/save code.
> 4. **Verify step:** CC does NOT judge correctness. For 🧪 pytest-verified challenges, run `uv run pytest tests/test_challenge_<id>.py` and report green/red — on red, name the failing case (expected vs actual); the user retries. For 👁 CC-verified challenges, run the `Acceptance` checklist probes and mark done only when all pass. CC never edits the user's solution.
> 5. On green / all-pass: ask one follow-up "why" question before moving on.
> 6. **Honor system:** pytest challenge tests live in `tests/` and are readable. Don't open a challenge's test to read its expected values before attempting it.
> 7. CC: Track completion, not points. Report `[pytest-verified passing / 22] + [CC-verified done / 17]`. A challenge counts done only when its pytest test is green or every Acceptance item passes.

---

## Module 0 — Environment Setup

> **CC instruction:** Run each step with the user. Verify output before proceeding. If any step fails, stop and debug before moving to Module 1. This module has no score — it's pass/fail.

> **What is a virtualenv?**
> In Java, each project has a classpath — a list of JARs. A Python virtualenv is the equivalent: an isolated directory with a specific Python version and its own installed packages, separate from the system Python. Without one, `pip install` goes system-wide and projects conflict. `uv` creates and manages the venv automatically in `.venv/`. Always use `uv run <cmd>` to run commands in the project venv — no manual activation needed.

### Steps

**Step 1 — Install uv (standalone installer)**

`uv` manages Python versions, virtualenvs, and packages — one tool for all three.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env   # or restart terminal
uv --version                  # must print 0.5.0 or higher
```

> **Java analog:** `uv` ≈ Maven/Gradle (dep resolution + build) combined with sdkman/jenv (manages the runtime version itself) — one tool for both concerns.

> **Note:** Do NOT use `pip install uv` on Debian/Ubuntu — the system Python is externally managed (PEP 668) and pip will refuse. Use the curl installer above.

**Step 2 — Install Python 3.11 via uv**

```bash
uv python install 3.11
uv python list   # confirm 3.11.x appears
```

> **Java analog:** `uv python install 3.11` ≈ `sdk install java 11` in sdkman. Uv downloads and manages Python runtimes — no apt needed.

**Step 3 — Create project**

```bash
uv init learn-python --python 3.11
cd learn-python
```

Uv creates `.python-version`, `pyproject.toml`, and `main.py`. The virtualenv (`.venv/`) is created automatically on first `uv run` or `uv add`. Never activate manually — always prefix commands with `uv run`.

> **Note:** This creates a flat "application" project — fine for Modules 1–10. Module 11 (Packaging) challenges use a *separate* project created with `uv init file-auditor --package` (the `--package` flag generates a `src/` layout and `[build-system]` required for entry points). This is introduced in Module 11.

**Step 4 — Install study dependencies**

```bash
uv add pytest "httpx>=0.27" "pydantic>=2" "fastapi[standard]>=0.110" uvicorn
uv add --dev mypy ruff pytest-asyncio
```

> **Java analog:** `uv add` ≈ adding `<dependency>` to `pom.xml`. `uv add --dev` ≈ `<scope>test</scope>`. Uv writes `uv.lock` (≈ Maven's resolved dependency tree / `package-lock.json`).

**Step 5 — Configure static typing and tooling in pyproject.toml**

Add these sections to `pyproject.toml`:
```toml
[tool.mypy]
python_version = "3.11"
strict = true
ignore_missing_imports = true  # deliberate relaxation — avoids hunting type stubs for httpx/fastapi in a study env

[tool.ruff.lint]
select = ["E", "F", "ANN", "UP"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
```

> **Note:** `asyncio_mode = "auto"` requires the `pytest-asyncio` dev dep installed above — without it the option is silently ignored and async tests fail with "coroutine never awaited".

> **Note:** the key is `ignore_missing_imports` (about un-stubbed *imports*) — there is no `ignore_missing_stubs` option in mypy.

> **Java analog:** `mypy --strict` ≈ `javac -Werror` with null-safety enforced everywhere (think Kotlin's null types) — far stricter than just `-Xlint:unchecked`.

> **Note on ANN rules:** The `ANN` ruff rules require type annotations on every function. Module 1–4 reference snippets and early challenge scratch files will trigger ANN warnings — that's expected. ANN enforcement is the goal from Module 5 onward. For early work, either add `# noqa: ANN` inline or ignore ruff ANN output until Module 5.

**Step 6 — Verify**

CC runs this verification script:
```python
# verify_setup.py
import sys
import httpx
import pydantic
import fastapi

assert sys.version_info >= (3, 11), f"Need Python 3.11+, got {sys.version}"
print(f"Python {sys.version}")
print(f"httpx {httpx.__version__}")
print(f"pydantic {pydantic.__version__}")
print(f"fastapi {fastapi.__version__}")
print("Setup OK")
```

```bash
uv run python verify_setup.py   # must print "Setup OK"
uv run mypy verify_setup.py     # must exit 0 (ruff not run here — verify_setup.py is a script, not production code)
```

---

## Module 1 — Python Data Model & Object Internals

**Why it matters in interviews:** Interviewers test whether you know *why* Python behaves the way it does, not just that it does.

### Concepts

**Pass-by-object-reference**
Python passes a reference to the object. Mutation through the reference mutates the original; rebinding the local name does not.

```python
def mutate(lst):
    lst.append(99)       # mutates original

def rebind(lst):
    lst = [1, 2, 3]      # local rebind, original unchanged

x = [10, 20]
mutate(x);  print(x)    # [10, 20, 99]
rebind(x);  print(x)    # [10, 20, 99] — unchanged
```

> **Java analog:** Python passes object references, like Java — but Python has no primitives. Everything is an object. Reassigning a local name (rebinding) doesn't affect the caller, same as Java.

**Identity vs equality**
```python
a = [1, 2, 3]
b = a          # same object
c = [1, 2, 3]  # equal but different object

print(a == c)  # True
print(a is c)  # False
print(a is b)  # True
```

> **Java analog:** `==` ≈ Java `.equals()`. `is` ≈ Java `==` (reference equality). In Java you rarely use `==` on objects; same rule applies in Python.

**Mutable default argument gotcha**
```python
# BAD — run this version in isolation (fresh REPL/script) to observe the bug;
# the GOOD version below redefines append_to and would shadow it otherwise.
def append_to(val, lst=[]):
    lst.append(val)
    return lst

append_to(1)  # [1]
append_to(2)  # [1, 2]  ← shared across calls!

# GOOD
def append_to(val, lst=None):
    if lst is None:
        lst = []
    lst.append(val)
    return lst
```

> **Java analog:** No Java equivalent — Java has no default argument values. Closest: method overloading or `null` sentinel. The Python gotcha is unique to how function objects store their defaults.

**`__repr__` vs `__str__`**
```python
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __repr__(self):
        return f"Point({self.x!r}, {self.y!r})"

    def __str__(self):
        return f"({self.x}, {self.y})"

p = Point(1, 2)
print(repr(p))   # Point(1, 2)
print(str(p))    # (1, 2)
```

> **Java analog:** `__repr__` ≈ a debug-friendly `toString()`. `__str__` ≈ a display-friendly `toString()`. Java has only one `toString()`.

**`__slots__`** — reduces memory for many instances.

First, what `__dict__` is: every Python instance stores its attributes in a per-instance dict called `__dict__`. That's why you can tack on new attributes at runtime (no Java equivalent — Java fields are fixed at compile time).
```python
p = Point(1, 2)
print(p.__dict__)   # {'x': 1, 'y': 2}
p.z = 3             # works — just adds a new key
```
The cost: `__dict__` is a full hash map. Flexible, but ~200–400 bytes of overhead per instance. Fine for a handful of objects; painful when you allocate thousands.

`__slots__` replaces `__dict__` with a fixed set of named slots — think C struct fields, or Java's fixed field layout. No dynamic attribute addition (`p.z = 3` raises `AttributeError`). Big memory win at scale.
```python
class Lean:
    __slots__ = ('x', 'y')
    def __init__(self, x, y):
        self.x, self.y = x, y
```

> **Java analog:** No Java equivalent — Java class fields are fixed by definition. `__slots__` is a Python-specific memory optimization.

### Challenge 1A
> 🧪 **pytest-verified.** Fill `solutions/challenge_1a.py`. Verify: `uv run pytest tests/test_challenge_1a.py`. Don't read the test's expected values before attempting (honor system).

Write a class `Vector` with `float` `x`, `y` attributes that:
- Uses `__slots__`
- Implements `__repr__` returning `Vector(x, y)` (reflecting the float values)
- Implements `__add__` returning a new `Vector`
- Implements `__eq__` comparing component-wise

**Hints** (CC delivers one per "hint" request):
1. "What dunder methods correspond to `+`, `==`, and string representation respectively?"
2. "`__slots__ = ('x', 'y')` goes at class level before `__init__`. `__init__` signature is `def __init__(self, x: float, y: float)`. `__repr__` must return a string that reflects the float values (e.g. `f'Vector({self.x}, {self.y})'`)."
3. "`__add__` takes `self` and `other`, returns `Vector(self.x + other.x, self.y + other.y)` (float + float → float). `__eq__` returns `self.x == other.x and self.y == other.y`."

### Challenge 1B
> 🧪 **pytest-verified.** Fill `solutions/challenge_1b.py`. Verify: `uv run pytest tests/test_challenge_1b.py`. Don't read the test's expected values before attempting (honor system).

Write a function `safe_append(val, lst=None)` that won't exhibit the mutable-default bug, then demonstrate that calling it three times with no `lst` argument produces three independent lists.

**Hints** (CC delivers one per "hint" request):
1. "What default argument value signals 'caller didn't pass anything' without sharing state across calls?"
2. "Use `lst=None` as the default. Inside: `if lst is None: lst = []`. Return `lst` after appending."

---

## Module 2 — Iterators, Generators & the Iteration Protocol

**Why it matters:** Lazy evaluation, memory efficiency, and pipeline patterns come up constantly in data-processing and backend roles.

### Concepts

**The iteration protocol**
An *iterable* has `__iter__`. An *iterator* has both `__iter__` and `__next__`. Calling `iter()` on an iterable returns an iterator.

```python
class CountUp:
    def __init__(self, stop):
        self.current = 0
        self.stop = stop

    def __iter__(self):
        return self

    def __next__(self):
        if self.current >= self.stop:
            raise StopIteration
        val = self.current
        self.current += 1
        return val

list(CountUp(5))  # [0, 1, 2, 3, 4]
```

> **Java analog:** Python's iteration protocol ≈ Java's `Iterable<T>` + `Iterator<T>` interfaces. `__iter__` ≈ `iterable()`, `__next__` ≈ `iterator.next()`, `StopIteration` ≈ checking `hasNext()`.

**Generators (function form)**
```python
def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

from itertools import islice
list(islice(fibonacci(), 10))  # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

> **Java analog:** A generator function ≈ a `Stream` with lazy evaluation. `yield` suspends execution and produces one value — Java has no direct equivalent syntax, but `Stream.generate()` / `Stream.iterate()` are close for infinite sequences.

**Generator expressions**
```python
# List comp — builds full list in memory
squares_list = [x**2 for x in range(1_000_000)]

# Generator expr — lazy, no memory overhead
squares_gen = (x**2 for x in range(1_000_000))
next(squares_gen)  # 0
```

> **Java analog:** `(x**2 for x in range(n))` ≈ `IntStream.range(0,n).map(x -> x*x)` — lazy, no intermediate list.

**`yield from`** — delegates to a sub-generator:
```python
def chain(*iterables):
    for it in iterables:
        yield from it

list(chain([1, 2], [3, 4], [5]))  # [1, 2, 3, 4, 5]
```

> **Java analog:** `yield from iterable` ≈ `stream.flatMap(...)` — delegates to a sub-sequence.

**`send()` into a generator**
```python
def accumulator():
    total = 0
    while True:
        val = yield total
        if val is None:
            break
        total += val

gen = accumulator()
next(gen)       # prime it → 0
gen.send(10)    # → 10
gen.send(5)     # → 15
```

> **Java analog:** No direct Java equivalent. Closest: a `BlockingQueue` where consumer pushes values back to producer.

**`itertools` essentials**
```python
import itertools

list(itertools.chain([1,2],[3,4]))           # [1, 2, 3, 4]
list(itertools.islice(range(100), 5))        # [0, 1, 2, 3, 4]
list(itertools.groupby("aabbcc", key=lambda c: c))
list(itertools.product([0,1], repeat=3))     # all 3-bit combos
list(itertools.accumulate([1,2,3,4,5]))      # [1, 3, 6, 10, 15]
```

> **Java analog:** `itertools.chain` ≈ `Stream.concat()`. `itertools.islice` ≈ `stream.limit()`. `itertools.accumulate` ≈ `stream.reduce()` with intermediate results.

### Challenge 2A
> 🧪 **pytest-verified.** Fill `solutions/challenge_2a.py`. Verify: `uv run pytest tests/test_challenge_2a.py`. Don't read the test's expected values before attempting (honor system).

Write a generator `running_average()` that accepts values via `send()` and yields the running mean after each value.

**Hints** (CC delivers one per "hint" request):
1. "Which generator feature lets the caller push values IN instead of just pulling them out?"
2. "`val = yield current_mean` — `yield` sends the current value out AND receives the next via `send()`. Prime the generator with `next(gen)` first."
3. "Track `total` and `count`. Each `send(x)` increments both. Yield `total / count` each iteration."

### Challenge 2B
> 🧪 **pytest-verified.** Fill `solutions/challenge_2b.py`. Verify: `uv run pytest tests/test_challenge_2b.py`. Don't read the test's expected values before attempting (honor system).

Write `two_card_hands(ranks: list[str]) -> list[tuple[str, str]]` that returns every 2-card hand (order irrelevant) using only `itertools` (no loops). For the deck `['A','K','Q','J','10']` it returns 10 hands, first `('A','K')`.

**Hints** (CC delivers one per "hint" request):
1. "Which `itertools` function generates combinations where order doesn't matter?"
2. "`itertools.combinations(ranks, 2)` — `r=2` for 2-card hands. Wrap in `list()` to materialize."
3. "`hands = list(itertools.combinations(['A','K','Q','J','10'], 2))`. `len(hands)` for count. `hands[:5]` for first five."

---

## Module 3 — Decorators & Descriptors

**Why it matters:** Frameworks (Flask, FastAPI, Django, pytest) are built on decorators. Descriptors underpin `property`, `classmethod`, `staticmethod`.

### Concepts

**Basic decorator**
```python
import functools

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        import time
        t0 = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter()-t0:.4f}s")
        return result
    return wrapper

@timer
def slow():
    import time; time.sleep(0.1)
```

> **Java analog:** A decorator ≈ a method-level AOP (Aspect-Oriented Programming) advice in Spring — wraps a function without modifying it. No native Python annotation equivalent; decorators are runtime function transformations.

**Decorator with arguments** (factory pattern)
```python
def retry(times=3, exceptions=(Exception,)):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == times - 1:
                        raise
            return None
        return wrapper
    return decorator

@retry(times=5, exceptions=(ValueError,))
def flaky(x):
    if x < 0:
        raise ValueError("negative")
    return x
```

> **Java analog:** The factory pattern (outer fn returns decorator) ≈ a parameterized annotation (`@Retry(times=5)`) processed by a custom `AnnotationProcessor` or AOP interceptor.

**Class-based decorator**
```python
class memoize:
    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func
        self.cache = {}

    def __call__(self, *args):
        if args not in self.cache:
            self.cache[args] = self.func(*args)
        return self.cache[args]

@memoize
def fib(n):
    return n if n < 2 else fib(n-1) + fib(n-2)
```

> **Java analog:** A callable class ≈ a Spring `MethodInterceptor` — an object that wraps a method call.

**`functools.lru_cache` / `cache`**
```python
from functools import lru_cache, cache

@cache               # Python 3.9+ — unlimited, simpler
def fib(n):
    return n if n < 2 else fib(n-1) + fib(n-2)

@lru_cache(maxsize=128)   # bounded LRU
def expensive(x, y):
    ...
```

> **Java analog:** `@cache` ≈ Guava's `CacheBuilder.newBuilder().build(loader)` or a manual `HashMap` memoization. No stdlib LRU cache in Java.

**Descriptors**
An object implementing `__get__`, `__set__`, or `__delete__` is a descriptor. `property` is a non-data descriptor.

```python
class Validated:
    """Non-negative integer descriptor."""
    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return obj.__dict__.get(self.name, 0)

    def __set__(self, obj, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError(f"{self.name} must be a non-negative int")
        obj.__dict__[self.name] = value

class Inventory:
    count = Validated()

inv = Inventory()
inv.count = 10   # ok
inv.count = -1   # ValueError
```

> **Java analog:** A descriptor ≈ a custom `BeanPropertyDescriptor` or Jakarta Validation `ConstraintValidator` — intercepts get/set at the class level. Java achieves this with getters/setters; Python does it transparently on attribute access.

### Challenge 3A
> 🧪 **pytest-verified.** Fill `solutions/challenge_3a.py`. Verify: `uv run pytest tests/test_challenge_3a.py`. Don't read the test's expected values before attempting (honor system).

Write a decorator `@rate_limit(calls_per_second=2)` that raises `RuntimeError` if the decorated function is called more than N times per second.

**Hints** (CC delivers one per "hint" request):
1. "You need to track WHEN the function was called. What data structure efficiently stores a rolling window of timestamps?"
2. "Use `collections.deque()` in closure scope. On each call, record `time.time()`, purge entries older than 1 second, then check `len(calls) >= calls_per_second`."
3. "Outer fn takes `calls_per_second`, returns `decorator`. `decorator` takes `func`, returns `wrapper`. `wrapper` manages `calls = deque()` in its enclosing scope."
4. "Raise `RuntimeError('rate limit exceeded')` before calling `func` if the count check fails. Otherwise append the timestamp and proceed."

### Challenge 3B
> 🧪 **pytest-verified.** Fill `solutions/challenge_3b.py`. Verify: `uv run pytest tests/test_challenge_3b.py`. Don't read the test's expected values before attempting (honor system).

Write a `TypedAttr` descriptor that enforces a specific type on set (parametrize the type at class-definition time using `__set_name__`). Demonstrate it on a `Person` class with `name: str` and `age: int`.

**Hints** (CC delivers one per "hint" request):
1. "Descriptors need `__set_name__` to know their attribute name and `__set__` to validate. Where does the expected type get stored?"
2. "Store it in `__init__`: `def __init__(self, expected_type: type): self.expected_type = expected_type`. `__set_name__(self, owner, name)` saves `self.name = name`."
3. "`__set__`: `if not isinstance(value, self.expected_type): raise TypeError(...)`. Store valid values in `obj.__dict__[self.name]`. `__get__`: return `obj.__dict__.get(self.name)`."

---

## Module 4 — OOP: Inheritance, MRO & Metaclasses

**Why it matters:** Python's MRO surprises people; metaclasses come up at senior level.

### Concepts

**Method Resolution Order (C3 linearization)**
```python
class A: pass
class B(A): pass
class C(A): pass
class D(B, C): pass

print(D.__mro__)
# (<class 'D'>, <class 'B'>, <class 'C'>, <class 'A'>, <class 'object'>)
```

> **Java analog:** Java has no multiple inheritance for classes (only interfaces). Python's C3 MRO is how Python resolves the diamond problem that Java sidesteps by forbidding it.

**`super()` in cooperative multiple inheritance**
```python
class Base:
    def process(self):
        print("Base")

class Mixin:
    def process(self):
        print("Mixin")
        super().process()

class Child(Mixin, Base):
    def process(self):
        print("Child")
        super().process()

Child().process()
# Child → Mixin → Base  (cooperative chain follows MRO)
```

> **Java analog:** `super().method()` ≈ Java `super.method()` — but Python's cooperative chain follows MRO across multiple parents. Java `super` only reaches the direct parent.

**Abstract Base Classes**
```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...

class Circle(Shape):
    def __init__(self, r): self.r = r
    def area(self): return 3.14159 * self.r**2
    def perimeter(self): return 2 * 3.14159 * self.r
```

> **Java analog:** `ABC` + `@abstractmethod` ≈ Java `abstract class` with abstract methods. Instantiating an unimplemented subclass raises `TypeError` at runtime (Python) vs compile-time error (Java).

**`dataclasses`** — clean data containers:
```python
from dataclasses import dataclass, field

@dataclass(frozen=True)   # immutable, hashable
class Point:
    x: float
    y: float

@dataclass
class Order:
    id: int
    items: list = field(default_factory=list)
    total: float = field(init=False, default=0.0)

    def __post_init__(self):
        self.total = sum(self.items)
```

> **Java analog:** `@dataclass` ≈ Java `record` (Java 16+). `frozen=True` ≈ an immutable record. Unlike records, dataclasses are mutable by default and more configurable.

**Metaclasses** — last resort; control class *creation*:
```python
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Config(metaclass=SingletonMeta):
    def __init__(self):
        self.debug = False

a = Config()
b = Config()
assert a is b   # same instance
```

> **Java analog:** No direct Java equivalent. Metaclasses control class *creation* — the closest Java concept is a custom `ClassLoader` or annotation processor that modifies class definitions at load time.

### Challenge 4A
> 🧪 **pytest-verified.** Fill `solutions/challenge_4a.py`. Verify: `uv run pytest tests/test_challenge_4a.py`. Don't read the test's expected values before attempting (honor system).

Using `dataclass`, model a `BankAccount` with `owner: str`, `balance: float = 0.0`. Add a `deposit(amount)` and `withdraw(amount)` method that raises `ValueError` on overdraft. Demonstrate with a test sequence.

**Hints** (CC delivers one per "hint" request):
1. "What decorator from `dataclasses` auto-generates `__init__`, `__repr__`, and `__eq__` from field annotations?"
2. "`@dataclass` from `dataclasses`. Fields with defaults must come AFTER fields without. `balance: float = 0.0` is fine after `owner: str`."
3. "`def withdraw(self, amount: float) -> None: if amount > self.balance: raise ValueError('overdraft')`. `deposit` just does `self.balance += amount`."

### Challenge 4B
> 🧪 **pytest-verified.** Fill `solutions/challenge_4b.py`. Verify: `uv run pytest tests/test_challenge_4b.py`. Don't read the test's expected values before attempting (honor system).

Build a `RegistryMeta` metaclass that auto-registers every subclass of a base `Plugin` class in a class-level dict keyed by class name. Then define two plugin subclasses and assert they are both in the registry.

**Hints** (CC delivers one per "hint" request):
1. "What hook on the BASE class auto-runs whenever a subclass is defined — without needing a metaclass?"
2. "`__init_subclass__` on the base class is simpler than a metaclass for auto-registration. Or use a metaclass: subclass `type`, override `__init__`."
3. "With metaclass: `class RegistryMeta(type): registry: dict = {}; def __init__(cls, name, bases, ns): super().__init__(name, bases, ns); if bases: RegistryMeta.registry[name] = cls`."
4. "`class Plugin(metaclass=RegistryMeta): pass`. Each `class MyPlugin(Plugin): pass` auto-registers. Assert with `assert 'MyPlugin' in RegistryMeta.registry`."

---

## Module 5 — Type Hints & Static Analysis

**Why it matters:** Modern Python codebases use type hints extensively; interviewers check fluency with `typing` and `mypy`.

### Concepts

**Core annotations**
```python
from typing import Optional, Union, Any

def greet(name: str, times: int = 1) -> str:
    return (name + "\n") * times

def find(lst: list[int], target: int) -> Optional[int]:
    try:
        return lst.index(target)
    except ValueError:
        return None
```

> **Java analog:** Python type hints ≈ Java generics + `@NonNull`/`@Nullable` annotations. They are checked by external tools (`mypy`) not the runtime — unlike Java's compile-time type system.

**`TypeVar` and generics**
```python
from typing import TypeVar, Generic

T = TypeVar('T')

def first(lst: list[T]) -> T:
    return lst[0]

class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()
```

> **Java analog:** `TypeVar` + `Generic[T]` ≈ Java `<T>` generics. `class Stack(Generic[T])` ≈ `class Stack<T>`.

**`Protocol` — structural subtyping (duck typing with types)**
```python
from typing import Protocol

class Drawable(Protocol):
    def draw(self) -> None: ...

def render(obj: Drawable) -> None:
    obj.draw()

class Circle:
    def draw(self) -> None:
        print("drawing circle")

render(Circle())   # no inheritance needed
```

> **Java analog:** `Protocol` ≈ Java `interface`, but structural (duck typing) — a class satisfies a Protocol by having the right methods, no `implements` declaration needed. Java interfaces are nominal (you must declare them).

**`TypedDict`, `NamedTuple`, `Literal`, `Final`**
```python
from typing import TypedDict, Literal, Final

class Config(TypedDict):
    host: str
    port: int
    mode: Literal["read", "write"]

MAX_RETRIES: Final = 3
```

> **Java analog:** `TypedDict` ≈ a Java `Map<String, Object>` with known keys documented by a type. `Literal["read","write"]` ≈ a two-value `enum`. `Final` ≈ Java `final`.

**`ParamSpec` and `Concatenate`** (Python 3.10+) — for typing decorators:
```python
from typing import ParamSpec, Callable, TypeVar

P = ParamSpec('P')
R = TypeVar('R')

def logged(func: Callable[P, R]) -> Callable[P, R]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper
```

> **Java analog:** `ParamSpec` has no Java equivalent — Java generics cannot capture the parameter list shape of a method reference. It exists purely to make decorator type signatures lossless.

### Challenge 5A
> 🧪 **pytest-verified.** Fill `solutions/challenge_5a.py`. Verify: `uv run pytest tests/test_challenge_5a.py`. Don't read the test's expected values before attempting (honor system).

Type-annotate a generic `Result[T]` class (no library, pure Python) that holds either a value `T` or an error `str`, with `.ok` and `.err` class-methods and a `.unwrap()` that raises on error. Use `Generic[T]`.

**Hints** (CC delivers one per "hint" request):
1. "What two `typing` imports let you define a class parameterized by a type variable?"
2. "`from typing import Generic, TypeVar; T = TypeVar('T')`. `class Result(Generic[T]):` — then store either a value of type `T` or an error string."
3. "`.ok(value)` and `.err(msg)` are classmethods that set internal `_value` / `_error` state. `.unwrap()` checks which is set and raises `ValueError` if it's an error."

### Challenge 5B
> 🧪 **pytest-verified.** Fill `solutions/challenge_5b.py`. Verify: `uv run pytest tests/test_challenge_5b.py`. Don't read the test's expected values before attempting (honor system).

Write a `Protocol` called `Serializable` with `.to_dict() -> dict[str, Any]` and `.from_dict(d: dict) -> Self`. Implement it on a `Config` dataclass. (Python 3.11+ has `Self`; use `TypeVar` bound if needed.)

**Hints** (CC delivers one per "hint" request):
1. "What `typing` construct defines a structural interface — classes satisfy it by having the right methods, no inheritance required?"
2. "`from typing import Protocol`. Methods in the Protocol body use `...` as their body. Structural check happens at type-check time, not runtime."
3. "Since Python 3.11 is the floor (Module 0), use `from typing import Self` directly — it's in stdlib. Annotate `from_dict` return as `-> Self`."

---

## Module 6 — Concurrency: Threading, Multiprocessing & asyncio

**Why it matters:** GIL, async patterns, and choosing the right model are core senior questions.

### Concepts

**GIL summary**
- CPython's GIL allows only one thread to execute Python bytecode at a time.
- **I/O-bound** tasks: `threading` or `asyncio` both help (GIL released during I/O waits).
- **CPU-bound** tasks: `multiprocessing` (separate processes, each with own GIL).

> **Java analog:** The GIL has no Java equivalent — the JVM has real OS-level multithreading. In Python, CPU-bound threads don't actually run in parallel; use `multiprocessing` to escape the GIL.

**`threading`**
```python
import threading

def worker(n):
    print(f"Thread {n} running")

threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
for t in threads: t.start()
for t in threads: t.join()
```

> **Java analog:** `threading.Thread` ≈ `new Thread(runnable).start()`. `t.join()` ≈ `thread.join()`.

**`concurrent.futures`** — higher-level, preferred:
```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# I/O-bound
with ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(fetch_url, urls))

# CPU-bound
with ProcessPoolExecutor() as ex:
    results = list(ex.map(cpu_heavy, data_chunks))
```

> **Java analog:** `ThreadPoolExecutor` ≈ `Executors.newFixedThreadPool(n)`. `ProcessPoolExecutor` ≈ separate JVMs (no direct equivalent — Java doesn't need this because the JVM has real threads).

**`asyncio` core model**
```python
import asyncio

async def fetch(url: str) -> str:
    await asyncio.sleep(0.1)   # simulate I/O
    return f"data from {url}"

async def main():
    urls = [f"https://example.com/{i}" for i in range(10)]
    results = await asyncio.gather(*[fetch(u) for u in urls])
    print(results)

asyncio.run(main())
```

> **Java analog:** `asyncio` event loop ≈ Java's `CompletableFuture` chain or virtual threads (Java 21). Single-threaded cooperative multitasking — one task runs until it `await`s, then yields to another. `asyncio.run(main())` ≈ `CompletableFuture.join()` on the root future.

**`asyncio.gather` vs `asyncio.wait`**
```python
# gather — fails fast by default, returns results in order
results = await asyncio.gather(*coros, return_exceptions=True)

# wait — more control over done/pending sets
done, pending = await asyncio.wait(coros, timeout=5.0)
```

> **Java analog:** `asyncio.gather()` ≈ `CompletableFuture.allOf(...)`. `asyncio.wait()` ≈ `ExecutorService.invokeAll()` with timeout and partial results.

**`asyncio.Queue` for producer/consumer**
```python
async def producer(q: asyncio.Queue):
    for i in range(5):
        await q.put(i)
        await asyncio.sleep(0.05)
    await q.put(None)   # sentinel

async def consumer(q: asyncio.Queue):
    while (item := await q.get()) is not None:
        print(f"consumed {item}")
        q.task_done()

async def main():
    q = asyncio.Queue()
    await asyncio.gather(producer(q), consumer(q))
```

> **Java analog:** `asyncio.Queue` ≈ `java.util.concurrent.LinkedBlockingQueue` — but async/non-blocking.

**`asyncio.Semaphore`** — cap concurrency:
```python
sem = asyncio.Semaphore(5)

async def bounded_fetch(url):
    async with sem:
        return await fetch(url)
```

> **Java analog:** `asyncio.Semaphore(5)` ≈ `new java.util.concurrent.Semaphore(5)`.

**`threading.Lock` / `asyncio.Lock`**
```python
lock = asyncio.Lock()

async def safe_update(shared_dict, key, value):
    async with lock:
        shared_dict[key] = value
```

> **Java analog:** `asyncio.Lock` ≈ `java.util.concurrent.locks.ReentrantLock` — but cooperative, not preemptive.

### Challenge 6A
> 🧪 **pytest-verified.** Fill `solutions/challenge_6a.py`. Verify: `uv run pytest tests/test_challenge_6a.py`. Don't read the test's expected values before attempting (honor system).

Write an async function `download_all(urls, concurrency=5)` using `asyncio.Semaphore` and `asyncio.gather`. Simulate each "download" with `await asyncio.sleep(random.random())` and return a list of `(url, elapsed)` tuples. Time the total run and show concurrency working.

**Hints** (CC delivers one per "hint" request):
1. "What asyncio primitive caps how many coroutines execute concurrently?"
2. "`asyncio.Semaphore(concurrency)`. Use `async with sem:` inside each download coroutine to acquire/release automatically."
3. "Time with `time.perf_counter()` (not `asyncio.get_event_loop().time()` — `get_event_loop()` is deprecated when called with no running loop). `t0 = time.perf_counter(); await asyncio.sleep(random.random()); elapsed = time.perf_counter() - t0`. Return `(url, elapsed)`."

### Challenge 6B
> 🧪 **pytest-verified.** Fill `solutions/challenge_6b.py`. Verify: `uv run pytest tests/test_challenge_6b.py`. Don't read the test's expected values before attempting (honor system).

Write a CPU-bound function `is_prime(n)` and use `ProcessPoolExecutor` to check primality for a list of 20 large numbers (>1,000,000). Compare wall-clock time to a sequential version.

**Hints** (CC delivers one per "hint" request):
1. "Which executor bypasses the GIL by running tasks in separate OS processes?"
2. "`from concurrent.futures import ProcessPoolExecutor`. Use as context manager: `with ProcessPoolExecutor() as ex: results = list(ex.map(is_prime, numbers))`."
3. "Sequential baseline: `import time; t0 = time.perf_counter(); results = [is_prime(n) for n in numbers]; print(time.perf_counter() - t0)`. Run both and print wall-clock comparison."

---

## Module 7 — Error Handling, Context Managers & Resource Safety

**Why it matters:** Correct resource cleanup and exception hierarchy design are expected of senior devs.

### Concepts

**Exception hierarchy design**
```python
class AppError(Exception):
    """Base for all app errors."""

class NetworkError(AppError):
    def __init__(self, url: str, code: int):
        super().__init__(f"HTTP {code} for {url}")
        self.url = url
        self.code = code

class TimeoutError(NetworkError):
    pass

# Callers catch at the right level
try:
    ...
except TimeoutError:
    retry()
except NetworkError as e:
    log(e.code)
except AppError:
    alert()
```

> **Java analog:** Custom exception hierarchy ≈ Java checked/unchecked exception hierarchy. Python exceptions are always unchecked (no `throws` declaration). `except AppError` ≈ `catch (AppError e)` — Python also checks most-specific first.

**`contextlib.contextmanager`**
```python
from contextlib import contextmanager

@contextmanager
def managed_resource(name):
    print(f"acquiring {name}")
    resource = {"name": name}
    try:
        yield resource
    except Exception as e:
        print(f"error during {name}: {e}")
        raise
    finally:
        print(f"releasing {name}")

with managed_resource("db") as r:
    print(r["name"])
```

> **Java analog:** `@contextmanager` ≈ Java `try-with-resources` / `AutoCloseable`. The `yield` is where the `with` block runs; `finally` always runs. The pattern is more flexible than `AutoCloseable` because it can wrap any code, not just resource allocation.

**`contextlib.suppress`**
```python
from contextlib import suppress

with suppress(FileNotFoundError):
    os.remove("maybe_exists.txt")
```

> **Java analog:** `with suppress(FileNotFoundError):` ≈ `try { ... } catch (IOException e) { /* swallow */ }` — but explicit about what's suppressed.

**`ExceptionGroup` (Python 3.11+)**
```python
# Raised by asyncio.gather when return_exceptions=False and multiple fail
try:
    async with asyncio.TaskGroup() as tg:
        tg.create_task(failing_coro())
        tg.create_task(another_failing())
except* ValueError as eg:
    for exc in eg.exceptions:
        print(exc)
```

> **Java analog:** `ExceptionGroup` + `except*` has no Java equivalent. Closest: a custom `AggregateException` wrapping multiple causes.

**`__enter__` / `__exit__` class protocol**
```python
class Transaction:
    def __enter__(self):
        self.begin()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False   # don't suppress exceptions

    def begin(self): print("BEGIN")
    def commit(self): print("COMMIT")
    def rollback(self): print("ROLLBACK")
```

> **Java analog:** `__enter__`/`__exit__` protocol ≈ Java `AutoCloseable` (`open()`/`close()`). Return `False` from `__exit__` to let exceptions propagate — same as not swallowing in a `catch` block.

### Challenge 7A
> 🧪 **pytest-verified.** Fill `solutions/challenge_7a.py`. Verify: `uv run pytest tests/test_challenge_7a.py`. Don't read the test's expected values before attempting (honor system).

Write `retry_call(func, *, exception, attempts)` that calls `func()`, retries on `exception` up to `attempts` times with exponential backoff (`time.sleep(2 ** attempt)`), and re-raises after the last attempt. (A `@contextmanager` can't re-run its `with` block, so retry is a callable wrapper, not a context manager — that's the lesson here.)

**Hints** (CC delivers one per "hint" request):
1. "A `with` block runs its body once and can't re-run itself — so retry has to be a callable wrapper that calls `func()` repeatedly. What loop structure runs `func()` up to `attempts` times?"
2. "`def retry_call(func, *, exception, attempts):` — loop `for attempt in range(attempts):` with `try: return func()` inside."
3. "`except exception:` inside the loop. On the last attempt (`attempt == attempts - 1`), re-raise. Otherwise `time.sleep(2 ** attempt)` for exponential backoff."
4. "Structure: `for attempt in range(attempts): try: return func()  except exception: if attempt == attempts - 1: raise; time.sleep(2 ** attempt)`"

### Challenge 7B
> 🧪 **pytest-verified.** Fill `solutions/challenge_7b.py`. Verify: `uv run pytest tests/test_challenge_7b.py`. Don't read the test's expected values before attempting (honor system).

Write `describe_payment_error(error: PaymentError) -> str` that returns a distinct message per error type, matched most-specific first. Hierarchy: `PaymentError > CardDeclinedError > InsufficientFundsError`; `PaymentError > FraudDetectedError`.

**Hints** (CC delivers one per "hint" request):
1. "Define `PaymentError(Exception)` first, then the subclasses. `CardDeclinedError(PaymentError)`, `FraudDetectedError(PaymentError)`, `InsufficientFundsError(CardDeclinedError)`."
2. "Dispatch with `isinstance`, checking most-specific first: `InsufficientFundsError` before `CardDeclinedError` before `FraudDetectedError` before `PaymentError`. Return a distinct string at each level — order matters because a subclass also passes its parent's `isinstance` check."

---

## Module 8 — Testing, Tooling & Pythonic Patterns

**Why it matters:** pytest fluency, code quality tools, and recognizing anti-patterns signal production maturity.

### Concepts

**`pytest` essentials**
```python
# test_math.py
import pytest

def add(a, b): return a + b

def test_basic():
    assert add(2, 3) == 5

@pytest.mark.parametrize("a,b,expected", [
    (1, 2, 3),
    (0, 0, 0),
    (-1, 1, 0),
])
def test_add_parametrized(a, b, expected):
    assert add(a, b) == expected

@pytest.fixture
def sample_data():
    return [1, 2, 3, 4, 5]

def test_with_fixture(sample_data):
    assert sum(sample_data) == 15
```

> **Java analog:** `pytest` ≈ JUnit 5. `@pytest.fixture` ≈ `@BeforeEach` setup method (but lazily injected by name). `@pytest.mark.parametrize` ≈ `@ParameterizedTest` + `@MethodSource`.

**Mocking**
```python
from unittest.mock import patch, MagicMock

def get_user(user_id):
    import requests
    return requests.get(f"/users/{user_id}").json()

def test_get_user():
    mock_response = MagicMock()
    mock_response.json.return_value = {"id": 1, "name": "Jeff"}
    with patch("requests.get", return_value=mock_response):
        result = get_user(1)
    assert result["name"] == "Jeff"
```

> **Java analog:** `unittest.mock.patch` ≈ Mockito's `@MockBean` or `Mockito.mockStatic()`. `MagicMock` ≈ `Mockito.mock(SomeClass.class)`.

**`collections` module — know these cold**
```python
from collections import Counter, defaultdict, deque, OrderedDict, namedtuple

# Counter
c = Counter("mississippi")        # {'s': 4, 'i': 4, 'p': 2, 'm': 1}
c.most_common(2)                  # [('s', 4), ('i', 4)]

# defaultdict
dd = defaultdict(list)
for word in ["cat", "car", "bat"]:
    dd[word[0]].append(word)
# {'c': ['cat', 'car'], 'b': ['bat']}

# deque — O(1) popleft
dq = deque([1, 2, 3], maxlen=3)
dq.appendleft(0)                  # deque([0, 1, 2])

# namedtuple
Point = namedtuple('Point', ['x', 'y'])
p = Point(1, 2)
p.x, p.y                          # 1, 2
```

> **Java analog:** `Counter` ≈ `Map<K, Integer>` with `merge(k, 1, Integer::sum)`. `defaultdict(list)` ≈ `Map.computeIfAbsent(k, x -> new ArrayList<>())`. `deque` ≈ `ArrayDeque`. `namedtuple` ≈ Java `record`.

**`functools` patterns**
```python
from functools import reduce, partial, singledispatch

product = reduce(lambda a, b: a * b, [1, 2, 3, 4, 5])   # 120

double = partial(lambda factor, x: x * factor, 2)
double(5)   # 10

@singledispatch
def process(obj):
    raise NotImplementedError

@process.register(int)
def _(obj): return obj * 2

@process.register(str)
def _(obj): return obj.upper()
```

> **Java analog:** `functools.reduce` ≈ `stream.reduce()`. `functools.partial` ≈ a lambda that pre-fills arguments. `singledispatch` ≈ method overloading, but resolved at runtime by argument type.

**Pythonic patterns — quick checklist**
```python
# Unpacking
first, *rest = [1, 2, 3, 4]
a, b = b, a   # swap without temp

# Walrus operator := (Python 3.8+)
while chunk := f.read(8192):
    process(chunk)

# Dict merge (Python 3.9+)
merged = base | overrides

# f-string debugging (Python 3.8+)
x = 42
print(f"{x=}")   # x=42

# Structural pattern matching (Python 3.10+)
match command.split():
    case ["quit"]:
        quit()
    case ["go", direction]:
        go(direction)
    case ["get", obj, *rest]:
        get(obj, rest)
```

> **Java analog:** Unpacking (`first, *rest = list`) has no direct Java equivalent. Walrus `:=` ≈ assigning inside a while condition (`while ((chunk = read()) != null)`). Dict merge `|` ≈ `Map.putAll()` but returns a new map. `match`/`case` ≈ Java `switch` expressions (Java 14+) or pattern matching (Java 21).

**Tooling you should know**
| Tool | Purpose |
|------|---------|
| `ruff` | Fast linter + formatter (replaces flake8, isort, black) |
| `mypy` | Static type checking |
| `pytest` | Testing |
| `uv` | Fast package/project manager (replacing pip/venv/poetry) |
| `pdb` / `breakpoint()` | Debugger |
| `cProfile` + `snakeviz` | CPU profiling |
| `tracemalloc` | Memory profiling |
| `hypercorn` / `uvicorn` | ASGI servers |

### Challenge 8A
> 👁 **CC-verified.**

**Acceptance:**
- [ ] Test file has ≥1 `@pytest.fixture`, ≥1 `@pytest.mark.parametrize`, ≥1 `pytest.raises`.
- [ ] `uv run pytest <their_file>` → all green.
- [ ] **CC probe** (run against their `ShoppingCart`, not their tests): `c.add("x", 3, 2.0)` then `c.total() == 6.0` (qty must multiply, not be ignored); after `c.discount(10)` the total reflects 10% off. Catches a qty-ignoring `total()` or a no-op `discount()`.
- [ ] Their own tests cover: add-item, `total()` with `qty ≥ 2`, `discount`, and an error/overdraft case.

Write a `pytest` test suite for a `ShoppingCart` class (you write both). Cart must support `add(item, qty, price)`, `remove(item)`, `total() -> float`, `discount(pct: float)`. Include at least: one fixture, one parametrized test, and one test using `pytest.raises`.

**Hints** (CC delivers one per "hint" request):
1. "A `@pytest.fixture` is a function that returns shared test state. Use its name as a parameter in any test function — pytest injects it automatically."
2. "`@pytest.mark.parametrize('qty,price,expected', [(1, 10.0, 10.0), (2, 5.0, 10.0)])` — param names as one string, values as a list of tuples."
3. "`with pytest.raises(ValueError):` wraps code expected to raise. To assert the message: `with pytest.raises(ValueError, match='overdraft'):`."

### Challenge 8B
> 🧪 **pytest-verified.** Fill `solutions/challenge_8b.py`. Verify: `uv run pytest tests/test_challenge_8b.py`. Don't read the test's expected values before attempting (honor system).

Using `singledispatch`, write a `serialize(obj)` function that handles `int`, `float`, `str`, `list`, `dict`, and raises `TypeError` for unknown types. Write a pytest suite covering all branches.

**Hints** (CC delivers one per "hint" request):
1. "What `functools` decorator dispatches to type-specific implementations based on the first argument's type?"
2. "`@singledispatch` on the base function. `@serialize.register(int)` on type-specific implementations. No `if isinstance` chains needed."
3. "For `list`: `return [serialize(item) for item in obj]`. For `dict`: `return {serialize(k): serialize(v) for k, v in obj.items()}`. Unknown type: `raise TypeError(f'Cannot serialize {type(obj).__name__}')`."

---

## Module 9: Standard Library Depth

**Why it matters:** Seniors reach for stdlib before third-party libs. `pathlib`, `re`, `datetime`, `subprocess`, `json` come up in every backend role — often in interviews.

> **CC instruction:** Present each concept block, show the snippet, issue the challenge. Wait for user code. Run it. If wrong, show the delta. Deliver hints one at a time on "hint". One follow-up "why" question before moving on.

### Concepts

**`pathlib`**
```python
from pathlib import Path

p = Path('.')
for f in p.rglob('*.py'):          # recursive glob
    print(f.name, f.stat().st_size)

text = Path('file.txt').read_text()
Path('out.txt').write_text('hello')
Path('a/b/c').mkdir(parents=True, exist_ok=True)
```
> **Java analog:** `pathlib.Path` ≈ `java.nio.file.Path` + `Files` utility class — nearly 1:1 API.

**`re`**
```python
import re

pattern = re.compile(r'(?P<date>\d{4}-\d{2}-\d{2}) (?P<level>INFO|ERROR) (?P<msg>.*)')
m = pattern.search('2024-01-15 ERROR disk full')
m.group('level')      # 'ERROR'
m.groupdict()         # {'date': '2024-01-15', 'level': 'ERROR', 'msg': 'disk full'}

re.findall(r'\d+', 'a1b22c333')   # ['1', '22', '333']
re.sub(r'\s+', ' ', 'too  many   spaces')  # 'too many spaces'
```
> **Java analog:** `re.compile()` ≈ `Pattern.compile()`. Named groups `(?P<name>...)` ≈ `(?<name>...)` in Java regex.

**`datetime`**
```python
from datetime import datetime, timedelta, timezone

dt = datetime.strptime('2024-01-15 10:30', '%Y-%m-%d %H:%M')  # naive
dt_utc = dt.replace(tzinfo=timezone.utc)                        # make aware
later = dt_utc + timedelta(hours=2, minutes=30)
print(later.strftime('%Y-%m-%dT%H:%M:%SZ'))
```
> **Java analog:** `datetime.strptime` ≈ `DateTimeFormatter.parse()`. Naive vs aware ≈ `LocalDateTime` vs `ZonedDateTime` — the same footgun exists in Java.

**`subprocess`**
```python
import subprocess

# Basic: run a command, capture output
result = subprocess.run(
    ['python3', '--version'],
    capture_output=True,
    text=True,
    check=True          # raises CalledProcessError on nonzero exit
)
print(result.stdout)

# Error handling: catch failure, read stderr
try:
    subprocess.run(['ls', '/nonexistent'], capture_output=True, text=True, check=True)
except subprocess.CalledProcessError as e:
    print(f"Failed (exit {e.returncode}): {e.stderr.strip()}")
```
> **Java analog:** `subprocess.run()` ≈ `ProcessBuilder.start()` + `.waitFor()`. `check=True` ≈ checking `exitValue()` and throwing manually. `CalledProcessError.stderr` ≈ reading `process.getErrorStream()`.

**`json` with custom encoder/decoder**
```python
import json
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Event:
    name: str
    when: datetime

class EventEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def event_decoder(d):
    if 'when' in d:
        d['when'] = datetime.fromisoformat(d['when'])
    return d

e = Event('deploy', datetime(2024, 1, 15, 10, 30))
s = json.dumps(e.__dict__, cls=EventEncoder)
d = json.loads(s, object_hook=event_decoder)
```
> **Java analog:** `JSONEncoder.default()` ≈ Jackson `@JsonSerialize` custom serializer. `object_hook` ≈ `@JsonDeserialize` custom deserializer.

---

### Challenge 9A — `pathlib`: recursive file listing
> 🧪 **pytest-verified.** Fill `solutions/challenge_9a.py`. Verify: `uv run pytest tests/test_challenge_9a.py`. Don't read the test's expected values before attempting (honor system).

Write a function `list_python_files(root: str) -> list[tuple[str, int]]` that:
- Takes a root directory path
- Returns a list of `(filename, size_in_bytes)` for every `.py` file found recursively
- Sorted by size descending

**Hints** (CC delivers one per "hint" request):
1. "What `Path` method finds files matching a pattern in all subdirectories?"
2. "`Path(root).rglob('*.py')` yields `Path` objects. `.stat().st_size` gives bytes. `.name` gives filename only."
3. "Build a list of `(p.name, p.stat().st_size)` tuples, then `sorted(..., key=lambda t: t[1], reverse=True)`."

---

### Challenge 9B — `re`: named group extraction
> 🧪 **pytest-verified.** Fill `solutions/challenge_9b.py`. Verify: `uv run pytest tests/test_challenge_9b.py`. Don't read the test's expected values before attempting (honor system).

Given log lines in the format `YYYY-MM-DD HH:MM:SS LEVEL message`, write `parse_log_line(line: str) -> dict[str, str] | None` that:
- Returns a dict with keys `date`, `time`, `level`, `message`
- Returns `None` if the line doesn't match

**Hints** (CC delivers one per "hint" request):
1. "What syntax creates a named capture group in a Python regex?"
2. "`(?P<name>pattern)` — e.g. `(?P<level>INFO|WARN|ERROR)`. Compile the pattern once outside the function."
3. "`m = pattern.search(line)`. If `m` is `None`, return `None`. Otherwise return `m.groupdict()`."

---

### Challenge 9C — `datetime`: parse, shift, localize
> 🧪 **pytest-verified.** Fill `solutions/challenge_9c.py`. Verify: `uv run pytest tests/test_challenge_9c.py`. Don't read the test's expected values before attempting (honor system).

Write `normalize_timestamp(s: str, offset_hours: int) -> str` that:
- Parses `s` as `'YYYY-MM-DD HH:MM'` (naive, assume local time)
- Adds `offset_hours` as a `timedelta`
- Returns an ISO 8601 string in UTC (`2024-01-15T12:30:00+00:00`)

**Hints** (CC delivers one per "hint" request):
1. "What `datetime` method parses a string using a format specifier?"
2. "`datetime.strptime(s, '%Y-%m-%d %H:%M')` — produces a naive datetime. Add `timedelta(hours=offset_hours)`."
3. "Attach UTC timezone: `result.replace(tzinfo=timezone.utc)`. Format output: `.isoformat()`."

---

### Challenge 9D — `subprocess`: safe command runner
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `run_cmd(["echo", "hi"])` returns `"hi"` (stripped).
- [ ] `run_cmd(["ls", "/nonexistent"])` raises `RuntimeError` with a **non-empty** message (e.g. contains "nonexistent" or "No such file"). (`["false"]` exits nonzero but emits *empty* stderr, so it can't verify the message is carried — use a command that actually writes to stderr.)

Write `run_cmd(args: list[str]) -> str` that:
- Runs the command
- Returns stdout as a string (stripped)
- Raises `RuntimeError` with the stderr message if the command fails

**Hints** (CC delivers one per "hint" request):
1. "Which `subprocess` argument makes it raise automatically on nonzero exit?"
2. "`subprocess.run(args, capture_output=True, text=True, check=True)` — `.stdout.strip()` gives the clean output string."
3. "Wrap in `try/except subprocess.CalledProcessError as e:` and `raise RuntimeError(e.stderr.strip())` in the except block. `check=True` is what triggers the exception on failure."

---

### Challenge 9E — Integration: dated file walker
> 🧪 **pytest-verified.** Fill `solutions/challenge_9e.py`. Verify: `uv run pytest tests/test_challenge_9e.py`. Don't read the test's expected values before attempting (honor system).

Write `find_dated_files(root: str, pattern: str) -> list[tuple[datetime, Path]]` that:
- Walks `root` recursively with `pathlib`
- Keeps only files whose name matches the regex `pattern` AND contains a date group `(?P<date>\d{4}-\d{2}-\d{2})`
- Parses the date, returns `(datetime, path)` tuples sorted newest-first

**Hints** (CC delivers one per "hint" request):
1. "Combine `Path.rglob('*')` for walking and `re.search(pattern, f.name)` for filtering."
2. "Only keep files where `re.search` returns a match AND the match has a `date` group. Parse with `datetime.strptime(m.group('date'), '%Y-%m-%d')`."
3. "Build `(parsed_datetime, path)` tuples in a list comprehension, then `sorted(..., key=lambda t: t[0], reverse=True)`."
4. "`results = [(datetime.strptime(m.group('date'), '%Y-%m-%d'), f) for f in Path(root).rglob('*') if f.is_file() and (m := re.search(pattern, f.name)) and 'date' in m.groupdict()]; return sorted(results, key=lambda t: t[0], reverse=True)`"

---

## Module 10: Web & API Patterns

**Why it matters:** FastAPI is the dominant Python web framework for new backend services. Pydantic is the validation standard. Knowing httpx + async client patterns is expected.

> **CC instruction:** Same interactive loop. User must have fastapi + httpx + pydantic installed (Module 0). Run FastAPI apps with `uvicorn app:app --reload` or `uv run uvicorn`.

### Concepts

**`httpx` — sync and async**
```python
import httpx

# sync
with httpx.Client(timeout=10.0) as client:
    r = client.get('https://httpbin.org/get', headers={'Accept': 'application/json'})
    r.raise_for_status()
    print(r.json())

# async
import asyncio

async def fetch(url: str) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.json()
```
> **Java analog:** `httpx.Client` ≈ `java.net.http.HttpClient` (Java 11+). `raise_for_status()` ≈ checking `response.statusCode()` and throwing. Async variant ≈ `client.sendAsync()` returning `CompletableFuture`.

**Pydantic v2**
```python
from pydantic import BaseModel, field_validator, model_validator
from typing import Any

class User(BaseModel):
    name: str
    age: int
    email: str

    @field_validator('age')
    @classmethod
    def age_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError('age must be positive')
        return v

u = User(name='Jeff', age=30, email='j@example.com')
u.model_dump()           # dict
u.model_dump_json()      # JSON string
User.model_validate({'name': 'Jeff', 'age': 30, 'email': 'j@example.com'})
```
> **Java analog:** `BaseModel` ≈ Jakarta Bean Validation (`@NotNull`, `@Min`, `@Email`). `@field_validator` ≈ a custom `ConstraintValidator`. `model_dump()` ≈ Jackson's `objectMapper.writeValueAsString()`.

**FastAPI basics**
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float

items: dict[int, Item] = {}

@app.get('/items')
async def list_items() -> list[Item]:
    return list(items.values())

@app.post('/items/{item_id}', status_code=201)
async def create_item(item_id: int, item: Item) -> Item:
    items[item_id] = item
    return item
```
> **Java analog:** FastAPI ≈ Spring Boot. `@app.get` ≈ `@GetMapping`. Pydantic model as request body ≈ `@RequestBody` with Jackson deserialization. `status_code=201` ≈ `@ResponseStatus(HttpStatus.CREATED)`.

**Dependency Injection with `Depends`**
```python
from fastapi import Depends, Header, HTTPException

def verify_token(x_token: str = Header(...)) -> str:
    if x_token != 'secret':
        raise HTTPException(status_code=401, detail='Invalid token')
    return x_token

@app.get('/secure')
async def secure_route(token: str = Depends(verify_token)) -> dict:
    return {'status': 'ok'}
```
> **Java analog:** `Depends` ≈ Spring `@Autowired` / constructor injection. FastAPI resolves the dependency graph automatically, same as Spring's IoC container.

**Middleware**
```python
import time
from fastapi import Request

@app.middleware('http')
async def add_timing(request: Request, call_next):  # call_next: Callable[[Request], Awaitable[Response]]
    t0 = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - t0
    response.headers['X-Process-Time'] = str(elapsed)
    return response
```
> **Java analog:** FastAPI middleware ≈ Spring `HandlerInterceptor` or a Servlet `Filter`. `call_next(request)` ≈ `filterChain.doFilter(request, response)`.

---

### Challenge 10A — `httpx`: fetch and parse
> 👁 **CC-verified.**

**Acceptance:**
- [ ] With `transport=httpx.MockTransport(handler)` returning `200 json={"ok": true}` → `get_json(...)` returns `{"ok": True}`.
- [ ] With MockTransport returning `404` → raises `RuntimeError` whose message contains `404`.

Write `get_json(url: str, transport: httpx.BaseTransport | None = None) -> dict` that:
- Makes a GET request with a 5-second timeout, using `httpx.Client(transport=transport)` so a test can inject a `MockTransport` (in real use `transport=None` → a normal client)
- Raises `RuntimeError` with the status code if not 2xx
- Returns the parsed JSON as a dict

**Hints** (CC delivers one per "hint" request):
1. "Open a client: `with httpx.Client(transport=transport, timeout=5.0) as client:` then `client.get(url)`. The `transport` param is what lets a test swap in a `MockTransport` deterministically — a module-level `httpx.get(url)` can't be mocked without monkeypatching."
2. "`r.raise_for_status()` raises `httpx.HTTPStatusError` on non-2xx responses."
3. "Catch `httpx.HTTPStatusError as e:` and `raise RuntimeError(f'HTTP {e.response.status_code}')`. On success return `r.json()`."

---

### Challenge 10B — Pydantic: validated model
> 👁 **CC-verified.**

**Acceptance:**
- [ ] Valid construction succeeds.
- [ ] `price <= 0` raises `ValidationError`.
- [ ] `name == ""` raises `ValidationError`.
- [ ] `tags` defaults to `[]`.

Define a `Product(BaseModel)` with:
- `name: str` (min length 1)
- `price: float` (must be > 0)
- `tags: list[str]` (default empty list)

Demonstrate: valid construction, invalid price raises `ValidationError`, invalid name raises `ValidationError`.

**Hints** (CC delivers one per "hint" request):
1. "For min-length string validation, check `pydantic.Field` or `@field_validator`."
2. "`name: str = Field(min_length=1)` and `price: float = Field(gt=0)` use Pydantic's built-in field constraints — no custom validator needed."
3. "Import `from pydantic import BaseModel, Field, ValidationError`. Wrap construction in `try/except ValidationError` to demonstrate the error."

---

### Challenge 10C — FastAPI: in-memory CRUD routes
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `GET /items` on empty store → `200`, body `[]`.
- [ ] `POST /items {"name":"x","price":1.0}` → stores, echoes body.
- [ ] `GET /items/999` → `404`.

Create a FastAPI app with:
- `GET /items` — returns all items
- `POST /items` — accepts `{"name": str, "price": float}`, stores and returns it
- `GET /items/{item_id}` — returns item or 404

Use an in-memory dict. No Pydantic models yet — plain dicts.

**Hints** (CC delivers one per "hint" request):
1. "What object do you instantiate to create a FastAPI app? How is a route function decorated?"
2. "`app = FastAPI()`. `@app.get('/items')` and `@app.post('/items')`. Module-level `store: dict[int, dict] = {}` as the store."
3. "For 404: `from fastapi import HTTPException; raise HTTPException(status_code=404, detail='Not found')` inside the GET by ID route."

---

### Challenge 10D — add Pydantic models to the routes
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `POST` returns `ItemOut` including an `id`.
- [ ] Response excludes fields not in `ItemOut`.
- [ ] Status `201`.

Take the routes from 10C, add:
- `ItemIn(BaseModel)` — request body for POST
- `ItemOut(BaseModel)` — response model (adds `id` field)
- Annotate all route return types

**Hints** (CC delivers one per "hint" request):
1. "How does FastAPI know a route parameter is a request body vs a path param vs a query param?"
2. "If the param type is a `BaseModel` subclass, FastAPI reads it from the JSON body. Path params come from `{name}` in the route string. Everything else is a query param."
3. "Add `response_model=ItemOut` to the decorator: `@app.post('/items', response_model=ItemOut, status_code=201)`. FastAPI validates the return value against `ItemOut`."
4. "Full skeleton: `class ItemIn(BaseModel): name: str; price: float`. `class ItemOut(BaseModel): id: int; name: str; price: float`. POST route: `async def create(item_id: int, item: ItemIn) -> ItemOut: store[item_id] = item; return ItemOut(id=item_id, **item.model_dump())`."

---

### Challenge 10E — auth dependency
> 👁 **CC-verified.**

**Acceptance:**
- [ ] Missing `X-API-Key` → `401`.
- [ ] Wrong key → `401`.
- [ ] Correct key `test-key` → `200`.

Add a `verify_api_key` dependency that:
- Reads `X-API-Key` from request headers
- Raises `HTTP 401` if missing or wrong
- Inject it into `GET /items` and `GET /items/{item_id}`

**Hints** (CC delivers one per "hint" request):
1. "What FastAPI import marks a parameter as a dependency? What import reads a header?"
2. "`from fastapi import Depends, Header, HTTPException`. Define `def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:`. Use `default=None` — **not** `Header(...)` (required) — so a *missing* header arrives as `None` and your code returns 401. With `Header(...)`, FastAPI auto-raises **422** for a missing header, which is the wrong status for auth."
3. "Inside the dependency: `if x_api_key is None or x_api_key != 'test-key': raise HTTPException(status_code=401, detail='Bad API key')`. Add `api_key: str = Depends(verify_api_key)` to protected routes."
4. "Full dependency: `def verify_api_key(x_api_key: str | None = Header(default=None)) -> str: if x_api_key is None or x_api_key != 'test-key': raise HTTPException(status_code=401, detail='Bad API key'); return x_api_key`. Route: `@app.get('/items') async def list_items(api_key: str = Depends(verify_api_key)) -> list[Item]: ...`."

---

### Challenge 10F — Middleware: timing header (sync test)
> 👁 **CC-verified.**

**Acceptance:**
- [ ] Response carries header `x-process-time`.
- [ ] Value parses as `float >= 0`.

Add request-timing middleware that sets `X-Process-Time` on every response. Write a pytest test using FastAPI's sync `TestClient` — no async, no extra plugins needed.

```python
from fastapi.testclient import TestClient
def test_timing():
    client = TestClient(app)
    r = client.get('/items')
    assert 'x-process-time' in r.headers
```

**Hints** (CC delivers one per "hint" request):
1. "What FastAPI decorator registers middleware? What does the middleware receive to call the next handler?"
2. "`@app.middleware('http') async def timing(request: Request, call_next):`. `response = await call_next(request)` runs the actual route handler."
3. "Use `time.perf_counter()` before and after `call_next`. Set `response.headers['X-Process-Time'] = str(elapsed)` before returning the response."

---

### Challenge 10G — Async test client (httpx.AsyncClient)
> 👁 **CC-verified.**

**Acceptance:**
- [ ] The async test contains `assert "x-process-time" in response.headers` (grep the test file — a status-only assertion does not count; green must depend on the header being present).
- [ ] `uv run pytest` on that test → green.

Convert the 10F test to use `httpx.AsyncClient` with ASGI transport (tests the app in-process, no real server). Requires `pytest-asyncio` (already installed in Module 0). The header assertion must be the thing that makes the test pass:

```python
from httpx import AsyncClient, ASGITransport

async def test_timing_async():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/items")
    assert "x-process-time" in response.headers
```

**Hints** (CC delivers one per "hint" request):
1. "What httpx transport wraps an ASGI app so no real HTTP server is needed?"
2. "`ASGITransport(app=app)` is the transport. Pass it as: `AsyncClient(transport=ASGITransport(app=app), base_url='http://test')`."
3. "Mark the test `async def` and add `@pytest.mark.asyncio` (or skip it if `asyncio_mode = 'auto'` is set in pyproject.toml, which Module 0 configures). Use `async with AsyncClient(...) as ac: r = await ac.get('/items')`."

---

## Module 11: Packaging & Project Tooling

**Why it matters:** You can't ship Python without understanding `pyproject.toml`. Entry points, versioning, and dev-vs-runtime dep splits are expected senior knowledge.

### Concepts

**Python's import system vs Java packages**

In Java, `package foo.bar` is a declaration the compiler enforces — the directory structure must match. In Python, a package is just a directory with an `__init__.py` file. The import system searches `sys.path` at runtime; there's no compilation step.

```
my_tool/
    __init__.py      # makes this directory a package
    main.py          # importable as my_tool.main
    utils.py         # importable as my_tool.utils
```

`from my_tool.main import main` works because `my_tool/` is on `sys.path` — either via an installed package (`uv sync` installs it in editable mode automatically) or because the current directory is the project root. Running `uv run` handles this automatically.

> **Java analog:** A Python package directory ≈ a Java source root (`src/main/java/`). `__init__.py` ≈ `package foo.bar;` declaration, but optional in Python 3.3+ (namespace packages). The key difference: Python imports are resolved at runtime, not compile time.

**`pyproject.toml` anatomy**
```toml
[build-system]
requires = ["uv_build>=0.9,<0.10"]   # uv's default backend (generated by uv init --package)
build-backend = "uv_build"

[project]
name = "my-tool"
version = "0.1.0"
description = "A sample CLI tool"
requires-python = ">=3.11"
dependencies = ["httpx>=0.27", "pydantic>=2"]

[dependency-groups]
dev = ["pytest>=8", "mypy>=1.10", "ruff>=0.4"]

[project.scripts]
my-tool = "my_tool:main"   # points to main() in src/my_tool/__init__.py
```

> **Note on backends:** `uv init --package` generates the `uv_build` backend by default. `hatchling` is also common in the Python ecosystem and interchangeable here — both produce valid wheels. The entry point format `"my_tool:main"` means `main()` in `src/my_tool/__init__.py`. You can also use `"my_tool.main:main"` if you move `main()` to a separate `main.py` module (recommended for larger CLIs).

> **Java analog:** `[project]` ≈ `<groupId>/<artifactId>/<version>` in `pom.xml`. `dependencies` ≈ `<dependencies>` block. `[dependency-groups] dev` ≈ `<scope>test</scope>`. `[project.scripts]` ≈ `Main-Class` in the JAR manifest.

**`uv` workflow**
```bash
uv init my-tool --package   # scaffold a PACKAGED project (src/ layout + [build-system])
uv add httpx pydantic        # runtime deps
uv add --dev pytest mypy     # dev deps
uv run python -m my_tool     # run without activating venv
uv build                     # produces dist/*.whl and dist/*.tar.gz
uv publish                   # upload to PyPI
```

> **Critical difference:** `uv init my-tool` (no flag) creates a flat application — no `[build-system]`, no entry points, no `uv build`. `uv init my-tool --package` creates a *packaged* project with a `src/my_tool/` layout, `[build-system]`, and support for `[project.scripts]` entry points. All Module 11 challenges use `--package`. This is what the Module 0 `learn-python` project is NOT — and why Module 11 uses a separate `file-auditor` project.

> **Java analog:** `uv build` ≈ `mvn package`. `uv publish` ≈ `mvn deploy`. `uv run` ≈ `./mvnw exec:java`.

**Entry points**

`uv init --package` pre-generates the entry point. The pattern:
```toml
[project.scripts]
my-tool = "my_tool:main"      # main() lives in src/my_tool/__init__.py
# OR — if you move main() to its own module:
my-tool = "my_tool.main:main" # main() lives in src/my_tool/main.py
```
```python
# src/my_tool/__init__.py  (generated by --package)
def main() -> None:
    print("Hello from my-tool!")
```
After `uv sync`, `uv run my-tool` invokes `main()` directly.

> **Java analog:** `[project.scripts]` entry points ≈ specifying `Main-Class` in `MANIFEST.MF`.

**Versioning via `importlib.metadata`**
```python
from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version('my-tool')
except PackageNotFoundError:
    __version__ = 'dev'
```
> **Java analog:** ≈ reading `getClass().getPackage().getImplementationVersion()` from the JAR manifest.

**Tool config in `pyproject.toml`**
```toml
[tool.mypy]
python_version = "3.11"
strict = true

[tool.ruff.lint]
select = ["E", "F", "ANN", "UP"]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```
> **Java analog:** One config file for all tools ≈ having `pom.xml` hold both `<build>` plugins and `<reporting>` config.

---

### Challenge 11A — scaffold a packaged project
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `file-auditor/pyproject.toml` has a `[build-system]` table.
- [ ] `src/file_auditor/` exists.
- [ ] `httpx` + `pydantic` in `[project] dependencies`; `pytest` + `mypy` in `[dependency-groups] dev`.

Create a new packaged project called `file-auditor` using `uv init file-auditor --package`. Inspect the generated `pyproject.toml` and observe:
- The `[build-system]` section (required for entry points and `uv build`)
- The `src/file_auditor/` layout (Python package under `src/`)
- How this differs from the flat `learn-python` project from Module 0

Then add `httpx` and `pydantic` as runtime deps and `pytest` + `mypy` as dev deps.

**Hints** (CC delivers one per "hint" request):
1. "Run `uv init file-auditor --package` in a new directory. Open `pyproject.toml` — what's present that the flat `learn-python` project lacks?"
2. "`[build-system]` with `requires` and `build-backend` is what makes entry points and `uv build` work. `[project]` needs `name`, `version`, `requires-python`."
3. "`uv add httpx pydantic` for runtime. `uv add --dev pytest mypy` for dev deps — they go under `[dependency-groups]`, NOT `[project] dependencies`."

---

### Challenge 11B — Understand and modify the generated entry point
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `uv run file-auditor` → exit 0, prints the message.
- [ ] After moving `main()`, `[project.scripts]` reads `file-auditor = "file_auditor.main:main"`.
- [ ] `uv run file-auditor` still exit 0.

`uv init --package` already generated `[project.scripts]` and a `main()` in `src/file_auditor/__init__.py`. Your task:
1. Verify `uv run file-auditor` works as-is (prints the generated message)
2. Move `main()` out of `__init__.py` into a new `src/file_auditor/main.py` module (separation of concerns)
3. Update `[project.scripts]` to point to the new location: `file-auditor = "file_auditor.main:main"`
4. Verify `uv run file-auditor` still works

**Hints** (CC delivers one per "hint" request):
1. "Run `uv run file-auditor` first. Then look at `pyproject.toml` — the entry point uses `file_auditor:main` (no submodule). What does that mean for where `main()` must live?"
2. "Create `src/file_auditor/main.py` with `def main() -> None: ...`. Move the body from `__init__.py` there. `__init__.py` can be empty."
3. "Update `[project.scripts]`: `file-auditor = 'file_auditor.main:main'`. Run `uv sync` after editing `pyproject.toml` to re-install the entry point. Then `uv run file-auditor`."

---

### Challenge 11C — split dev vs runtime deps
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `uv sync --no-dev && uv run --no-dev python -c "import pytest"` → nonzero exit (`ModuleNotFoundError`). The `uv sync --no-dev` is **required**: a bare `uv run --no-dev` does not prune already-installed dev files, so it can falsely exit 0 if the env was last synced with dev deps.
- [ ] `uv sync && uv run python -c "import pytest"` → exit 0 (restores the dev group).

Given a project with `httpx`, `pytest`, `mypy`, `pydantic` all in `[project] dependencies`:
- Move `pytest` and `mypy` to `[dependency-groups] dev`
- Verify: `uv sync --no-dev && uv run --no-dev python -c 'import pytest'` fails with `ModuleNotFoundError`, then `uv sync` to restore

**Hints** (CC delivers one per "hint" request):
1. "What `uv add` flag makes a package dev-only?"
2. "`uv add --dev pytest mypy` adds them to `[dependency-groups] dev`. But they're still in `[project] dependencies` — remove them manually from that list in `pyproject.toml`."
3. "`--no-dev` excludes the dev group, but only `uv sync --no-dev` actually rebuilds the environment without it — `uv run --no-dev` alone leaves previously-installed dev packages importable. So: `uv sync --no-dev` (expect `import pytest` to fail), then `uv sync` to put the dev group back."

---

### Challenge 11D — configure ruff + mypy in `pyproject.toml`
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `uv run mypy src/file_auditor/` → exit 0.
- [ ] `uv run ruff check src/file_auditor/` → exit 0.
- [ ] `ruff` and `mypy` are in this project's `[dependency-groups] dev` (so the checks run from the project `.venv`, not a global tool cache).

Add `ruff` + `mypy` as dev deps, then add `[tool.mypy]` with `strict = true` and `[tool.ruff.lint]` enabling rules `E`, `F`, `ANN`. Run both on the `src/file_auditor/` package (the `--package` scaffold uses a `src/` layout — the package path is `src/file_auditor/`, not `file_auditor/`). Fix any issues until both exit 0.

**Hints** (CC delivers one per "hint" request):
1. "First make the tools available to this project: `uv add --dev ruff mypy`. Where in `pyproject.toml` does per-tool config go?"
2. "`[tool.mypy] strict = true` and `[tool.ruff.lint] select = ['E','F','ANN']`. Run against the src path: `uv run mypy src/file_auditor/` and `uv run ruff check src/file_auditor/`."
3. "Common mypy errors with `strict`: missing return type annotation, `Any` in function params. Add `-> None` to `main()` and type-annotate all function signatures."

---

### Challenge 11E — runtime version from metadata
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `uv run file-auditor --version` prints the installed version string.
- [ ] The fallback branch works: `uv run python -c "from importlib.metadata import version, PackageNotFoundError;\ntry: version('does-not-exist-xyz')\nexcept PackageNotFoundError: print('dev')"` prints `dev`. (Can't test by uninstalling the package itself, so probe the `except PackageNotFoundError → 'dev'` path with a bogus name.)

In `file_auditor/main.py`, expose `__version__` read from the installed package metadata. Add a `--version` flag to the CLI that prints it.

**Hints** (CC delivers one per "hint" request):
1. "What stdlib module reads the version from an installed package's metadata at runtime?"
2. "`from importlib.metadata import version, PackageNotFoundError`. Wrap in `try/except PackageNotFoundError: __version__ = 'dev'` — handles the case when the package isn't installed yet."
3. "For the `--version` CLI flag: `parser.add_argument('--version', action='version', version=__version__)` — argparse handles the print-and-exit behavior automatically."

---

### Challenge 11F — Integration: package 9E as an installable CLI
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `uv run dated-walker <dir> <pattern>` runs and lists matches.
- [ ] `uv run mypy .` → exit 0.
- [ ] `[project.scripts]` entry point present.

Take the `find_dated_files` function from Challenge 9E. Package it as:
- An installable CLI `dated-walker <directory> <pattern>`
- Proper `pyproject.toml` with correct runtime deps, entry point, and `requires-python = ">=3.11"`
- All source files pass `uv run mypy .`

**Hints** (CC delivers one per "hint" request):
1. "Start from the 9E solution. Use `uv init dated-walker --package` to scaffold. What needs to be added to make it accept CLI arguments?"
2. "Add `argparse`: `parser.add_argument('directory')` and `parser.add_argument('pattern')`. Wrap the call to `find_dated_files` in `main()`. Put `main()` in `src/dated_walker/main.py`."
3. "Runtime deps: only stdlib (`pathlib`, `re`, `datetime`) — no third-party needed. Entry point: `dated-walker = 'dated_walker.main:main'`. Run `uv sync` then test with `uv run dated-walker . '.*\\.py$'`."
4. "`def main() -> None: parser = argparse.ArgumentParser(); parser.add_argument('directory'); parser.add_argument('pattern'); args = parser.parse_args(); results = find_dated_files(args.directory, args.pattern); [print(f'{dt.date()} {p}') for dt, p in results]`. Import `find_dated_files` from a shared module or copy it into `src/dated_walker/walker.py`."

---

## Module 12 — Integration Capstone *(Optional)*

> **CC instruction:** This module is optional. Recommend it after completing Modules 9–11. It is significantly harder than prior challenges. Inform the user upfront. Track its completion separately — it does not count toward the 22 + 17.

**New concept introduced here — `httpx.MockTransport`:**
Unlike `ASGITransport` (Module 10G, which wraps your own FastAPI app), `MockTransport` intercepts requests with a custom handler function — used when there's no local app to wrap (e.g., testing against an external API). Handler signature: `def handler(request: httpx.Request) -> httpx.Response: return httpx.Response(200, json={...})`. Pass to client: `httpx.Client(transport=httpx.MockTransport(handler))`.

**Goal:** Build a complete, typed, packaged CLI tool called `file-sync` that:
- Walks a local directory for files matching a pattern (`pathlib` + `re`)
- POSTs each file's metadata to a configurable HTTP endpoint (`httpx.AsyncClient`)
- Validates the server response with a Pydantic model
- Respects a concurrency limit (`asyncio.Semaphore`)
- Is packaged with `pyproject.toml`, entry point, and passes `mypy --strict`

---

### Challenge 12A — CLI scaffold
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `argparse` defines `--dir`, `--pattern`, `--endpoint` (required), `--concurrency` (default 5), `--version`.
- [ ] Invoking with a required arg missing → nonzero exit (`SystemExit`).

Stub out `file_sync/main.py` with `argparse`:
- `--dir` (required): directory to scan
- `--pattern` (required): filename regex
- `--endpoint` (required): HTTP URL to POST to
- `--concurrency` (default 5): max parallel uploads
- `--version`: prints version

**Hints:**
1. "Use `argparse.ArgumentParser`. Each `--arg` is `parser.add_argument('--arg', required=True)`."
2. "For `--version`: `parser.add_argument('--version', action='version', version=__version__)`. Use `importlib.metadata.version` for `__version__`."
3. "Type-annotate the return of `parse_args()` as `argparse.Namespace` — or build a typed `Config` dataclass and populate it from `args`."

---

### Challenge 12B — typed directory walker
> 🧪 **pytest-verified.** Fill `solutions/challenge_12b.py`. Verify: `uv run pytest tests/test_challenge_12b.py`. Don't read the test's expected values before attempting (honor system).

Write `scan_directory(root: str, pattern: str) -> list[Path]` that returns all files matching the regex pattern.

**Hints:**
1. "Reuse knowledge from 9A and 9B: `Path.rglob('*')` + `re.search(pattern, f.name)`."
2. "`[f for f in Path(root).rglob('*') if f.is_file() and re.search(pattern, f.name)]` — filter directories out with `.is_file()`."

---

### Challenge 12C — async uploader with Pydantic response
> 🧪 **pytest-verified.** Fill `solutions/challenge_12c.py`. Verify: `uv run pytest tests/test_challenge_12c.py`. Don't read the test's expected values before attempting (honor system).

Write `upload_file(client: httpx.AsyncClient, path: Path, endpoint: str) -> UploadResult` where `UploadResult(BaseModel)` validates the server response. The server returns `{"ok": True, "bytes_received": int}` — define `UploadResult` accordingly. Simulate the server with `httpx.MockTransport` in tests.

**Hints:**
1. "What Pydantic class validates a dict into a typed model? What httpx method POSTs JSON?"
2. "`r = await client.post(endpoint, json={'name': path.name, 'size': path.stat().st_size})`. Parse response: `UploadResult.model_validate(r.json())`."
3. "For tests: define `def handler(req: httpx.Request) -> httpx.Response:` that returns `httpx.Response(200, json={'ok': True, 'bytes_received': 12})`. Pass as `httpx.MockTransport(handler)` — see Module 12 intro for the pattern."
4. "Full test skeleton: `transport = httpx.MockTransport(handler); async with httpx.AsyncClient(transport=transport) as c: result = await upload_file(c, Path('test.txt'), 'http://fake/upload'); assert result.ok is True; assert result.bytes_received == 12`"

---

### Challenge 12D — wire together with Semaphore
> 🧪 **pytest-verified.** Fill `solutions/challenge_12d.py`. Verify: `uv run pytest tests/test_challenge_12d.py`. Don't read the test's expected values before attempting (honor system).

Write `sync_all(paths: list[Path], endpoint: str, concurrency: int) -> list[UploadResult]` that uploads all files with bounded concurrency.

**Hints:**
1. "Which asyncio primitive limits how many coroutines run at once?"
2. "`sem = asyncio.Semaphore(concurrency)`. Each upload coroutine does `async with sem: result = await upload_file(...)`."
3. "`asyncio.gather(*[bounded_upload(c, p, endpoint) for p in paths])` — define `bounded_upload` as the semaphore-wrapped coroutine."
4. "Full skeleton: `async def sync_all(paths, endpoint, concurrency): sem = asyncio.Semaphore(concurrency); async with httpx.AsyncClient() as c: async def bounded(p): async with sem: return await upload_file(c, p, endpoint); return list(await asyncio.gather(*[bounded(p) for p in paths]))`"

---

### Challenge 12E — mypy strict compliance
> 👁 **CC-verified.**

**Acceptance:**
- [ ] `uv run mypy src/file_sync/` → exit 0.

Run `uv run mypy src/file_sync/`. Fix all errors. (The `--package` scaffold uses a `src/` layout — the package path is `src/file_sync/`, not `file_sync/`. `strict = true` is already set in `pyproject.toml` — no need to pass `--strict` on the command line.)

Common errors to expect:
- Missing return type annotations
- `list` instead of `list[Path]`
- Untyped `argparse.Namespace` attributes
- Missing `-> None` on `main()`

**Hints:**
1. "mypy error `Function is missing a return type annotation` — add `-> ReturnType` to every function."
2. "mypy error `Need type annotation for 'x'` — add `: TypeName` to the variable declaration."
3. "For `argparse.Namespace`: cast or use a typed `Config` dataclass populated from `vars(args)`."

---

## Quick-Reference: Interview Hot Topics

These are the specific questions most likely to come up verbally. Know the answer without hesitation.

| Topic | Know This |
|-------|-----------|
| GIL | What it is, when it matters, workarounds (multiprocessing, asyncio, C extensions) |
| `is` vs `==` | Identity vs equality; integer interning gotcha |
| Mutable defaults | Why bad, canonical fix |
| `*args` / `**kwargs` | Syntax, ordering rules, forwarding pattern |
| List vs tuple | Mutability, hashability, use cases |
| `__new__` vs `__init__` | `__new__` creates, `__init__` initializes; used in singleton, immutable subclasses |
| Generator vs list comp | Memory, laziness, when to prefer each |
| `@staticmethod` vs `@classmethod` | No implicit arg vs `cls` arg; factory pattern with classmethod |
| `property` | Getter/setter without breaking API |
| Deep vs shallow copy | `copy.copy` vs `copy.deepcopy`; gotchas with nested mutables |
| `__slots__` | Memory optimization, disables `__dict__` |
| MRO / `super()` | C3 linearization, cooperative inheritance |
| `asyncio` event loop | Single-threaded cooperative multitasking, `await` yields control |
| `with` statement | `__enter__`/`__exit__`, contextlib alternatives |
| `None` check | `if x is None` not `if x == None` |
| Dict insertion order | Guaranteed from Python 3.7+ (CPython 3.6+) |
| `f-string` vs `.format()` | f-strings faster; `.format()` useful for deferred/template strings |
| Walrus `:=` | Assignment expression, useful in while/comprehension |
| `match`/`case` | Structural pattern matching (3.10+) |
| `TypeVar`, `Generic` | How to write typed generic classes/functions |
| `pathlib` | `Path.rglob()`, `.stat()`, `.read_text()` — prefer over `os.path` |
| `re` | Named groups `(?P<name>...)`, `compile` once, `groupdict()` |
| `datetime` | Naive vs aware (`timezone.utc`), `strptime`/`strftime`, `timedelta` |
| `subprocess` | `run(check=True, capture_output=True, text=True)`, `CalledProcessError.stderr` |
| `json` | Custom encoder (`default`), decoder (`object_hook`) |
| `httpx` | `raise_for_status()`, `AsyncClient`, `ASGITransport` for testing |
| Pydantic | `BaseModel`, `Field(gt=0)`, `@field_validator`, `model_validate()` |
| FastAPI | `Depends` = per-request DI, `@app.middleware('http')`, `TestClient` |
| `pyproject.toml` | `[build-system]` required for entry points; `uv init --package` |
| `uv` | `uv add`, `uv add --dev`, `uv run`, `uv build`, `uv sync --no-dev` |

---

## End-of-Day Self-Assessment

> CC: Run the user through these verbally. No code — just Q&A. For each, note whether it feels shaky, solid, or nailed — no numeric score; flag the shaky ones for review.

1. Explain the GIL and when you'd choose `threading` vs `multiprocessing` vs `asyncio`.
2. What happens when you use a mutable object as a default argument?
3. Walk through Python's MRO on a diamond inheritance (`D(B,C)`, `B(A)`, `C(A)`).
4. What's the difference between a generator function and a generator expression?
5. When would you write a descriptor instead of a `property`?
6. What does `@functools.wraps` do and why does it matter?
7. How does `asyncio.gather` differ from `asyncio.wait`?
8. What does `__slots__` do and when should you use it?
9. Explain structural subtyping with `Protocol` vs nominal with `ABC`.
10. What's the difference between `copy.copy` and `copy.deepcopy`? When does `copy.copy` surprise you?

---

## Completion Reference

Track pass/fail completion, not points:

- **🧪 pytest-verified:** `[passing / 22]` — a challenge counts done when `uv run pytest tests/test_challenge_<id>.py` is green.
- **👁 CC-verified:** `[done / 17]` — counts done when every `Acceptance` checklist item passes.

Module 0 is pass/fail setup. Module 12 (capstone, optional) is tracked separately and does not count toward the 22 + 17.
