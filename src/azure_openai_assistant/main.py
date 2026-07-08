"""FastAPI application entrypoint for the Azure OpenAI Assistant service."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from . import __version__
from .assistant import Assistant
from .client import AzureOpenAIClient
from .config import Settings, get_settings
from .logging_config import configure_logging
from .schemas import ChatRequest, ChatResponse, HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown resources."""
    settings: Settings = app.state.settings
    logger = configure_logging(settings.log_level)
    logger.info("Starting azure-openai-assistant v%s", __version__)

    client = AzureOpenAIClient(settings)
    app.state.client = client
    app.state.assistant = Assistant(client, settings)
    try:
        yield
    finally:
        logger.info("Shutting down azure-openai-assistant")
        await client.aclose()


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory.

    Args:
        settings: Optional settings override (useful for tests).

    Returns:
        A configured :class:`fastapi.FastAPI` instance.
    """
    settings = settings or get_settings()
    app = FastAPI(
        title="Azure OpenAI Assistant",
        description="Chat completions with streaming and function-calling tools, backed by Azure OpenAI.",
        version=__version__,
        lifespan=lifespan,
    )
    app.state.settings = settings

    @app.get("/health", response_model=HealthResponse, tags=["ops"])
    async def health() -> HealthResponse:
        """Liveness probe."""
        return HealthResponse(status="ok", version=__version__)

    @app.get("/ready", response_model=HealthResponse, tags=["ops"])
    async def ready() -> HealthResponse:
        """Readiness probe — reports whether Azure OpenAI is configured."""
        status = "ready" if settings.is_configured else "not-configured"
        return HealthResponse(status=status, version=__version__)

    @app.post("/v1/chat", response_model=ChatResponse, tags=["chat"])
    async def chat(request: ChatRequest) -> ChatResponse:
        """Return a single chat completion, resolving any tool calls."""
        assistant: Assistant = app.state.assistant
        return await assistant.chat(request)

    @app.post("/v1/chat/stream", tags=["chat"])
    async def chat_stream(request: ChatRequest) -> StreamingResponse:
        """Stream a chat completion as Server-Sent Events."""
        assistant: Assistant = app.state.assistant

        async def event_source() -> AsyncIterator[str]:
            async for delta in assistant.stream_chat(request):
                yield f"data: {delta}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(event_source(), media_type="text/event-stream")

    return app


app = create_app()


def run() -> None:
    """Console-script entrypoint: run the service with uvicorn."""
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "azure_openai_assistant.main:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    run()
