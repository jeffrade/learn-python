"""Module 12C — async file upload returning a validated UploadResult."""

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
