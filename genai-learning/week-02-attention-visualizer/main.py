"""FastAPI routes for the local Transformer attention visualizer."""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from attention import visualize_attention
from schemas import AttentionRequest, AttentionResponse, HealthResponse, EmbeddingResponse, RealAttentionResponse
from embeddings import inspect_embeddings
from model_loader import load_pretrained_model


from real_attention import inspect_real_attention

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Transformer Attention Visualizer", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")

# /api/embeddings introduces the real pretrained embedding pipeline.
@app.post("/api/attention", response_model=AttentionResponse)
def attention(request: AttentionRequest) -> AttentionResponse:
    try:
        return visualize_attention(request.text)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.post(
    "/api/embeddings",
    response_model=EmbeddingResponse,
)
def embeddings(request: AttentionRequest) -> EmbeddingResponse:
    try:
        loaded = load_pretrained_model()
        result = inspect_embeddings(request.text, loaded)
        return EmbeddingResponse(**result)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error


@app.post(
    "/api/real-attention",
    response_model=RealAttentionResponse,
)
def real_attention(
    request: AttentionRequest,
    layer_index: int = Query(default=0, ge=0, le=5),
    head_index: int = Query(default=0, ge=0, le=11),
) -> RealAttentionResponse:
    try:
        loaded = load_pretrained_model()

        result = inspect_real_attention(
            text=request.text,
            loaded=loaded,
            layer_index=layer_index,
            head_index=head_index,
        )

        return RealAttentionResponse(**result)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error
