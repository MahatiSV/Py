"""Validated API request and response shapes for the visualizer."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AttentionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=300)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must not be empty or whitespace only")
        return value


class HealthResponse(BaseModel):
    status: str


class AttentionHead(BaseModel):
    name: str
    queries: list[list[float]]
    keys: list[list[float]]
    values: list[list[float]]
    attention_weights: list[list[float]]
    contextual_vectors: list[list[float]]


class AttentionResponse(BaseModel):
    tokens: list[str]
    position_encodings: list[list[float]]
    heads: list[AttentionHead]
