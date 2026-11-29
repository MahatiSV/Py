"""The request and response shapes used by the text analyzer."""

from pydantic import BaseModel, ConfigDict, field_validator


class TextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must not be empty or whitespace only")
        return value


class HealthResponse(BaseModel):
    status: str


class WordFrequency(BaseModel):
    word: str
    count: int


class AnalyzeResponse(BaseModel):
    word_count: int
    sentence_count: int
    unique_words: int
    frequent_words: list[WordFrequency]


class CleanResponse(BaseModel):
    cleaned_text: str
