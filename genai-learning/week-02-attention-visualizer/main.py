"""FastAPI routes for the local Transformer attention visualizer."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from attention import visualize_attention
from schemas import AttentionRequest, AttentionResponse, HealthResponse

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Transformer Attention Visualizer", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/api/attention", response_model=AttentionResponse)
def attention(request: AttentionRequest) -> AttentionResponse:
    try:
        return visualize_attention(request.text)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
