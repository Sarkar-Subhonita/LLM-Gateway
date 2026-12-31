"""The gateway's own request/response format. Only provider adapters translate it."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "developer", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    # Unknown fields are rejected, never silently ignored
    model_config = ConfigDict(extra="forbid")
    model: str
    messages: list[Message] = Field(min_length=1)
    temperature: float | None = Field(None, ge=0, le=2)
    top_p: float | None = Field(None, gt=0, le=1)
    max_tokens: int | None = Field(None, gt=0)
    max_completion_tokens: int | None = Field(None, gt=0)
    stop: str | list[str] | None = None
    user: str | None = None
    stream: bool = False

    @property
    def output_limit(self) -> int | None:
        return self.max_completion_tokens or self.max_tokens

    @property
    def stop_list(self) -> list[str] | None:
        return [self.stop] if isinstance(self.stop, str) else self.stop


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int


class ProviderResponse(BaseModel):
    """What every adapter must return, whatever the provider sent."""
    content: str
    finish_reason: Literal["stop", "length", "content_filter"]
    usage: Usage
    dropped_params: list[str] = []