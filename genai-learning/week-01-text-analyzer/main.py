"""FastAPI routes for checking the service and exploring text."""

from fastapi import FastAPI

from schemas import AnalyzeResponse, CleanResponse, HealthResponse, TextRequest
from text_processing import analyze_text, clean_text

app = FastAPI(title="Text Analyzer API", version="0.1.0")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: TextRequest) -> AnalyzeResponse:
    return analyze_text(request.text)


@app.post("/clean", response_model=CleanResponse)
def clean(request: TextRequest) -> CleanResponse:
    return CleanResponse(cleaned_text=clean_text(request.text))
