"""Application configuration via pydantic-settings.

Settings are loaded from environment variables (optionally a local ``.env``
file). See ``.env.example`` for the full list of supported variables.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the Azure OpenAI Assistant service."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Azure OpenAI connection -------------------------------------------
    azure_openai_endpoint: str = Field(
        default="https://example.openai.azure.com/",
        description="Azure OpenAI resource endpoint URL.",
    )
    azure_openai_api_key: str = Field(
        default="changeme",
        description="Azure OpenAI API key (prefer managed identity in production).",
    )
    azure_openai_deployment: str = Field(
        default="gpt-4o",
        description="Name of the Azure OpenAI model deployment.",
    )
    azure_openai_api_version: str = Field(
        default="2024-06-01",
        description="Azure OpenAI REST API version.",
    )

    # --- Model parameters ---------------------------------------------------
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, gt=0)
    top_p: float = Field(default=1.0, ge=0.0, le=1.0)
    request_timeout: float = Field(default=60.0, gt=0.0)
    max_tool_iterations: int = Field(
        default=5,
        gt=0,
        description="Maximum number of tool-call resolution rounds per turn.",
    )

    # --- Server -------------------------------------------------------------
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    log_level: str = Field(default="INFO")

    @property
    def is_configured(self) -> bool:
        """Return ``True`` when a non-placeholder API key is present."""
        return bool(self.azure_openai_api_key) and self.azure_openai_api_key != "changeme"


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance."""
    return Settings()
