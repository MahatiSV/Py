"""Small, rule-based text preprocessing helpers; no NLP model is needed."""

import re
import unicodedata
from collections import Counter

from schemas import AnalyzeResponse, WordFrequency


def clean_text(text: str) -> str:
    # Replace punctuation with spaces so that adjacent words stay separate.
    without_punctuation = "".join(
        " " if unicodedata.category(char).startswith("P") else char
        for char in text.lower()
    )
    return " ".join(without_punctuation.split())


def analyze_text(text: str) -> AnalyzeResponse:
    words = re.findall(r"[^\W_]+", clean_text(text))
    counts = Counter(words)
    sentences = [
        part
        for part in re.split(r"[.!?]+", text)
        if any(not char.isspace() and not unicodedata.category(char).startswith("P")
               for char in part)
    ]
    most_frequent = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:5]

    return AnalyzeResponse(
        word_count=len(words),
        sentence_count=len(sentences),
        unique_words=len(counts),
        frequent_words=[
            WordFrequency(word=word, count=count) for word, count in most_frequent
        ],
    )
