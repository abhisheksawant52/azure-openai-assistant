"""Chat orchestration: builds messages, invokes the model, resolves tools."""

from __future__ import annotations

import json
import logging
from typing import Any, AsyncIterator

from .client import AzureOpenAIClient
from .config import Settings
from .schemas import ChatMessage, ChatRequest, ChatResponse, ChatUsage, ToolCall
from .tools import TOOL_SCHEMAS, dispatch_tool

logger = logging.getLogger("azure_openai_assistant.assistant")


class Assistant:
    """Coordinates a chat turn against Azure OpenAI with tool support."""

    def __init__(self, client: AzureOpenAIClient, settings: Settings) -> None:
        self._client = client
        self._settings = settings

    @staticmethod
    def _to_openai_messages(messages: list[ChatMessage]) -> list[dict[str, Any]]:
        """Convert API messages into OpenAI wire format, dropping ``None`` fields."""
        wire: list[dict[str, Any]] = []
        for msg in messages:
            entry: dict[str, Any] = {"role": msg.role, "content": msg.content or ""}
            if msg.name:
                entry["name"] = msg.name
            if msg.tool_call_id:
                entry["tool_call_id"] = msg.tool_call_id
            wire.append(entry)
        return wire

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """Resolve a full chat turn, executing any requested tool calls.

        The model is queried in a loop: whenever it returns tool calls, each is
        dispatched, its result appended to the conversation, and the model is
        queried again — up to ``max_tool_iterations`` rounds.
        """
        messages = self._to_openai_messages(request.messages)
        tools = TOOL_SCHEMAS if request.use_tools else None
        executed: list[ToolCall] = []
        usage = ChatUsage()

        for _ in range(self._settings.max_tool_iterations):
            response = await self._client.complete(
                messages,
                tools=tools,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                top_p=request.top_p,
            )
            choice = response.choices[0]
            message = choice.message
            if getattr(response, "usage", None):
                usage = ChatUsage(
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                )

            tool_calls = getattr(message, "tool_calls", None)
            if not tool_calls:
                return ChatResponse(
                    message=ChatMessage(role="assistant", content=message.content or ""),
                    model=self._client.deployment,
                    tool_calls=executed,
                    usage=usage,
                )

            # Record the assistant's tool-call turn, then resolve each call.
            messages.append(
                {
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": [tc.model_dump() for tc in tool_calls],
                }
            )
            for call in tool_calls:
                name = call.function.name
                raw_args = call.function.arguments
                try:
                    result = dispatch_tool(name, raw_args)
                except (KeyError, ValueError) as exc:
                    logger.warning("Tool '%s' failed: %s", name, exc)
                    result = {"error": str(exc)}
                executed.append(
                    ToolCall(
                        name=name,
                        arguments=json.loads(raw_args or "{}") if isinstance(raw_args, str) else raw_args,
                        result=result,
                    )
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "name": name,
                        "content": json.dumps(result, default=str),
                    }
                )

        # Exhausted tool iterations without a final answer.
        return ChatResponse(
            message=ChatMessage(
                role="assistant",
                content="Reached the maximum number of tool iterations.",
            ),
            model=self._client.deployment,
            tool_calls=executed,
            usage=usage,
        )

    async def stream_chat(self, request: ChatRequest) -> AsyncIterator[str]:
        """Stream an assistant reply as text deltas (no tool loop)."""
        messages = self._to_openai_messages(request.messages)
        async for delta in self._client.stream_complete(
            messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            top_p=request.top_p,
        ):
            yield delta
