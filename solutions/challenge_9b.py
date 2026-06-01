"""Challenge 9B — parse structured log lines into a dict using named regex groups.

Write parse_log_line(line) that parses log lines in the format:
  YYYY-MM-DD HH:MM:SS LEVEL message

Where LEVEL is one of: INFO, WARN, ERROR

Requirements:
- Returns a dict with exactly these keys: 'date', 'time', 'level', 'message'
- Returns None if the line does not match the expected format
- Compile the pattern once at module level (outside the function)
- Use named capture groups (?P<name>...) so groupdict() builds the result

Examples:
    parse_log_line("2024-01-15 10:30:00 INFO server started")
    # {'date': '2024-01-15', 'time': '10:30:00', 'level': 'INFO',
    #  'message': 'server started'}

    parse_log_line("2024-01-15 10:30:00 ERROR disk full")
    # {'date': '2024-01-15', 'time': '10:30:00', 'level': 'ERROR',
    #  'message': 'disk full'}

    parse_log_line("not a log line")  # None
    parse_log_line("")                # None

Verify: uv run pytest tests/test_challenge_9b.py
"""


def parse_log_line(line: str) -> dict[str, str] | None:
    raise NotImplementedError
