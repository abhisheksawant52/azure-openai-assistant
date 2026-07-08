"""Structured logging configuration.

Provides a single :func:`configure_logging` entrypoint that installs a JSON-ish
formatter on the root logger and returns a named application logger.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone

_CONFIGURED = False


class JsonFormatter(logging.Formatter):
    """Minimal structured (JSON line) log formatter."""

    def format(self, record: logging.LogRecord) -> str:  # noqa: A003
        payload: dict[str, object] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        for key, value in getattr(record, "extra_fields", {}).items():
            payload[key] = value
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO", *, name: str = "azure_openai_assistant") -> logging.Logger:
    """Configure root logging once and return an application logger.

    Args:
        level: Logging level name (e.g. ``"INFO"``, ``"DEBUG"``).
        name: Name of the logger to return.

    Returns:
        A configured :class:`logging.Logger`.
    """
    global _CONFIGURED
    resolved = getattr(logging, level.upper(), logging.INFO)

    if not _CONFIGURED:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        root = logging.getLogger()
        root.handlers.clear()
        root.addHandler(handler)
        root.setLevel(resolved)
        _CONFIGURED = True

    logger = logging.getLogger(name)
    logger.setLevel(resolved)
    return logger
