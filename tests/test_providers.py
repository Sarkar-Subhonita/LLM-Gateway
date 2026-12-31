import asyncio

import httpx
import pytest

from app.providers.base import ProviderError, post_json
from app.providers.mock import MockProvider
from app.schemas import ChatRequest

REQUEST = ChatRequest(model="x", messages=[{"role": "user", "content": "hello"}])


def test_mock_reply():
    out = asyncio.run(MockProvider().complete(REQUEST, "mock-1"))
    assert out.content == "mock reply to: hello"


def test_mock_failure():
    with pytest.raises(ProviderError) as exc:
        asyncio.run(MockProvider(failure_rate=1.0).complete(REQUEST, "mock-1"))
    assert exc.value.retryable is True


@pytest.mark.parametrize("upstream,status,retryable", [
    (400, 400, False), (401, 502, False), (429, 429, True), (503, 502, True)])
def test_error_mapping(upstream, status, retryable):
    async def run():
        transport = httpx.MockTransport(lambda _: httpx.Response(upstream))
        async with httpx.AsyncClient(transport=transport) as c:
            await post_json(c, "http://x", {})
    with pytest.raises(ProviderError) as exc:
        asyncio.run(run())
    assert (exc.value.status, exc.value.retryable) == (status, retryable)