"""Module 9E — walk a tree, keep files whose name matches a date regex, newest first."""

from datetime import datetime
from pathlib import Path


def find_dated_files(root: str, pattern: str) -> list[tuple[datetime, Path]]:
    raise NotImplementedError
