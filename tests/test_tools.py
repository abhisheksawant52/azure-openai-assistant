"""Unit tests for the function-calling tool registry."""

import pytest

from azure_openai_assistant.tools import (
    TOOL_REGISTRY,
    TOOL_SCHEMAS,
    dispatch_tool,
)


def test_registry_matches_schemas() -> None:
    schema_names = {s["function"]["name"] for s in TOOL_SCHEMAS}
    assert schema_names == set(TOOL_REGISTRY)


def test_dispatch_get_current_time() -> None:
    result = dispatch_tool("get_current_time", {"timezone_name": "UTC"})
    assert result["timezone"] == "UTC"
    assert "iso8601" in result


def test_dispatch_search_knowledge_base_json_args() -> None:
    result = dispatch_tool("search_knowledge_base", '{"query": "azure", "top_k": 2}')
    assert result["query"] == "azure"
    assert len(result["results"]) == 2


def test_dispatch_unknown_tool_raises() -> None:
    with pytest.raises(KeyError):
        dispatch_tool("does_not_exist", {})


def test_dispatch_invalid_json_raises() -> None:
    with pytest.raises(ValueError):
        dispatch_tool("get_current_time", "{not-json}")
