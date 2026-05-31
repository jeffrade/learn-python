# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A Python study guide (`python3_study_day.md`) designed for interactive use with Claude Code as a tutor. Target user: Java developer learning Python. No runnable code, no build system — content only.

## Running the study guide

To use the guide interactively:
```
"Let's work through python3_study_day.md — start at Module 0 and run me through it interactively."
```

## Guide structure

13 modules (0–12), ~1990 lines:

| Module | Topic | Scope |
|---|---|---|
| 0 | Environment Setup (uv, Python 3.11, deps) | Pass/fail, no score |
| 1–8 | Core Python (data model, generators, decorators, OOP, types, concurrency, error handling, testing) | 2 challenges each |
| 9 | Standard Library (pathlib, re, datetime, subprocess, json) | 5 challenges |
| 10 | Web & API (httpx, Pydantic v2, FastAPI, Depends, Middleware) | 7 challenges |
| 11 | Packaging & Tooling (pyproject.toml, uv, entry points) | 6 challenges |
| 12 | Integration Capstone — `file-sync` CLI | 5 challenges (optional) |

**Completion:** pass/fail count `[pytest-verified / 22] + [CC-verified / 17]`. No numeric scoring. Module 0 pass/fail; Module 12 optional, tracked separately.

## CC tutor behavior

When running the guide interactively, Claude Code must follow the Ground Rules at the top of the file:
- Present concept → show snippet → issue challenge → run the verdict (`uv run pytest tests/test_challenge_<id>.py` for 🧪; the `Acceptance` checklist for 👁) → on red, name the failing case → ask one "why" question. CC never judges correctness or edits the user's solution.
- **Hint system:** deliver ONE pre-defined hint per "hint" request, in sequence. Never skip ahead. Reset index on new challenge. On session resume, restart at hint 1 for current challenge. When all hints exhausted: "All hints used — here's the solution walkthrough:"
- Track completion `[pytest-verified passing / 22] + [CC-verified done / 17]`, not points.

## Key technical decisions baked into the guide

- **uv only** — `uv run` for all commands, never activate venv manually
- **Flat project** (`uv init learn-python`) for Modules 0–10; **packaged project** (`uv init --package`) for Module 11+ (required for `[project.scripts]` entry points)
- **mypy only** for static typing (`strict = true` in `pyproject.toml`) — pyright is not used
- **httpx 0.28+**: async tests use `AsyncClient(transport=ASGITransport(app=app))`, NOT deprecated `app=` kwarg
- `asyncio_mode = "auto"` in `[tool.pytest.ini_options]` requires `pytest-asyncio` dev dep

## Working on challenges/tests (for editing/extending)

- Progress + verdict: `uv run pytest -m challenge`; gate types check with `uv run mypy solutions/ tests/ conftest.py` (strict — must stay clean).
- Fresh baseline is **43 failed / 3 passed**, not all-red: 5B (protocol-satisfaction), 7B (hierarchy), 8B (unknown-type raises) pass on bare stubs by design — other tests gate those.
- mypy strict on tests: annotate fixture params (`tmp_path: Path`; `fake_clock: Clock` via `from conftest import Clock`); never a bare `list`.
- Packaged projects (Module 11+, `uv init --package`) use a `src/` layout → run mypy/ruff on `src/<pkg>/`, not `<pkg>/`.
- When adding or changing a challenge, validate the gate with a simulated-student subagent (correct solution + ~25% plausible-wrong injection) to confirm the test/checklist actually catches wrong answers.

## Guide status (as of 2026-05-30)

Guide redesign is **implemented and validated** (spec + plan since removed). Deterministic verdicts are live:
- 22 pytest-verified challenges — `solutions/challenge_<id>.py` stub + `tests/test_challenge_<id>.py`, `@pytest.mark.challenge` marker, `conftest.py` `fake_clock`. Progress run: `uv run pytest -m challenge` (fresh state = all red until solved; 3 intentionally pass on bare stubs).
- 17 CC-verified challenges — each has a fixed `**Acceptance:**` checklist in `python3_study_day.md`.
- Numeric scoring dropped → pass/fail completion count `[pytest / 22] + [CC / 17]`. CC stays as interactive tutor only (concepts, hints, runs the verdict — never judges or edits solutions).
- Offline-safe: `.venv` populated from Module 0; execution needs only `uv run pytest`/`uv run mypy`, never `uv add`.

Both challenge tracks were validated end-to-end via simulated-student subagent runs (correct + ~29% plausible-wrong injection); all gate mismatches found in the CC track were fixed.

**When running the guide and user hits a confusing/wrong section:** fix inline via Opus subagent, log the issue as a new file in `docs/todos/`.

**User's Java instincts are sound.** When Python behavior conflicts with Java logic, validate the instinct first — the guide may be wrong, not the user.

## Verification

Run user solutions with `uv run python <file>.py` or `uv run pytest` (once tests exist). uv will emit DEBUG logs — expected, not an error (UV_LOG or RUST_LOG set in environment).

## Docs

- `docs/todos/` — pending run-through issues (currently empty; the redesign's were all resolved)
- `docs/superpowers/{specs,plans}/` — transient design specs / implementation plans (git-ignored; created per-effort, removed when done)
