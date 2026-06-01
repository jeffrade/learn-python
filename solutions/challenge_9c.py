"""Challenge 9C — parse a naive timestamp, apply an hour offset, return UTC ISO 8601.

Write normalize_timestamp(s, offset_hours) that:
1. Parses s as a naive datetime in the format 'YYYY-MM-DD HH:MM'
2. Adds offset_hours as a timedelta
3. Attaches UTC timezone (treat the result as UTC)
4. Returns an ISO 8601 string ending in '+00:00'

Requirements:
- Input format is exactly '%Y-%m-%d %H:%M' (no seconds)
- offset_hours can be negative (subtract hours)
- Output must include timezone offset: '2024-01-15T12:30:00+00:00'
- Use datetime.strptime, timedelta, and timezone.utc from the datetime module

Examples:
    normalize_timestamp('2024-01-15 10:00', 2)
    # '2024-01-15T12:00:00+00:00'

    normalize_timestamp('2024-01-15 10:00', -3)
    # '2024-01-15T07:00:00+00:00'

    normalize_timestamp('2024-01-15 23:00', 2)
    # '2024-01-16T01:00:00+00:00'  (rolls over midnight)

Verify: uv run pytest tests/test_challenge_9c.py
"""


def normalize_timestamp(s: str, offset_hours: int) -> str:
    raise NotImplementedError
