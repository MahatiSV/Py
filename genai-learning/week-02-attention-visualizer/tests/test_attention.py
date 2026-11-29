"""Check the attention calculations and their educational invariants."""

import pytest

from attention import MAX_TOKENS, tokenize, visualize_attention


def test_tokenize_keeps_punctuation_as_separate_tokens():
    assert tokenize("Hello, world!") == ["Hello", ",", "world", "!"]


def test_visualization_returns_two_heads_and_row_normalized_weights():
    result = visualize_attention("A model reads words")

    assert result.tokens == ["A", "model", "reads", "words"]
    assert len(result.heads) == 2
    assert (
        result.heads[0].attention_weights
        != result.heads[1].attention_weights
    )
    for head in result.heads:
        assert len(head.attention_weights) == len(result.tokens)
        for row in head.attention_weights:
            assert len(row) == len(result.tokens)
            assert sum(row) == pytest.approx(1.0)
            assert all(0 <= weight <= 1 for weight in row)


def test_repeated_token_features_are_repeatable_but_positions_differ():
    result = visualize_attention("echo echo")

    assert result.tokens == ["echo", "echo"]
    assert result.position_encodings[0] != result.position_encodings[1]
    assert result.heads[0].values[0] != result.heads[0].values[1]


def test_more_than_sixteen_tokens_is_rejected():
    with pytest.raises(ValueError, match=f"no more than {MAX_TOKENS} tokens"):
        visualize_attention(" ".join(["word"] * (MAX_TOKENS + 1)))


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="at least one"):
        visualize_attention("   ")
