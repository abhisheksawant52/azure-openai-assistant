# Architecture — Azure OpenAI Assistant

This document describes the architecture of the Azure OpenAI Assistant service:
a FastAPI application that exposes chat completions (streaming and
non-streaming) with function-calling tools, backed by Azure OpenAI.

## System overview

```mermaid
flowchart LR
    Client[Client / Web app]
    subgraph Edge
        ING[Ingress / Container Apps ingress]
    end
    subgraph Service[FastAPI service]
        API[HTTP routes\n/health /ready /v1/chat /v1/chat/stream]
        ASST[Assistant orchestrator]
        TOOLS[Tool registry]
        CLIENT[Async Azure OpenAI client]
        CFG[Settings / logging]
    end
    AOAI[(Azure OpenAI\ndeployment)]
    KV[(Azure Key Vault)]
    LAW[(Log Analytics)]

    Client --> ING --> API
    API --> ASST
    ASST --> TOOLS
    ASST --> CLIENT
    CLIENT --> AOAI
    CFG -. secrets .-> KV
    Service -. logs/metrics .-> LAW
```

## Request flow

1. A client sends a `POST /v1/chat` (or `/v1/chat/stream`) request with a
   conversation history.
2. The route handler validates the payload against the `ChatRequest` Pydantic
   model and delegates to the `Assistant` orchestrator.
3. The orchestrator converts messages to OpenAI wire format and calls the async
   `AzureOpenAIClient`.
4. If the model returns tool calls, each is dispatched via the tool registry,
   results are appended to the conversation, and the model is re-queried — up to
   `MAX_TOOL_ITERATIONS` rounds.
5. The final assistant message (plus tool-call trace and token usage) is
   returned as `ChatResponse`. Streaming requests instead emit Server-Sent
   Events until a terminal `[DONE]` marker.

## Components

| Component | Module | Responsibility |
| --- | --- | --- |
| HTTP API | `main.py` | FastAPI app factory, routes, lifespan management. |
| Orchestrator | `assistant.py` | Builds messages, runs the tool-call loop. |
| Model client | `client.py` | Async wrapper over `AsyncAzureOpenAI`. |
| Tool registry | `tools.py` | JSON tool schemas + dispatch function. |
| Schemas | `schemas.py` | Request/response Pydantic models. |
| Configuration | `config.py` | `pydantic-settings` environment configuration. |
| Logging | `logging_config.py` | Structured JSON logging setup. |

## Infrastructure

The `terraform/` root module provisions the Azure footprint:

- **Resource Group** — logical container for all resources.
- **Azure OpenAI account + deployment** (`modules/openai`) — the model backend.
- **Key Vault** — stores the Azure OpenAI API key.
- **Log Analytics Workspace** — centralized logs/metrics.
- **Container Apps Environment + Container App** — runs the service image with
  HTTP ingress on port 8000 and liveness/readiness probes.

Kubernetes users can alternatively deploy via the Helm chart in `helm/` or the
plain manifests in `kubernetes/`.

## Design notes

- **Stateless service** — horizontal scaling is safe; no session affinity is
  required. Conversation state is supplied by the client on each request.
- **Secrets** — the API key is injected from Key Vault (Terraform) or a
  Kubernetes Secret (Helm). Managed identity is recommended for production.
- **Observability** — structured JSON logs are emitted to stdout and collected
  by Log Analytics / the cluster logging stack.
