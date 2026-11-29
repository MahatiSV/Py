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


class TokenInfo(BaseModel):
    position: int
    token: str
    token_id: int
    attention_mask: int
    is_special: bool


class EmbeddingVectorSummary(BaseModel):
    position: int
    token: str
    l2_norm: float
    values_preview: list[float]


class EmbeddingStages(BaseModel):
    token_embeddings: list[EmbeddingVectorSummary]
    position_embeddings: list[EmbeddingVectorSummary]
    combined_embeddings: list[EmbeddingVectorSummary]
    normalized_embeddings: list[EmbeddingVectorSummary]


class EmbeddingResponse(BaseModel):
    model_id: str
    text: str
    sequence_length: int
    hidden_dimension: int
    tokens: list[TokenInfo]
    embedding_stages: EmbeddingStages


class AttentionVectorPreview(BaseModel):
    position: int
    l2_norm: float
    values_preview: list[float]


class AttentionVerification(BaseModel):
    max_attention_difference: float


class RealAttentionResponse(BaseModel):
    model_id: str
    layer_index: int
    head_index: int
    num_layers: int
    num_heads: int
    hidden_dimension: int
    head_dimension: int
    sequence_length: int
    tokens: list[str]

    query: list[AttentionVectorPreview]
    key: list[AttentionVectorPreview]
    value: list[AttentionVectorPreview]

    raw_scores: list[list[float]]
    scaled_scores: list[list[float]]
    attention_weights: list[list[float]]

    head_context: list[AttentionVectorPreview]
    multi_head_output: list[AttentionVectorPreview]

    verification: AttentionVerification

