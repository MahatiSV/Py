
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_health_endpoint():
    with TestClient(
    create_app(Settings(llm_provider="deterministic"))
) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_generate_endpoint():
    with TestClient(
    create_app(Settings(llm_provider="deterministic"))
) as client:
        response = client.post(
            "/api/v1/generate",
            json={"question": "What is LangChain?"},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["model"] == "deterministic-demo-model"
    assert data["mode"] == "deterministic"
    assert "What is LangChain?" in data["answer"]


def test_structured_endpoint():
    with TestClient(
    create_app(Settings(llm_provider="deterministic"))
    ) as client:
        response = client.post(
            "/api/v1/generate/structured",
            json={"question": "Explain LCEL"},
        )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["key_points"], list)
    assert isinstance(data["confidence"], float)


def test_stream_endpoint():
    with TestClient(
    create_app(Settings(llm_provider="deterministic"))
    ) as client:
        response = client.post(
            "/api/v1/generate/stream",
            json={"question": "Explain streaming"},
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith(
        "text/event-stream"
    )
    assert "[DONE]" in response.text


def test_invalid_question_is_rejected():
    with TestClient(
    create_app(Settings(llm_provider="deterministic"))
    ) as client:
        response = client.post(
            "/api/v1/generate",
            json={"question": "Hi"},
        )

    assert response.status_code == 422
