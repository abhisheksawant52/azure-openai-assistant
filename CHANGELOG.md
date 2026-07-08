# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- FastAPI service exposing `/health`, `/ready`, `/v1/chat`, and
  `/v1/chat/stream` (SSE) endpoints.
- Async Azure OpenAI client wrapper with non-streaming and streaming
  completions.
- Function-calling tool registry (`get_current_time`, `search_knowledge_base`)
  with a dispatch loop in the assistant orchestrator.
- pydantic-settings configuration and structured JSON logging.
- Terraform infrastructure (resource group, Azure OpenAI account + deployment,
  Key Vault, Log Analytics, Container Apps) with a reusable `modules/openai`
  submodule and dev/prod environments.
- Helm chart and Kubernetes manifests for deployment.
- Multi-stage Dockerfile, packaging, tests, documentation, CI pipeline,
  pre-commit hooks, and open-source project files.
