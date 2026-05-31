from pathlib import Path

import pytest

from solutions.challenge_9a import list_python_files


@pytest.mark.challenge("9A")
def test_lists_py_files_by_size_desc(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x" * 10)
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.py").write_text("y" * 30)
    (tmp_path / "c.txt").write_text("z" * 50)  # ignored — not .py
    assert list_python_files(str(tmp_path)) == [("b.py", 30), ("a.py", 10)]
