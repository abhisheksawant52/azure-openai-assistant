"""Function-calling tool registry.

Defines JSON-schema tool specifications compatible with the Azure OpenAI
``tools`` parameter and a dispatch function that executes a named tool with
parsed arguments.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Callable

# --- Tool implementations --------------------------------------------------


def get_current_time(timezone_name: str = "UTC") -> dict[str, str]:
    """Return the current time.

    Args:
        timezone_name: Informational label for the returned timestamp. The
            timestamp itself is always computed in UTC for determinism.
    """
    now = datetime.now(timezone.utc)
    return {
        "timezone": timezone_name,
        "iso8601": now.isoformat(),
        "unix": str(int(now.timestamp())),
    }


def search_knowledge_base(query: str, top_k: int = 3) -> dict[str, Any]:
    """Return placeholder knowledge-base search results for ``query``.

    A real implementation would query a vector store or search index. This
    stub returns a deterministic, well-typed structure so the tool loop and
    tests remain coherent without external calls.
    """
    results = [
        {
            "id": f"doc-{i}",
            "title": f"Result {i} for '{query}'",
            "score": round(1.0 - (i * 0.1), 2),
        }
        for i in range(1, max(1, min(top_k, 10)) + 1)
    ]
    return {"query": query, "results": results}


# --- Registry & JSON schemas -----------------------------------------------

TOOL_REGISTRY: dict[str, Callable[..., Any]] = {
    "get_current_time": get_current_time,
    "search_knowledge_base": search_knowledge_base,
}

TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone_name": {
                        "type": "string",
                        "description": "IANA timezone label, e.g. 'UTC' or 'Europe/London'.",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search the internal knowledge base for relevant documents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural-language search query.",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Maximum number of results to return.",
                        "default": 3,
                    },
                },
                "required": ["query"],
            },
        },
    },
]


def dispatch_tool(name: str, arguments: str | dict[str, Any]) -> Any:
    """Execute a registered tool by name.

    Args:
        name: The tool/function name to call.
        arguments: Either a JSON string (as returned by the model) or a dict.

    Returns:
        The tool's return value.

    Raises:
        KeyError: If ``name`` is not a registered tool.
        ValueError: If ``arguments`` is a string that is not valid JSON.
    """
    if name not in TOOL_REGISTRY:
        raise KeyError(f"Unknown tool: {name}")

    if isinstance(arguments, str):
        try:
            parsed: dict[str, Any] = json.loads(arguments or "{}")
        except json.JSONDecodeError as exc:  # pragma: no cover - defensive
            raise ValueError(f"Invalid tool arguments JSON: {exc}") from exc
    else:
        parsed = dict(arguments)

    return TOOL_REGISTRY[name](**parsed)
