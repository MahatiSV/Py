
import json
from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

from app.config import Settings, get_settings
from app.schemas import (
    GenerateRequest,
    GenerateResponse,
    StructuredAnswer,
)
from app.services.llm_service import create_llm_service
from app.services.model_adapter import create_openrouter_resources


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the FastAPI application with injectable configuration."""

    if settings is None:
        settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """Manage inference resources during application startup and shutdown."""

        resources = None

        try:
            settings.validate()

            if settings.llm_provider == "openrouter":
                resources = await create_openrouter_resources(settings)

                llm_service = create_llm_service(
                    model=resources.model,
                    model_name=settings.openrouter_model,
                    provider=settings.llm_provider,
                )
            else:
                llm_service = create_llm_service(
                    provider=settings.llm_provider,
                )

            app.state.llm_service = llm_service

            yield

        finally:
            if resources is not None:
                await resources.close()

    application = FastAPI(
        title="LLM API Application",
        description=(
            "An educational LLM application demonstrating "
            "LangChain workflows, structured outputs and streaming."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    @application.get("/health")
    def health_check() -> dict[str, str]:
        """Check application availability."""

        return {"status": "healthy"}

    @application.post(
        "/api/v1/generate",
        response_model=GenerateResponse,
    )
    def generate(
        payload: GenerateRequest,
        request: Request,
    ) -> GenerateResponse:
        """Generate a conventional text response."""

        service = request.app.state.llm_service
        answer = service.generate_answer(payload.question)

        return GenerateResponse(
            answer=answer,
            model=service.model_name,
            mode=settings.llm_provider,
        )

    @application.post(
        "/api/v1/generate/structured",
        response_model=StructuredAnswer,
    )
    def generate_structured(
        payload: GenerateRequest,
        request: Request,
    ) -> StructuredAnswer:
        """Generate a Pydantic-validated structured response."""

        service = request.app.state.llm_service

        return service.generate_structured_answer(payload.question)

    @application.post("/api/v1/generate/stream")
    def generate_stream(
        payload: GenerateRequest,
        request: Request,
    ) -> StreamingResponse:
        """Stream generated text using Server-Sent Events."""

        service = request.app.state.llm_service

        def event_generator() -> Iterator[str]:
            for chunk in service.stream_answer(payload.question):
                data = json.dumps({"chunk": chunk})
                yield f"data: {data}\n\n"

            yield "data: [DONE]\n\n"

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    return application


app = create_app()
