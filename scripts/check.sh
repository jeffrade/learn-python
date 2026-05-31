#!/usr/bin/env bash
# Pre-PR checks for contributors (run via `make check`).
# NOT part of the learning guide — verifies code quality before opening a PR.
#
# Scope = the code this repo owns and type-gates: challenge stubs, their tests,
# and the shared fixtures. The challenge suite is intentionally RED until a
# learner solves it, so here we only assert it *collects* cleanly (no import
# errors); we never assert it passes.
set -uo pipefail

cd "$(dirname "$0")/.." || exit 2

TARGETS=(solutions tests conftest.py)
fail=0

run() {
	local label="$1"
	shift
	echo "→ ${label}"
	if "$@"; then
		echo "  ✓ ${label}"
	else
		echo "  ✗ ${label}"
		fail=1
	fi
}

run "ruff lint"            uv run ruff check "${TARGETS[@]}"
run "ruff format (check)"  uv run ruff format --check "${TARGETS[@]}"
run "mypy (strict)"        uv run mypy "${TARGETS[@]}"
run "pytest collect (challenge stubs)" uv run pytest -m challenge --collect-only -q

# Any non-challenge tests a contributor adds MUST pass. pytest exit 5 = "no
# tests collected", which is fine here (the repo ships none by default).
echo "→ pytest (non-challenge)"
out="$(uv run pytest -m 'not challenge' -q 2>&1)"
rc=$?
if [ "${rc}" -eq 0 ] || [ "${rc}" -eq 5 ]; then
	echo "  ✓ pytest (non-challenge)"
else
	echo "  ✗ pytest (non-challenge)"
	printf '%s\n' "${out}" | tail -20
	fail=1
fi

echo
if [ "${fail}" -ne 0 ]; then
	echo "✗ checks failed"
	exit 1
fi
echo "✓ all checks passed"
