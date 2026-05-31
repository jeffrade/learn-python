from pathlib import Path

import httpx
import pytest

from solutions.challenge_12c import upload_file


@pytest.mark.challenge("12C")
async def test_upload_file(tmp_path: Path) -> None:
    f = tmp_path / "x.txt"
    f.write_text("hello")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "bytes_received": 5})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await upload_file(client, f, "http://fake/upload")

    assert result.ok is True
    assert result.bytes_received == 5
