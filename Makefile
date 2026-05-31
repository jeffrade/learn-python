# Note to LLMs: DO NOT MUDDY THIS FILE UP. Create a bash script in scripts/ if complex logic is needed.
#
# Contributor/developer tooling ONLY — not part of the python3_study_day.md learning guide.

# --- PUBLIC TARGETS (user-facing) -------------------------------------------

.PHONY: help check

help:
	@echo "Contributor commands (not part of the study guide):"
	@echo "  make check  - Run all pre-PR Python checks (ruff lint + format, mypy strict, pytest collection)"

check:
	@scripts/check.sh
