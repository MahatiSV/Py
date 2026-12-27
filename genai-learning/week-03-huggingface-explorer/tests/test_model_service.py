"""Unit tests for the Hugging Face model service."""

import sys
from types import ModuleType

import pytest

from app.services.model_service import (
    MODEL_REGISTRY,
    ModelService,
)


def test_model_registry_contains_three_tasks():
    assert set(MODEL_REGISTRY) == {
        "sentiment",
        "classification",
        "generation",
    }


def test_unsupported_task_is_rejected():
    service = ModelService()

    with pytest.raises(ValueError, match="Unsupported task"):
        service.predict("unknown", "Hello")


def test_model_pipeline_is_loaded_and_cached(monkeypatch):
    calls = []

    class FakePipeline:
        def __call__(self, text):
            return [{"label": "POSITIVE", "score": 0.99}]

    def fake_pipeline(**kwargs):
        calls.append(kwargs)
        return FakePipeline()

    fake_transformers = ModuleType("transformers")
    fake_transformers.pipeline = fake_pipeline

    monkeypatch.setitem(
        sys.modules,
        "transformers",
        fake_transformers,
    )

    service = ModelService()

    first = service._get_pipeline("sentiment")
    second = service._get_pipeline("sentiment")

    assert first is second
    assert len(calls) == 1
    assert calls[0]["device"] == -1


def test_predict_returns_standardized_result(monkeypatch):
    service = ModelService()

    class FakePipeline:
        def __call__(self, text, **kwargs):
            return [{"label": "POSITIVE", "score": 0.99}]

    monkeypatch.setattr(
        service,
        "_get_pipeline",
        lambda task: FakePipeline(),
    )

    result = service.predict(
        task="sentiment",
        text="I love Python.",
    )

    assert result["task"] == "sentiment"
    assert result["model"] == MODEL_REGISTRY["sentiment"]["model"]
    assert result["results"][0]["label"] == "POSITIVE"


def test_generation_passes_generation_parameters(monkeypatch):
    captured = {}

    class FakePipeline:
        def __call__(self, text, **kwargs):
            captured.update(kwargs)
            return [{"generated_text": text + " is useful"}]

    service = ModelService()

    monkeypatch.setattr(
        service,
        "_get_pipeline",
        lambda task: FakePipeline(),
    )

    result = service.predict(
        task="generation",
        text="Python",
        max_new_tokens=32,
    )

    assert result["task"] == "generation"
    assert captured["max_new_tokens"] == 32
    assert captured["do_sample"] is False


def test_classification_returns_all_emotion_scores(monkeypatch):
    captured = {}

    class FakePipeline:
        def __call__(self, text, **kwargs):
            captured.update(kwargs)
            return [
                {"label": "excitement", "score": 0.91},
                {"label": "nervousness", "score": 0.82},
            ]

    service = ModelService()

    monkeypatch.setattr(
        service,
        "_get_pipeline",
        lambda task: FakePipeline(),
    )

    result = service.predict(
        task="classification",
        text="I am excited but nervous.",
    )

    assert result["task"] == "classification"
    assert len(result["results"]) == 2
    assert captured["top_k"] is None
    assert captured["truncation"] is True
