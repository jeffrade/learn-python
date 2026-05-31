# learn-python

Interactive Python study guide for **Java developers**, run through Claude Code as your tutor.

## Start

```bash
claude
```
Then say:
> Work through python3_study_day.md — start at Module 0, run me through it interactively.

## What you get

13 modules (0–12): setup → core Python → stdlib → web/API (FastAPI + httpx) → packaging → capstone CLI.

- **39 challenges, deterministic verdicts** — 22 pytest-verified (`uv run pytest -m challenge`), 17 with fixed acceptance checklists.
- Claude tutors (concepts, hints, runs the verdict) — never grades subjectively or edits your code.

Needs [uv](https://docs.astral.sh/uv/). No manual venv activation.
