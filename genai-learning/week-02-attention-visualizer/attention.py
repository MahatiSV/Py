"""Small deterministic attention calculations for learning, not inference."""

import hashlib
import math
import re

from schemas import AttentionHead, AttentionResponse

VECTOR_SIZE = 4
MAX_TOKENS = 16
TOKEN_PATTERN = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text)


def _toy_token_features(token: str) -> list[float]:
    digest = hashlib.sha256(token.casefold().encode("utf-8")).digest()
    return [(digest[index] / 127.5) - 1 for index in range(VECTOR_SIZE)]


def _positional_encoding(position: int) -> list[float]:
    encoding = []
    for dimension in range(VECTOR_SIZE):
        angle = position / (10000 ** (2 * (dimension // 2) / VECTOR_SIZE))
        encoding.append(math.sin(angle) if dimension % 2 else math.cos(angle))
    return encoding


def _rotate(vector: list[float], shift: int) -> list[float]:
    shift %= len(vector)
    return vector[shift:] + vector[:shift]


def _project(
    vector: list[float], shift: int, scales: tuple[float, ...]
) -> list[float]:
    return [
        value * scale for value, scale in zip(_rotate(vector, shift), scales)
    ]


def _softmax(values: list[float]) -> list[float]:
    maximum = max(values)
    exponentials = [math.exp(value - maximum) for value in values]
    total = sum(exponentials)
    return [value / total for value in exponentials]


def _build_head(
    name: str,
    vectors: list[list[float]],
    query_shift: int,
    key_shift: int,
    value_shift: int,
    query_scales: tuple[float, ...],
    key_scales: tuple[float, ...],
    value_scales: tuple[float, ...],
) -> AttentionHead:
    queries = [
        _project(vector, query_shift, query_scales) for vector in vectors
    ]
    keys = [_project(vector, key_shift, key_scales) for vector in vectors]
    values = [
        _project(vector, value_shift, value_scales) for vector in vectors
    ]
    scale = math.sqrt(VECTOR_SIZE)

    attention_weights = [
        _softmax(
            [
                sum(query[dimension] * key[dimension]
                    for dimension in range(VECTOR_SIZE)) / scale
                for key in keys
            ]
        )
        for query in queries
    ]
    contextual_vectors = [
        [
            sum(
                weight * value[dimension]
                for weight, value in zip(row, values)
            )
            for dimension in range(VECTOR_SIZE)
        ]
        for row in attention_weights
    ]

    return AttentionHead(
        name=name,
        queries=queries,
        keys=keys,
        values=values,
        attention_weights=attention_weights,
        contextual_vectors=contextual_vectors,
    )


def visualize_attention(text: str) -> AttentionResponse:
    tokens = tokenize(text)
    if not tokens:
        raise ValueError("Enter at least one word or punctuation mark")
    if len(tokens) > MAX_TOKENS:
        raise ValueError(f"Enter no more than {MAX_TOKENS} tokens")

    position_encodings = [
        _positional_encoding(position) for position in range(len(tokens))
    ]
    vectors = [
        [
            feature + position_value
            for feature, position_value in zip(
                _toy_token_features(token), position_encodings[position]
            )
        ]
        for position, token in enumerate(tokens)
    ]

    return AttentionResponse(
        tokens=tokens,
        position_encodings=position_encodings,
        heads=[
            _build_head(
                "Head 1",
                vectors,
                0,
                1,
                0,
                (1.0, 0.6, 1.4, 0.8),
                (0.7, 1.3, 0.8, 1.2),
                (1.0, 1.0, 1.0, 1.0),
            ),
            _build_head(
                "Head 2",
                vectors,
                2,
                3,
                1,
                (1.3, 0.7, 1.1, 0.8),
                (1.1, 0.9, 1.4, 0.6),
                (0.8, 1.2, 0.6, 1.4),
            ),
        ],
    )
