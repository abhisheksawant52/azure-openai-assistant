"""Pydantic request/response models for the chat API."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Role = Literal["system", "user", "assistant", "tool"]


class ChatMessage(BaseModel):
    """A single message in a chat conversation."""

    role: Role = Field(description="The role of the message author.")
    content: str | None = Field(default=None, description="The message text content.")
    name: str | None = Field(default=None, description="Optional author/tool name.")
    tool_call_id: str | None = Field(
        default=None,
        description="Identifier of the tool call this message responds to.",
    )


class ChatRequest(BaseModel):
    """Incoming chat completion request."""

    messages: list[ChatMessage] = Field(
        min_length=1,
        description="Ordered conversation history, most recent last.",
    )
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, gt=0)
    top_p: float | None = Field(default=None, ge=0.0, le=1.0)
    use_tools: bool = Field(
        default=True,
        description="Whether function-calling tools are offered to the model.",
    )


class ToolCall(BaseModel):
    """A record of a tool invoked while resolving a chat turn."""

    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    result: Any | None = None


class ChatUsage(BaseModel):
    """Token accounting for a completion."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    """Non-streaming chat completion response."""

    message: ChatMessage
    model: str = Field(description="The deployment/model that produced the reply.")
    tool_calls: list[ToolCall] = Field(default_factory=list)
    usage: ChatUsage = Field(default_factory=ChatUsage)


class HealthResponse(BaseModel):
    """Liveness/readiness probe response."""

    status: str
    service: str = "azure-openai-assistant"
    version: str
