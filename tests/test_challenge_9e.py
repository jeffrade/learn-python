from datetime import datetime
from pathlib import Path

import pytest

from solutions.challenge_9e import find_dated_files


@pytest.mark.challenge("9E")
def test_dated_files_newest_first(tmp_path: Path) -> None:
    (tmp_path / "log-2024-01-15.txt").write_text("a")
    (tmp_path / "log-2024-03-20.txt").write_text("b")
    (tmp_path / "nodate.txt").write_text("c")  # ignored
    result = find_dated_files(str(tmp_path), r"log-(?P<date>\d{4}-\d{2}-\d{2})")
    assert [dt for dt, _ in result] == [datetime(2024, 3, 20), datetime(2024, 1, 15)]
