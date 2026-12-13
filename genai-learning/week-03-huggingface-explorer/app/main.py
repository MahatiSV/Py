"""FastAPI application for the Pretrained Model Explorer."""

from fastapi import Depends, FastAPI, HTTPException, status

from app.core.config import (
    API_PREFIX,
    APP_NAME,
    APP_VERSION,
)
from app.schemas import (
    GenerationRequest,
    HealthResponse,
    InferenceRequest,
    InferenceResponse,
    ModelInfo,
)
from app.services.model_service import (
    MODEL_REGISTRY,
    ModelInferenceError,
    ModelLoadError,
    ModelService,
)

app = FastAPI(
    title=APP_NAME,
    description=("Explore pretrained Hugging Face models through a local REST API."),
    version=APP_VERSION,
)

model_service = ModelService()


def get_model_service() -> ModelService:
    """Provide the shared model service instance."""

    return model_service


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Check whether the API application is running."""

    return HealthResponse(
        status="healthy",
        application=APP_NAME,
        version=APP_VERSION,
    )


@app.get(
    f"{API_PREFIX}/models",
    response_model=list[ModelInfo],
)
def list_models() -> list[ModelInfo]:
    """List supported inference tasks and their models."""

    return [
        ModelInfo(
            task=task,
            model=configuration["model"],
            description=configuration["description"],
        )
        for task, configuration in MODEL_REGISTRY.items()
    ]


def execute_inference(
    task: str,
    text: str,
    max_new_tokens: int = 64,
    service: ModelService | None = None,
) -> InferenceResponse:
    """Execute inference and translate service errors into HTTP errors."""

    if service is None:
        service = model_service

    try:
        result = service.predict(
            task=task,
            text=text,
            max_new_tokens=max_new_tokens,
        )
        return InferenceResponse(**result)

    except ModelLoadError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    except ModelInferenceError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc


@app.post(
    f"{API_PREFIX}/sentiment",
    response_model=InferenceResponse,
)
def analyze_sentiment(
    request: InferenceRequest,
    service: ModelService = Depends(get_model_service),
) -> InferenceResponse:
    """Analyze positive or negative sentiment."""

    return execute_inference(
        task="sentiment",
        text=request.text,
        service=service,
    )


@app.post(
    f"{API_PREFIX}/classify",
    response_model=InferenceResponse,
)
def classify_text(
    request: InferenceRequest,
    service: ModelService = Depends(get_model_service),
) -> InferenceResponse:
    """Classify text into emotion categories."""

    return execute_inference(
        task="classification",
        text=request.text,
        service=service,
    )


@app.post(
    f"{API_PREFIX}/generate",
    response_model=InferenceResponse,
)
def generate_text(
    request: GenerationRequest,
    service: ModelService = Depends(get_model_service),
) -> InferenceResponse:
    """Generate text from a supplied prompt."""

    return execute_inference(
        task="generation",
        text=request.text,
        max_new_tokens=request.max_new_tokens,
        service=service,
    )
