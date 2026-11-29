
"""Tests for actual pretrained DistilBERT attention."""

import pytest

from model_loader import load_pretrained_model
from real_attention import inspect_real_attention


@pytest.fixture(scope="module")
def loaded_model():
    return load_pretrained_model()


def test_real_attention_returns_expected_model_dimensions(loaded_model):
    result = inspect_real_attention(
        "Attention helps Transformers understand context.",
        loaded_model,
    )

    assert result["num_layers"] == 6
    assert result["num_heads"] == 12
    assert result["hidden_dimension"] == 768
    assert result["head_dimension"] == 64


def test_attention_weights_are_normalized(loaded_model):
    result = inspect_real_attention(
        "Attention helps Transformers.",
        loaded_model,
    )

    for row in result["attention_weights"]:
        assert sum(row) == pytest.approx(1.0, abs=1e-5)


def test_attention_matches_model_reference(loaded_model):
    result = inspect_real_attention(
        "Transformers understand context.",
        loaded_model,
    )

    assert (
        result["verification"]["max_attention_difference"]
        < 1e-5
    )


def test_invalid_layer_is_rejected(loaded_model):
    with pytest.raises(ValueError, match="Layer index"):
        inspect_real_attention(
            "Hello world",
            loaded_model,
            layer_index=6,
        )


def test_invalid_head_is_rejected(loaded_model):
    with pytest.raises(ValueError, match="Head index"):
        inspect_real_attention(
            "Hello world",
            loaded_model,
            head_index=12,
        )
