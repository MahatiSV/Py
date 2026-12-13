"""Tests for the FastAPI endpoints."""

from fastapi.testclient import TestClient

from app.main import app, get_model_service
from app.services.model_service import (
    ModelInferenceError,
    ModelLoadError,
)


class FakeModelService:
    """Model service substitute that avoids downloading real models."""

    def predict(
        self,
        task: str,
        text: str,
        max_new_tokens: int = 64,
    ) -> dict:
        if task == "sentiment":
            results = [{"label": "POSITIVE", "score": 0.99}]
        elif task == "classification":
            results = [{"label": "joy", "score": 0.95}]
        else:
            results = [{"generated_text": text + " generated text"}]

        return {
            "task": task,
            "model": "test-model",
            "results": results,
        }


class FailingModelService:
    """Service substitute that simulates model loading failure."""

    def predict(self, task: str, text: str, max_new_tokens: int = 64):
        raise ModelLoadError("Test model loading failure.")


class InferenceFailingModelService:
    """Service substitute that simulates inference failure."""

    def predict(self, task: str, text: str, max_new_tokens: int = 64):
        raise ModelInferenceError("Test inference failure.")


def create_client(service=None):
    """Create a test client with an overridden model service."""

    app.dependency_overrides[get_model_service] = lambda: service or FakeModelService()
    return TestClient(app)


def teardown_function():
    """Clear dependency overrides after every test."""

    app.dependency_overrides.clear()


def test_health_endpoint():
    client = create_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_list_models():
    client = create_client()

    response = client.get("/api/v1/models")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_sentiment_endpoint():
    client = create_client()

    response = client.post(
        "/api/v1/sentiment",
        json={"text": "I love learning Python."},
    )

    assert response.status_code == 200
    assert response.json()["task"] == "sentiment"
    assert response.json()["results"][0]["label"] == "POSITIVE"


def test_classification_endpoint():
    client = create_client()

    response = client.post(
        "/api/v1/classify",
        json={"text": "I am very happy today."},
    )

    assert response.status_code == 200
    assert response.json()["task"] == "classification"


def test_generation_endpoint():
    client = create_client()

    response = client.post(
        "/api/v1/generate",
        json={"text": "Artificial intelligence", "max_new_tokens": 32},
    )

    assert response.status_code == 200
    assert response.json()["task"] == "generation"


def test_empty_text_is_rejected():
    client = create_client()

    response = client.post(
        "/api/v1/sentiment",
        json={"text": ""},
    )

    assert response.status_code == 422


def test_model_loading_failure_returns_503():
    client = create_client(FailingModelService())

    response = client.post(
        "/api/v1/sentiment",
        json={"text": "Hello"},
    )

    assert response.status_code == 503


def test_inference_failure_returns_500():
    client = create_client(InferenceFailingModelService())

    response = client.post(
        "/api/v1/sentiment",
        json={"text": "Hello"},
    )

    assert response.status_code == 500


def test_openapi_schema_is_available():
    client = create_client()

    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()
    assert schema["info"]["title"] == "Pretrained Model Explorer"


def test_swagger_documentation_is_available():
    client = create_client()

    response = client.get("/docs")

    assert response.status_code == 200
    assert "swagger-ui" in response.text.lower()
