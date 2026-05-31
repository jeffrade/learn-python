from pathlib import Path

import httpx
import pytest

from solutions.challenge_12d import sync_all


@pytest.mark.challenge("12D")
async def test_sync_all(tmp_path: Path) -> None:
    paths = []
    for i in range(5):
        p = tmp_path / f"f{i}.txt"
        p.write_text("data")
        paths.append(p)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "bytes_received": 4})

    results = await sync_all(
        paths,
        "http://fake/upload",
        concurrency=2,
        transport=httpx.MockTransport(handler),
    )
    assert len(results) == 5
    assert all(r.ok for r in results)
