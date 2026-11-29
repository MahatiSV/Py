# Week 1: Text Analyzer API

A small, local FastAPI project for practicing Python, request validation, and
the first steps of NLP. Give it some text and it can clean it or count its
words and sentences. This is part of **Week 1: Deep Learning & Neural Networks
(Days 1–7) — Revision**; it focuses on text preprocessing rather than training
a neural network.

## Get started

You need Python 3.10+ and [uv](https://docs.astral.sh/uv/). From this project
folder, run:

```powershell
uv sync
uv run uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the endpoints in your browser. To run
the tests:

```powershell
uv run pytest
```

Everything runs locally. No API key, paid service, external LLM, GPU, or NLP
model download is needed.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Returns `{"status": "ok"}`. |
| POST | `/analyze` | Counts words, sentences, and unique words; returns the five most frequent words. |
| POST | `/clean` | Lowercases text, replaces punctuation with spaces, and normalizes whitespace. |

Both POST endpoints accept a JSON object with a `text` string. Empty or
whitespace-only text, a missing or non-string `text`, extra fields, and
malformed JSON return HTTP `422` with validation details. Punctuation-only
text is accepted: it produces empty cleaned text and zero analysis counts.

### Try it out

These examples use PowerShell:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/health

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/analyze `
  -ContentType 'application/json' `
  -Body '{"text":"Hello, world! Hello again. World?"}'

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/clean `
  -ContentType 'application/json' `
  -Body '{"text":"  Hello, WORLD!  "}'
```

The analysis response is:

```json
{
  "word_count": 5,
  "sentence_count": 3,
  "unique_words": 3,
  "frequent_words": [
    {"word": "hello", "count": 2},
    {"word": "world", "count": 2},
    {"word": "again", "count": 1}
  ]
}
```

The clean response is `{"cleaned_text": "hello world"}`.

## How counting works

- Words are sequences of Unicode letters or digits, after lowercasing and
  replacing Unicode punctuation with spaces. For example, `it's` becomes
  `it` and `s`. Symbols such as emoji are not counted as words.
- Unique words are counted case-insensitively. Frequent words are sorted by
  count, highest first; ties are alphabetical. At most five are returned.
- Sentences are chunks separated by `.`, `!`, or `?` that contain something
  other than whitespace or punctuation. A final chunk without a terminator
  counts too. This is a simple heuristic: abbreviations, decimal numbers, and
  other language-specific punctuation can be miscounted.
- Cleaning preserves non-punctuation symbols; it does not remove stopwords or
  perform stemming or lemmatization.

## What I practiced

- **Python basics:** functions, strings, regular expressions, lists, and
  `Counter` for word frequencies.
- **FastAPI and Pydantic:** routes, request validation, response models, and
  automatic API documentation, building on the document-management API.
- **Text preprocessing:** lowercase normalization, punctuation handling,
  whitespace normalization, and simple rule-based tokenization.
- **Bag of Words:** word frequency counts demonstrate the basic idea of
  representing text through word occurrences, without preserving word order.
- **Testing:** pytest and FastAPI's test client check both valid and invalid
  requests without starting a server.

My broader NLP revision also covers NLTK and spaCy tokenization, stemming,
lemmatization, stopword removal, named entity recognition (NER), and
part-of-speech (POS) tagging. Those techniques are **not implemented** in
this API; its processing uses Python's standard library.

## Project files

```text
main.py                 # API routes
schemas.py              # Pydantic request and response models
text_processing.py      # Cleaning and analysis rules
tests/test_api.py       # Endpoint tests
pyproject.toml          # Dependencies and test configuration
```
