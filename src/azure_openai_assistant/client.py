"""Thin async wrapper around the Azure OpenAI chat completions API."""

from __future__ import annotations

from typing import Any, AsyncIterator

from openai import AsyncAzureOpenAI

from .config import Settings


class AzureOpenAIClient:
    """Async client for Azure OpenAI chat completions.

    Wraps :class:`openai.AsyncAzureOpenAI` and exposes two typed helpers:
    :meth:`complete` for a single response and :meth:`stream_complete` for a
    token stream.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = AsyncAzureOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            timeout=settings.request_timeout,
        )

    @property
    def deployment(self) -> str:
        """The configured Azure OpenAI deployment name."""
        return self._settings.azure_openai_deployment

    async def complete(
        self,
        messages: list[dict[str, Any]],
        *,
        tools: list[dict[str, Any]] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        top_p: float | None = None,
    ) -> Any:
        """Request a single (non-streaming) chat completion.

        Args:
            messages: OpenAI-format message dicts.
            tools: Optional tool/function schemas to offer the model.
            temperature: Sampling temperature override.
            max_tokens: Maximum completion tokens override.
            top_p: Nucleus sampling override.

        Returns:
            The raw chat completion response object.
        """
        kwargs: dict[str, Any] = {
            "model": self.deployment,
            "messages": messages,
            "temperature": temperature if temperature is not None else self._settings.temperature,
            "max_tokens": max_tokens if max_tokens is not None else self._settings.max_tokens,
            "top_p": top_p if top_p is not None else self._settings.top_p,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        return await self._client.chat.completions.create(**kwargs)

    async def stream_complete(
        self,
        messages: list[dict[str, Any]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        top_p: float | None = None,
    ) -> AsyncIterator[str]:
        """Stream a chat completion, yielding text deltas as they arrive.

        Args:
            messages: OpenAI-format message dicts.
            temperature: Sampling temperature override.
            max_tokens: Maximum completion tokens override.
            top_p: Nucleus sampling override.

        Yields:
            Incremental content strings.
        """
        stream = await self._client.chat.completions.create(
            model=self.deployment,
            messages=messages,
            temperature=temperature if temperature is not None else self._settings.temperature,
            max_tokens=max_tokens if max_tokens is not None else self._settings.max_tokens,
            top_p=top_p if top_p is not None else self._settings.top_p,
            stream=True,
        )
        async for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content

    async def aclose(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.close()
