"""Challenge 9E — dated file walker: find files with a date in their name, newest first.

Write find_dated_files(root, pattern) that:
1. Walks root recursively with pathlib
2. Keeps only files whose name matches the regex `pattern` AND the match has a
   named capture group 'date' — e.g. r'(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})'
3. Parses the date from the match's 'date' group
4. Returns (datetime, Path) tuples sorted newest-first

Requirements:
- Use Path.rglob('*') for traversal; skip directories (use .is_file())
- Use re.search(pattern, f.name) to test and extract the date group
- Only keep files where the match has a 'date' key in groupdict()
- Parse date with datetime.strptime(m.group('date'), '%Y-%m-%d')
- Sort descending by the parsed datetime (newest first)
- Returns [] if no files match

Examples:
    # Given files: report-2024-01-15.log, notes-2023-06-01.txt, README.md
    pattern = r'(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})'
    results = find_dated_files('/tmp/logs', pattern)
    # [(datetime(2024, 1, 15), Path('.../report-2024-01-15.log')),
    #  (datetime(2023, 6, 1),  Path('.../notes-2023-06-01.txt'))]

Verify: uv run pytest tests/test_challenge_9e.py
"""

from datetime import datetime
from pathlib import Path


def find_dated_files(root: str, pattern: str) -> list[tuple[datetime, Path]]:
    raise NotImplementedError
