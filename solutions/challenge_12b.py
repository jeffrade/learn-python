"""Challenge 12B — typed directory walker: return files matching a regex pattern.

Write scan_directory(root, pattern) that walks root recursively and returns all
files whose name matches the regex pattern.

Requirements:
- Searches all subdirectories (use Path.rglob('*'))
- Skips directories — returns only files (use .is_file())
- Filters by re.search(pattern, f.name) — partial match is fine
- Returns a list[Path] (full paths, not just names)
- Returns [] if root has no matching files
- Order is not specified (tests sort before comparing)

Examples:
    # Given: /tmp/proj/main.py, /tmp/proj/sub/util.py, /tmp/proj/README.md
    scan_directory('/tmp/proj', r'[.]py$')
    # [Path('/tmp/proj/main.py'), Path('/tmp/proj/sub/util.py')]
    # (order may vary)

    scan_directory('/tmp/proj', r'^README')
    # [Path('/tmp/proj/README.md')]

    scan_directory('/tmp/proj', r'[.]json$')
    # []

Verify: uv run pytest tests/test_challenge_12b.py
"""

from pathlib import Path


def scan_directory(root: str, pattern: str) -> list[Path]:
    raise NotImplementedError
