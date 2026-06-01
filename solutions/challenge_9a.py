"""Challenge 9A — recursive .py file listing sorted by size descending.

Write list_python_files(root) that walks a directory tree and returns every
.py file found, sorted largest-first by byte size.

Requirements:
- Searches root recursively (all subdirectories)
- Returns only .py files (not .pyc, not directories)
- Returns list of (filename, size_in_bytes) tuples
  - filename is the file's name only (not the full path)
  - size_in_bytes is an int (bytes)
- Sorted by size descending (largest first)
- Empty directory → []

Examples:
    # Given a tree:
    #   /tmp/proj/main.py     (300 bytes)
    #   /tmp/proj/sub/util.py (100 bytes)
    #   /tmp/proj/sub/big.py  (500 bytes)

    list_python_files('/tmp/proj')
    # [('big.py', 500), ('main.py', 300), ('util.py', 100)]

Verify: uv run pytest tests/test_challenge_9a.py
"""


def list_python_files(root: str) -> list[tuple[str, int]]:
    raise NotImplementedError
