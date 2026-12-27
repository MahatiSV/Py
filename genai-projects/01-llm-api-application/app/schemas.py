
from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """Input contract for text generation."""

    question: str = Field(
        min_length=3,
        max_length=2000,
        description="The user's question or instruction.",
    )


class GenerateResponse(BaseModel):
    """Response contract for ordinary text generation."""

    answer: str
    model: str
    mode: str


class StructuredAnswer(BaseModel):
    """Validated structured response from the LLM workflow."""

    answer: str
    key_points: list[str]
    confidence: float = Field(ge=0.0, le=1.0)
