"""Challenge 12D — upload many files with bounded concurrency via asyncio.Semaphore.

Write sync_all(paths, endpoint, concurrency, transport=None) that:
- Opens one httpx.AsyncClient (pass transport to it when not None)
- Uploads all paths to endpoint concurrently using upload_file from challenge_12c
- Limits concurrent uploads to at most `concurrency` via asyncio.Semaphore
- Returns a list[UploadResult] in the same order as paths
- Uses asyncio.gather to run all uploads concurrently

Requirements:
- sem = asyncio.Semaphore(concurrency) — each upload acquires the semaphore
- All uploads share the same AsyncClient
- transport parameter lets tests inject a MockTransport (pass through to AsyncClient)
- Return order must match paths order (asyncio.gather preserves order)

Examples (in an async context):
    import httpx

    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "bytes_received": 10})

    paths = [Path("a.txt"), Path("b.txt"), Path("c.txt")]
    transport = httpx.MockTransport(handler)
    results = await sync_all(paths, "http://fake/upload", concurrency=2,
                             transport=transport)
    len(results)      # 3
    results[0].ok     # True

Verify: uv run pytest tests/test_challenge_12d.py
"""

from pathlib import Path

import httpx

from solutions.challenge_12c import UploadResult


async def sync_all(
    paths: list[Path],
    endpoint: str,
    concurrency: int,
    transport: httpx.BaseTransport | None = None,
) -> list[UploadResult]:
    raise NotImplementedError
