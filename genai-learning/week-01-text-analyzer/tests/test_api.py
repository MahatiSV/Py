"""Exercise the API through HTTP without starting a server."""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_counts_words_and_sentences():
    response = client.post(
        "/analyze", json={"text": "Hello, world! Hello again. World?"}
    )
    assert response.status_code == 200
    assert response.json() == {
        "word_count": 5,
        "sentence_count": 3,
        "unique_words": 3,
        "frequent_words": [
            {"word": "hello", "count": 2},
            {"word": "world", "count": 2},
            {"word": "again", "count": 1},
        ],
    }


def test_analyze_caps_frequencies_and_sorts_ties():
    response = client.post(
        "/analyze", json={"text": "zebra cat dog apple bee fox cat"}
    )
    assert response.json()["frequent_words"] == [
        {"word": "cat", "count": 2},
        {"word": "apple", "count": 1},
        {"word": "bee", "count": 1},
        {"word": "dog", "count": 1},
        {"word": "fox", "count": 1},
    ]


def test_analyze_unterminated_and_punctuation_only_text():
    assert client.post("/analyze", json={"text": "One last sentence"}).json()[
        "sentence_count"
    ] == 1
    assert client.post("/analyze", json={"text": "...?! ,;—"}).json() == {
        "word_count": 0,
        "sentence_count": 0,
        "unique_words": 0,
        "frequent_words": [],
    }


def test_clean_lowercases_and_normalizes_punctuation_and_whitespace():
    response = client.post(
        "/clean", json={"text": "  Hello,\tWORLD!\nIt's  café—time.  "}
    )
    assert response.status_code == 200
    assert response.json() == {"cleaned_text": "hello world it s café time"}


def test_analyze_unicode_words():
    response = client.post("/analyze", json={"text": "Café—CAFÉ 123!"})
    assert response.json() == {
        "word_count": 3,
        "sentence_count": 1,
        "unique_words": 2,
        "frequent_words": [
            {"word": "café", "count": 2},
            {"word": "123", "count": 1},
        ],
    }


@pytest.mark.parametrize("endpoint", ["/analyze", "/clean"])
@pytest.mark.parametrize(
    "payload",
    [{"text": ""}, {"text": " \n\t "}, {}, {"text": None}, {"text": 42},
     {"text": "hello", "extra": True}],
)
def test_invalid_requests_are_rejected(endpoint, payload):
    response = client.post(endpoint, json=payload)
    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.parametrize("endpoint", ["/analyze", "/clean"])
def test_invalid_json_is_rejected(endpoint):
    response = client.post(
        endpoint, content="{invalid", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422
