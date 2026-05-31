import pytest

from solutions.challenge_6a import download_all


@pytest.mark.challenge("6A")
async def test_returns_one_tuple_per_url() -> None:
    urls = [f"u{i}" for i in range(8)]
    results = await download_all(urls, concurrency=3)
    assert len(results) == 8
    assert {u for u, _ in results} == set(urls)
    assert all(isinstance(elapsed, float) and elapsed >= 0 for _, elapsed in results)
