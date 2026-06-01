"""Challenge 6A — async downloader with bounded concurrency using asyncio.Semaphore.

Write an async function download_all(urls, concurrency=5) that:
- Simulates each "download" with await asyncio.sleep(random.random())
- Caps concurrent downloads to at most `concurrency` at a time using asyncio.Semaphore
- Returns a list of (url, elapsed_seconds) tuples in the same order as input urls
- Uses asyncio.gather to run downloads concurrently

Requirements:
- Each download coroutine must acquire the semaphore before sleeping (and release after)
- Elapsed time is measured with time.perf_counter() per individual download
- The function signature is: async def download_all(urls, concurrency=5)
- Return list length equals len(urls); each element is (url: str, elapsed: float)

Examples:
    import asyncio
    urls = [f"https://example.com/{i}" for i in range(8)]
    results = asyncio.run(download_all(urls, concurrency=3))
    len(results)      # 8
    results[0][0]     # 'https://example.com/0'
    results[0][1]     # float >= 0.0  (elapsed seconds)

Verify: uv run pytest tests/test_challenge_6a.py
"""


async def download_all(
    urls: list[str], concurrency: int = 5
) -> list[tuple[str, float]]:
    raise NotImplementedError
