# Study Guide Redesign — Deterministic pytest Verification

**Date:** 2026-05-30
**File target:** `python3_study_day.md` + new `solutions/`, `tests/`, `conftest.py`
**Author:** Jeff Rade

> **STATUS (2026-05-30):** Approved. Implementation plan written and **not yet executed** — see `docs/superpowers/plans/2026-05-30-pytest-test-redesign.md`; its "Session Handoff & Resume State" section is the source of truth for resuming. This file holds design rationale; the plan holds the executable steps.

---

## Summary

Replace non-deterministic Claude-Code (CC) verification of challenge solutions with deterministic, reproducible verdicts. Two mechanisms:

1. **pytest-verified challenges** (22): each ships a pre-written stub (signature + `raise NotImplementedError`) and a pre-written test file with hardcoded expected values. Verdict = `uv run pytest` green/red.
2. **CC-verified challenges** (17): challenges that can't be cleanly unit-tested (web apps, packaging, scaffolding, mypy-pass, the "write your own tests" challenge). Each gets a fixed **acceptance checklist** of observable probes (exit codes, HTTP status codes, header presence) baked into the guide, so any CC session reaches the same verdict.

CC's role narrows to interactive tutor: present concept → snippet → challenge → deliver sequential hints → run the verdict → explain delta on failure → ask one "why" question. CC no longer *judges* correctness; the test or the acceptance checklist does.

Numeric scoring is dropped entirely. Progress = count of passing challenges (e.g. `[14/22 pytest-verified passing]` plus CC-verified completions).

---

## Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Verification model | pytest for deterministic; acceptance checklist for the rest | Eliminates run-to-run CC variance — the redesign's core goal |
| Coverage boundary | Any deterministic challenge (incl. filesystem, timing, async) | Maximizes pytest coverage; only true app/process challenges fall back to CC |
| Layout | Flat per-challenge stub+test pairs | 1:1 mapping, fixed names, no custom tooling |
| Test visibility | Visible, honor system | Study context, not exam; tests are plain files, CC reminds user not to peek |
| Scoring | Pass/fail only, no points | Hard pytest verdict makes numeric scoring redundant; track completion count |
| Progress / grader | pytest itself via `-m challenge` marker | Already a dependency; no Makefile or custom runner to maintain |
| CC-verified verdict | Fixed acceptance checklist per challenge | Reproducible across sessions — observable commands + expected results |

---

## Architecture & Layout

```
learn-python/
├── python3_study_day.md          # guide — per-challenge verdict callouts; scoring tables removed
├── pyproject.toml                # register `challenge` pytest marker
├── conftest.py                   # shared fixtures: tmp_tree, fake clock, async config
├── solutions/
│   ├── __init__.py
│   ├── challenge_1a.py           # stub: signature + raise NotImplementedError
│   └── …                         # 22 stubs total
└── tests/
    ├── __init__.py
    ├── test_challenge_1a.py      # pre-written, imports solutions.challenge_1a
    └── …                         # 22 test files total
```

- Each test tagged `@pytest.mark.challenge("1A")`.
- `pyproject.toml` registers the marker to suppress `PytestUnknownMarkWarning`:
  ```toml
  [tool.pytest.ini_options]
  asyncio_mode = "auto"
  markers = ["challenge: tags a study-guide challenge test by its ID"]
  ```
- **One-challenge verdict:** `uv run pytest tests/test_challenge_1a.py`
- **Progress:** `uv run pytest -m challenge -q` → "X passed, Y failed" = completion count.
- Existing root files `vector.py` (1A) and `safe_append.py` (1B) migrate into `solutions/` and are deleted from root. The `print(...)` demo lines in `safe_append.py` are dropped (stubs must import side-effect-free).

---

## Challenge Contract (stub + test)

**Source of truth:** the guide's existing challenge text already specifies each function/class name and signature. The stub copies that signature verbatim; the guide is authoritative for the contract.

**Stub** — signature, docstring back-reference, loud failure when unfilled:
```python
# solutions/challenge_9b.py
def parse_log_line(line: str) -> dict[str, str] | None:
    """Module 9B — see python3_study_day.md. Returns dict with keys
    date, time, level, message; None if no match."""
    raise NotImplementedError
```

**Test** — imports the stub, asserts hardcoded values, covers happy path + edge cases the guide names:
```python
# tests/test_challenge_9b.py
import pytest
from solutions.challenge_9b import parse_log_line


@pytest.mark.challenge("9B")
def test_parses_valid_line() -> None:
    assert parse_log_line("2024-01-15 10:30:00 ERROR disk full") == {
        "date": "2024-01-15", "time": "10:30:00",
        "level": "ERROR", "message": "disk full",
    }


@pytest.mark.challenge("9B")
def test_returns_none_on_no_match() -> None:
    assert parse_log_line("garbage") is None
```

Contract rules:
- Symbol name + signature verbatim from the guide.
- Each test file covers happy path plus every edge case the guide's challenge text mentions.
- Stubs import side-effect-free (no top-level prints, no I/O at import).
- An unfilled stub raises `NotImplementedError`; its test fails in isolation and never blocks other challenges (separate files).

---

## pytest-verified Challenges (22)

| ID | Symbol | Test notes |
|---|---|---|
| 1A | `Vector` | `__repr__`, `__add__`, `__eq__`, `__slots__` behavior |
| 1B | `safe_append` | 3 calls → 3 independent lists |
| 2A | `running_average` | generator primed with `next`, `send()` sequence → running means |
| 2B | `two_card_hands` | **reworded** from print-based to `two_card_hands(ranks) -> list[tuple[str,str]]`; assert count + first hand |
| 3A | `rate_limit` | fake clock (conftest) — N calls ok, N+1 raises `RuntimeError` |
| 3B | `TypedAttr` | valid set ok; wrong type raises `TypeError`; get returns stored |
| 4A | `BankAccount` | deposit/withdraw; overdraft raises `ValueError` |
| 4B | `RegistryMeta` | subclass auto-registers; name present in registry |
| 5A | `Result[T]` | `.ok`/`.err`/`.unwrap`; unwrap on err raises `ValueError` |
| 5B | `Serializable` | structural conformance; `from_dict` round-trip |
| 6A | `download_all` | async (pytest-asyncio); **structure-only** asserts — result length, all URLs present, each `elapsed` is `float >= 0` (random timing not asserted) |
| 6B | `is_prime` | correctness over a known set (timing comparison not asserted) |
| 7A | `retry_call` | **reworded** from `@contextmanager` (a `with` body can't re-run) to a callable wrapper `retry_call(func, *, exception, attempts)`; fake clock; retries then re-raises |
| 7B | payment hierarchy + `describe_payment_error` | **reworded** dispatcher to `return` the message (not `print`); assert subclass relationships + per-type message, most-specific first |
| 8B | `serialize` (singledispatch) | int/str/list/dict cases; unknown type raises `TypeError` |
| 9A | `list_python_files` | `tmp_tree` fixture; recursive, sorted by size desc |
| 9B | `parse_log_line` | valid → dict; no match → `None` |
| 9C | `normalize_timestamp` | parse + offset + UTC ISO string |
| 9E | `find_dated_files` | `tmp_tree`; regex + date group; newest-first |
| 12B | `scan_directory` | `tmp_tree`; regex filter; dirs excluded |
| 12C | `upload_file` | `httpx.MockTransport`; `UploadResult` validates `{ok, bytes_received}` |
| 12D | `sync_all` | `MockTransport` + Semaphore; all results returned |

Module 12 is the optional capstone; 12B–12D still get tests but remain optional.

---

## CC-verified Challenges (17) — Acceptance Criteria

Each gets an `## Acceptance` block in the guide: a fixed checklist CC runs. Mark done only when every item passes. Every criterion is a command/probe + expected exit code, status code, or output.

### Module 8
**8A — ShoppingCart pytest suite (user writes the tests):**
- User's test file contains ≥1 `@pytest.fixture`, ≥1 `@pytest.mark.parametrize`, ≥1 `pytest.raises`.
- `uv run pytest <their_file>` → all green.
- Covers add-item, total calculation, and an overdraft/error case.

### Module 9
**9D — `run_cmd` (subprocess):**
- `run_cmd(["echo", "hi"])` → returns `"hi"` (stripped).
- `run_cmd(["false"])` (or a nonexistent command) → raises `RuntimeError`, message carries stderr.

### Module 10 (CC uses `MockTransport` / `TestClient` — no live network)
**10A — `get_json`:** MockTransport `200 json={"ok": true}` → returns `{"ok": True}`; `404` → `RuntimeError` whose message contains `404`.
**10B — `Product` (Pydantic):** valid construct ok; `price <= 0` raises `ValidationError`; `name == ""` raises `ValidationError`; `tags` defaults to `[]`.
**10C — CRUD routes (TestClient):** `GET /items` empty → `200`, `[]`; `POST /items {"name":"x","price":1.0}` → stores, echoes body; `GET /items/999` → `404`.
**10D — Pydantic models on routes:** `POST` returns `ItemOut` including an `id`; response excludes fields not in `ItemOut`; status `201`.
**10E — auth dependency:** missing `X-API-Key` → `401`; wrong key → `401`; correct key `test-key` → `200`.
**10F — timing middleware (sync TestClient):** response has header `x-process-time`; value parses as `float >= 0`.
**10G — async test client (ASGITransport):** async test asserts `x-process-time` present; `uv run pytest` on that test → green.

### Module 11
**11A — scaffold:** `file-auditor/pyproject.toml` has a `[build-system]` table; `src/file_auditor/` exists; `httpx` + `pydantic` in `[project] dependencies`; `pytest` + `mypy` in `[dependency-groups] dev`.
**11B — entry point:** `uv run file-auditor` → exit 0, prints message; after moving `main()`, `[project.scripts]` reads `file-auditor = "file_auditor.main:main"`; `uv run file-auditor` still exit 0.
**11C — dev/runtime split:** `uv run --no-dev python -c "import pytest"` → nonzero exit (`ModuleNotFoundError`); `uv run python -c "import pytest"` → exit 0.
**11D — ruff + mypy config:** `uv run mypy file_auditor/` → exit 0; `uv run ruff check file_auditor/` → exit 0.
**11E — version from metadata:** `uv run file-auditor --version` → prints the installed version string; when package not installed, code path yields `"dev"`.
**11F — package 9E as CLI:** `uv run dated-walker <dir> <pattern>` runs and lists matches; `uv run mypy .` → exit 0; `[project.scripts]` entry point present.

### Module 12 (optional capstone)
**12A — CLI scaffold:** `argparse` defines `--dir`, `--pattern`, `--endpoint` (all required), `--concurrency` (default 5), `--version`; invoking with a required arg missing → nonzero exit (`SystemExit`).
**12E — mypy strict:** `uv run mypy file_sync/` → exit 0.

---

## Shared Fixtures (`conftest.py`)

- **`tmp_tree`** (9A, 9E, 12B): builds a known directory/file structure under pytest's `tmp_path`; tests assert against it, never the real disk.
- **Fake clock** (3A, 7A): `monkeypatch` `time.time` / `time.sleep` to a controllable counter so rate-limit and retry-backoff tests are instant and deterministic.
- **Async** (6A, 12C, 12D): `asyncio_mode = "auto"` (already set) lets `async def test_*` run without per-test markers; 12C/D use `httpx.MockTransport` for deterministic, network-free responses.

---

## Guide (`python3_study_day.md`) Changes

1. **Per-challenge verdict callout.** Each challenge labeled either:
   - **🧪 pytest-verified** — "Fill `solutions/challenge_XX.py`. Verify: `uv run pytest tests/test_challenge_XX.py`."
   - **👁 CC-verified** — followed by the `## Acceptance` checklist block.
2. **Remove scoring.** Delete the "Scoring" / "Scoring Reference" tables and the `[Modules Done / N]` point math. Replace the Ground-Rules tracker line with a completion count: `[pytest-verified passing / 22] + [CC-verified done / 17]`.
3. **Hint system unchanged.** Sequential, one-at-a-time, reset per challenge — pedagogical, independent of scoring.
4. **CC tutor instruction update.** The verify step now runs pytest or the acceptance checklist instead of CC judging correctness. CC never edits the user's solution; on red it explains the failing case (expected vs actual) and the user retries.
5. **Honor-system note** added once in Ground Rules: tests live in `tests/` and are readable, but don't read expected values before attempting.

---

## Error Handling & Edge Cases

- **Unfilled stub:** `NotImplementedError` → that challenge's test fails; isolated, never blocks others.
- **Import errors in a stub:** surface as a test collection error for that file only (separate files prevent cross-contamination).
- **Async tests:** rely on `asyncio_mode = "auto"`; if `pytest-asyncio` is missing the option is silently ignored — already dev-dep'd in Module 0.
- **Filesystem tests:** always use `tmp_path`/`tmp_tree`; never touch the repo or real cwd.
- **mypy/ruff acceptance:** judged by exit code only, not parsed output, so they're stable across tool-version messages.

---

## Out of Scope

- Auto-grading harness beyond pytest's own pass/fail count (no web UI, no Makefile runner).
- Hiding test contents (chosen model is visible/honor-system).
- Converting Module 10/11 app challenges into pytest-verified ones — they stay CC-verified with acceptance checklists.
- Changing challenge *content*, **except** the four challenges reworded for testability (2B, 6A scope, 7A, 7B) where the redesign's goals (determinism, explicitness, better teaching) take precedence. No other challenge prompts change.

---

## Testing the Redesign

- Each pre-written test is validated by writing a known-correct reference solution into the stub, running `uv run pytest`, and confirming green; then reverting the stub to `raise NotImplementedError` and confirming the test goes red. (Reference solutions are not shipped — they're a build-time check.)
- `uv run pytest -m challenge -q` collects exactly 22 challenge-tagged test files.
- `uv run mypy solutions/ tests/ conftest.py` → exit 0 (strict mode already configured).
- Migrated 1A/1B solutions pass their tests after relocation.
