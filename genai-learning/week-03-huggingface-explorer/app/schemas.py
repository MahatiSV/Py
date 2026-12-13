"""Request and response schemas for the API."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.core.config import (
    DEFAULT_MAX_NEW_TOKENS,
    MAX_NEW_TOKENS,
    MAX_TEXT_LENGTH,
)

TaskName = Literal["sentiment", "classification", "generation"]


class InferenceRequest(BaseModel):
    """Validated input for model inference."""

    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(
        min_length=1,
        max_length=MAX_TEXT_LENGTH,
        description="Text supplied for model inference.",
        examples=["I really enjoyed learning about transformers!"],
    )


class GenerationRequest(InferenceRequest):
    """Input for text generation."""

    max_new_tokens: int = Field(
        default=DEFAULT_MAX_NEW_TOKENS,
        ge=1,
        le=MAX_NEW_TOKENS,
        description="Maximum number of new tokens to generate.",
    )


class InferenceResponse(BaseModel):
    """Standardized model inference response."""

    task: TaskName
    model: str
    results: list[dict[str, Any]]


class HealthResponse(BaseModel):
    """Application health response."""

    status: Literal["healthy"]
    application: str
    version: str


class ModelInfo(BaseModel):
    """Public information about an available model."""

    task: TaskName
    model: str
    description: str
