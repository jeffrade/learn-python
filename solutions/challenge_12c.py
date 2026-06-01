"""Challenge 12C — async file uploader with Pydantic-validated server response.

UploadResult is already defined here — do not change it. It models the server
response: {"ok": true, "bytes_received": <int>}.

Implement upload_file(client, path, endpoint) that:
- POSTs file metadata to endpoint as JSON:
  {"name": path.name, "size": path.stat().st_size}
- Parses the response body into an UploadResult via
  UploadResult.model_validate(r.json())
- Returns the validated UploadResult
- client is an httpx.AsyncClient (already open — do not create or close it here)

Requirements:
- Use await client.post(endpoint, json={...}) to send the request
- Do not open or close the client — caller manages its lifecycle
- The test injects a MockTransport so no real server is needed

Examples (in an async context):
    import httpx

    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"ok": True, "bytes_received": 42})

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        result = await upload_file(client, Path("test.txt"), "http://fake/upload")
    result.ok             # True
    result.bytes_received # 42

Verify: uv run pytest tests/test_challenge_12c.py
"""

from pathlib import Path

import httpx
from pydantic import BaseModel


class UploadResult(BaseModel):
    ok: bool
    bytes_received: int


async def upload_file(
    client: httpx.AsyncClient, path: Path, endpoint: str
) -> UploadResult:
    raise NotImplementedError
