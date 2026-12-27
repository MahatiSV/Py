"""Hugging Face model loading and inference services.

- Lazy loading: Models load only when an endpoint first requests them.
  This avoids loading all three models at application startup.
- Caching: ``_pipelines`` stores loaded pipelines; subsequent requests reuse them.
- Device: ``MODEL_DEVICE`` explicitly selects the configured device.
- Classification: ``top_k=None`` returns all emotion labels and scores.
- Truncation: Prevents excessively long inputs from exceeding model token limits.
- Exception handling: Separates model-loading failures from inference failures.
"""

from typing import Any

from app.core.config import MODEL_DEVICE

MODEL_REGISTRY: dict[str, dict[str, str]] = {
    "sentiment": {
        "model": "distilbert/distilbert-base-uncased-finetuned-sst-2-english",
        "pipeline": "sentiment-analysis",
        "description": "Predicts positive or negative sentiment.",
    },
    "classification": {
        "model": "SamLowe/roberta-base-go_emotions",
        "pipeline": "text-classification",
        "description": "Classifies text into multiple emotion categories.",
    },
    "generation": {
        "model": "distilgpt2",
        "pipeline": "text-generation",
        "description": "Generates text continuations from a prompt.",
    },
}


class ModelLoadError(RuntimeError):
    """Raised when a pretrained model cannot be loaded."""


class ModelInferenceError(RuntimeError):
    """Raised when model inference fails."""


class ModelService:
    """Loads pretrained models lazily and performs inference."""

    def __init__(self) -> None:
        self._pipelines: dict[str, Any] = {}

    def _get_pipeline(self, task: str) -> Any:
        """Return a cached pipeline or load it on first use."""

        if task not in MODEL_REGISTRY:
            raise ValueError(f"Unsupported task: {task}")

        if task not in self._pipelines:
            configuration = MODEL_REGISTRY[task]

            try:
                from transformers import pipeline

                self._pipelines[task] = pipeline(
                    task=configuration["pipeline"],
                    model=configuration["model"],
                    device=MODEL_DEVICE,
                )
            except Exception as exc:
                raise ModelLoadError(
                    f"Could not load model for task '{task}'. "
                    "Check model availability, network access, "
                    "cache permissions and model compatibility."
                ) from exc

        return self._pipelines[task]

    def predict(
        self,
        task: str,
        text: str,
        max_new_tokens: int = 64,
    ) -> dict[str, Any]:
        """Run inference using the selected task pipeline."""

        if task not in MODEL_REGISTRY:
            raise ValueError(f"Unsupported task: {task}")

        model_name = MODEL_REGISTRY[task]["model"]

        try:
            model_pipeline = self._get_pipeline(task)

            if task == "generation":
                results = model_pipeline(
                    text,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    truncation=True,
                )
            elif task == "classification":
                results = model_pipeline(
                    text,
                    top_k=None,
                    truncation=True,
                )
            else:
                results = model_pipeline(text, truncation=True)

            return {
                "task": task,
                "model": model_name,
                "results": results,
            }

        except ModelLoadError:
            raise
        except Exception as exc:
            raise ModelInferenceError(f"Inference failed for task '{task}'.") from exc
