from pathlib import Path

import pytest

from solutions.challenge_12b import scan_directory


@pytest.mark.challenge("12B")
def test_scan_filters_by_regex(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "b.log").write_text("y")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "c.txt").write_text("z")
    result = scan_directory(str(tmp_path), r"\.txt$")
    assert sorted(p.name for p in result) == ["a.txt", "c.txt"]
