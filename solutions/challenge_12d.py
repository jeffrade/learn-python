"""Module 12D — upload many files with bounded concurrency."""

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
