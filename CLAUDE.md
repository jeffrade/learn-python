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

13 modules (0–12), ~1846 lines:

| Module | Topic | Scope |
|---|---|---|
| 0 | Environment Setup (uv, Python 3.11, deps) | Pass/fail, no score |
| 1–8 | Core Python (data model, generators, decorators, OOP, types, concurrency, error handling, testing) | 2 challenges each |
| 9 | Standard Library (pathlib, re, datetime, subprocess, json) | 5 challenges |
| 10 | Web & API (httpx, Pydantic v2, FastAPI, Depends, Middleware) | 7 challenges |
| 11 | Packaging & Tooling (pyproject.toml, uv, entry points) | 6 challenges |
| 12 | Integration Capstone — `file-sync` CLI | 5 challenges (optional) |

**Scoring:** 34 pts max (Modules 1–11), 5 bonus pts (Module 12).

## CC tutor behavior

When running the guide interactively, Claude Code must follow the Ground Rules at the top of the file:
- Present concept → show snippet → issue challenge → verify user code → explain delta → ask one "why" question
- **Hint system:** deliver ONE pre-defined hint per "hint" request, in sequence. Never skip ahead. Reset index on new challenge. On session resume, restart at hint 1 for current challenge. When all hints exhausted: "All hints used — here's the solution walkthrough:"
- Keep running score `[Modules Done / 11 required + 1 optional]`

## Key technical decisions baked into the guide

- **uv only** — `uv run` for all commands, never activate venv manually
- **Flat project** (`uv init learn-python`) for Modules 0–10; **packaged project** (`uv init --package`) for Module 11+ (required for `[project.scripts]` entry points)
- **mypy only** for static typing (`strict = true` in `pyproject.toml`) — pyright is not used
- **httpx 0.28+**: async tests use `AsyncClient(transport=ASGITransport(app=app))`, NOT deprecated `app=` kwarg
- `asyncio_mode = "auto"` in `[tool.pytest.ini_options]` requires `pytest-asyncio` dev dep

## Guide status (as of 2026-05-30)

Guide redesign is spec'd AND planned — implementation **not yet started**.
- Spec (rationale): `docs/superpowers/specs/2026-05-30-pytest-test-redesign-design.md`
- Plan (executable, INLINE mode): `docs/superpowers/plans/2026-05-30-pytest-test-redesign.md` — its **"Session Handoff & Resume State"** section is the source of truth for resuming; to continue, work that plan top-to-bottom (sub-skill: `superpowers:executing-plans`).

Core direction: deterministic verdicts — pytest-verified challenges (pre-written stub + test) for 22 testable challenges; fixed acceptance-criteria checklists for 17 app/process challenges; numeric scoring dropped → pass/fail completion count. CC stays as interactive tutor only (concepts, hints, runs the verdict — never judges or edits solutions). Offline-safe: `.venv` populated from Module 0; execution needs only `uv run pytest`/`uv run mypy`, never `uv add`.

**When running the guide and user hits a confusing/wrong section:** fix inline via Opus subagent, log the issue as a new file in `docs/todos/`.

**User's Java instincts are sound.** When Python behavior conflicts with Java logic, validate the instinct first — the guide may be wrong, not the user.

## Verification

Run user solutions with `uv run python <file>.py` or `uv run pytest` (once tests exist). uv will emit DEBUG logs — expected, not an error (UV_LOG or RUST_LOG set in environment).

## Docs

- `docs/superpowers/specs/` — design specs for guide improvements
- `docs/superpowers/plans/` — implementation plans
