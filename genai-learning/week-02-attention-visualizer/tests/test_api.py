"""Exercise the API and local browser assets without starting a server."""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_page_and_local_assets_are_served():
    page = client.get("/")
    assert page.status_code == 200
    assert "Transformer Attention Visualizer" in page.text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/styles.css").status_code == 200


def test_attention_endpoint_returns_two_heads_with_tokens():
    response = client.post("/api/attention", json={"text": "Hello attention"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["tokens"] == ["Hello", "attention"]
    assert [head["name"] for head in payload["heads"]] == ["Head 1", "Head 2"]


@pytest.mark.parametrize(
    "payload",
    [
        {"text": ""},
        {"text": " \n "},
        {"text": "word", "extra": True},
        {},
        {"text": "word " * 17},
    ],
)
def test_invalid_requests_are_rejected(payload):
    response = client.post("/api/attention", json=payload)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_invalid_json_is_rejected():
    response = client.post(
        "/api/attention",
        content="{invalid",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert "detail" in response.json()
