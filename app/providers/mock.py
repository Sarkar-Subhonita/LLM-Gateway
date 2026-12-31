"""A fake provider you can make slow, flaky or dead. No network, no cost."""
import asyncio
import random

from app.providers.base import Provider, ProviderError
from app.schemas import ChatRequest, ProviderResponse, Usage


class MockProvider(Provider):
    def __init__(self, latency_ms: int = 0, failure_rate: float = 0.0):
        self.latency_ms = latency_ms
        self.failure_rate = failure_rate

    async def complete(self, request: ChatRequest, model_id: str) -> ProviderResponse:
        await asyncio.sleep(self.latency_ms / 1000)

        if random.random() < self.failure_rate:
            raise ProviderError(502, "Mock provider failure", retryable=True)

        answer = f"mock reply to: {request.messages[-1].content}"
        return ProviderResponse(
            content=answer,
            finish_reason="stop",
            usage=Usage(
                prompt_tokens=sum(len(m.content.split()) for m in request.messages),
                completion_tokens=len(answer.split()),
            ),
            dropped_params=self.dropped(request),
        )