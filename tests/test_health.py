"""Tests for the health and readiness endpoints."""

from fastapi.testclient import TestClient

from azure_openai_assistant import __version__
from azure_openai_assistant.main import create_app


def test_health_ok() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "azure-openai-assistant"
    assert body["version"] == __version__


def test_ready_reports_status() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] in {"ready", "not-configured"}
