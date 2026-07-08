# Azure OpenAI Assistant

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/azure-openai-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/azure-openai-assistant/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A production-oriented **FastAPI** service that exposes chat completions with
**streaming** and **function-calling tools**, backed by **Azure OpenAI** —
shipped with Terraform infrastructure, a Helm chart, and Kubernetes manifests.

## Overview

Azure OpenAI Assistant is a thin, well-structured HTTP service in front of an
Azure OpenAI deployment. It provides a stable API surface (`/v1/chat` and
`/v1/chat/stream`) so client applications don't need to talk to Azure OpenAI
directly, and it centralizes concerns like configuration, structured logging,
health probes, and tool orchestration.

The service supports **function calling**: the model can request tools (for
example `get_current_time` or `search_knowledge_base`), the service executes
them, feeds the results back, and loops until the model produces a final
answer. Streaming responses are delivered as Server-Sent Events.

It is aimed at platform and application engineers who need a deployable,
observable, and easily extended assistant/chatbot backend on Azure.

## Architecture

```mermaid
flowchart LR
    Client[Client app] --> API[FastAPI service]
    subgraph Service
        API --> ASST[Assistant orchestrator]
        ASST --> TOOLS[Tool registry]
        ASST --> CLIENT[Async Azure OpenAI client]
    end
    CLIENT --> AOAI[(Azure OpenAI deployment)]
    TOOLS --> ASST
    Service -. secrets .-> KV[(Key Vault)]
    Service -. logs .-> LAW[(Log Analytics)]
```

Components:

- **FastAPI app** (`main.py`) — routes, app factory, and lifespan management.
- **Assistant orchestrator** (`assistant.py`) — builds messages and runs the
  tool-call resolution loop.
- **Azure OpenAI client** (`client.py`) — async wrapper over `AsyncAzureOpenAI`
  with `complete()` and `stream_complete()`.
- **Tool registry** (`tools.py`) — JSON tool schemas plus a dispatch function.
- **Config & logging** (`config.py`, `logging_config.py`) — `pydantic-settings`
  configuration and structured JSON logging.

## Features

- REST API for chat completions, non-streaming (`/v1/chat`) and streaming SSE
  (`/v1/chat/stream`).
- Function-calling tool loop with a pluggable tool registry.
- Liveness (`/health`) and readiness (`/ready`) probes.
- Environment-driven configuration via `pydantic-settings`.
- Structured JSON logging suitable for Log Analytics / cluster log stacks.
- Multi-stage, non-root Dockerfile with a container `HEALTHCHECK`.
- Terraform IaC for Azure (OpenAI, Key Vault, Log Analytics, Container Apps).
- Helm chart and plain Kubernetes manifests.

## Tech Stack

Python 3.11+ · FastAPI · Uvicorn · Pydantic v2 · pydantic-settings ·
openai (AsyncAzureOpenAI) · httpx · pytest · ruff · black · Docker · Terraform
(azurerm) · Helm · GitHub Actions

## Getting Started

### Prerequisites

- Python 3.11 or newer
- An Azure OpenAI resource with a model deployment (for live calls)
- `make` (optional, for convenience targets); Docker (optional)

### Install

```bash
python -m venv .venv && source .venv/bin/activate
make install            # pip install -e ".[dev]"
```

### Configure

```bash
cp .env.example .env
# edit .env and set AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_API_KEY / deployment
```

### Run

```bash
make run                # uvicorn azure_openai_assistant.main:app --port 8000 --reload
# or directly:
uvicorn azure_openai_assistant.main:app --host 0.0.0.0 --port 8000
```

Try it:

```bash
curl -s localhost:8000/health
curl -s localhost:8000/v1/chat -H 'content-type: application/json' \
  -d '{"messages":[{"role":"user","content":"What time is it?"}]}'
```

### Test & lint

```bash
make test               # pytest
make lint               # ruff check + black --check
```

## Project Structure

```
.
├── src/azure_openai_assistant/
│   ├── __init__.py          # package version
│   ├── main.py              # FastAPI app factory + routes
│   ├── config.py            # pydantic-settings configuration
│   ├── logging_config.py    # structured JSON logging
│   ├── client.py            # async Azure OpenAI client wrapper
│   ├── tools.py             # function-calling tool registry
│   ├── assistant.py         # chat orchestration + tool loop
│   └── schemas.py           # request/response models
├── tests/                   # pytest suite (health + tools)
├── terraform/               # Azure IaC (root module + modules/openai + envs)
├── helm/                    # Helm chart
├── kubernetes/              # plain deployment + service manifests
├── architecture/            # architecture doc (mermaid)
├── docs/                    # operations runbook
├── Dockerfile               # multi-stage, non-root image
└── .github/workflows/ci.yml # CI pipeline
```

## Configuration

Configuration is read from environment variables (or a local `.env`). See
[`.env.example`](.env.example).

| Variable | Default | Description |
| --- | --- | --- |
| `AZURE_OPENAI_ENDPOINT` | `https://...` | Azure OpenAI resource endpoint URL. |
| `AZURE_OPENAI_API_KEY` | `changeme` | Azure OpenAI API key. |
| `AZURE_OPENAI_DEPLOYMENT` | `gpt-4o` | Model deployment name. |
| `AZURE_OPENAI_API_VERSION` | `2024-06-01` | Azure OpenAI REST API version. |
| `TEMPERATURE` | `0.7` | Sampling temperature. |
| `MAX_TOKENS` | `1024` | Max completion tokens. |
| `TOP_P` | `1.0` | Nucleus sampling parameter. |
| `REQUEST_TIMEOUT` | `60` | Azure OpenAI request timeout (seconds). |
| `MAX_TOOL_ITERATIONS` | `5` | Max tool-call resolution rounds per turn. |
| `HOST` | `0.0.0.0` | Bind host. |
| `PORT` | `8000` | Bind port. |
| `LOG_LEVEL` | `INFO` | Logging verbosity. |

## Deployment

### Terraform (Azure Container Apps)

```bash
cd terraform
terraform init
terraform apply -var-file=environments/dev/dev.tfvars
```

Provisions a resource group, Azure OpenAI account + deployment (via
`modules/openai`), Key Vault, Log Analytics workspace, and a Container Apps
environment running the service on port 8000.

### Helm (Kubernetes)

```bash
helm upgrade --install azure-openai-assistant ./helm \
  --namespace assistant --create-namespace \
  --set secrets.AZURE_OPENAI_API_KEY=$AZURE_OPENAI_API_KEY
```

Or apply the plain manifests in [`kubernetes/`](kubernetes/). See
[`docs/runbook.md`](docs/runbook.md) for scaling, rollback, and incident
guidance.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
