from abc import ABC, abstractmethod

import httpx

from app.schemas import ChatRequest, ProviderResponse


class ProviderError(Exception):
    def __init__(self, status: int, message: str, retryable: bool):
        super().__init__(message)
        self.status = status          # status the gateway returns to the client
        self.message = message
        self.retryable = retryable    # retry logic reads this


class Provider(ABC):
    # optional request fields this provider cannot honour
    unsupported: tuple[str, ...] = ("user",)

    @abstractmethod
    async def complete(self, request: ChatRequest, model_id: str) -> ProviderResponse: ...

    def dropped(self, request: ChatRequest) -> list[str]:
        return [f for f in self.unsupported if getattr(request, f) is not None]


async def post_json(client: httpx.AsyncClient, url: str, body: dict,
                    headers: dict | None = None) -> dict:
    """POST and map every failure to ProviderError."""
    try:
        response = await client.post(url, json=body, headers=headers)
    except httpx.TimeoutException:
        raise ProviderError(504, "Provider timed out", retryable=True)
    except httpx.TransportError:
        raise ProviderError(502, "Could not reach provider", retryable=True)

    code = response.status_code
    if code == 429:
        raise ProviderError(429, "Provider rate limit hit", retryable=True)
    if code >= 500:
        raise ProviderError(502, f"Provider error {code}", retryable=True)
    if code in (401, 403, 404):
        # our key or config is wrong, not the caller's request
        raise ProviderError(502, f"Gateway misconfigured for provider ({code})", retryable=False)
    if code >= 400:
        raise ProviderError(400, "Provider rejected the request", retryable=False)

    try:
        return response.json()
    except ValueError:
        raise ProviderError(502, "Provider sent invalid JSON", retryable=True)