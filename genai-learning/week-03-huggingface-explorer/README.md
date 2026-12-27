# Week 3: Hugging Face Model Explorer

A local FastAPI service for exploring **pretrained** natural language models.
It exposes sentiment analysis, emotion classification, and text generation
through HTTP. This is an inference project: it does not train or fine-tune a
model. It runs models on the CPU, not on a hosted inference API.

## Get started

You need Python **3.12** and [uv](https://docs.astral.sh/uv/). In a PowerShell
terminal, from the repository root:

```powershell
cd genai-learning\week-03-huggingface-explorer
uv sync --locked
uv run uvicorn app.main:app --reload
```

Keep the server running and open `http://127.0.0.1:8000/docs` for the
interactive API. Use a second PowerShell terminal in the same project folder
for the examples and tests below. Stop the server with Ctrl+C.

Installing dependencies requires network access. The first request for each
task also normally downloads its model and tokenizer from Hugging Face; this
can take time and disk space. Later requests reuse the in-process pipeline;
model files are also cached on disk by Hugging Face. A process restart clears
the in-memory pipeline cache, not the downloaded files. No API key is required
for the configured public models under normal access conditions. Network,
certificate, cache-permission, or model availability problems can still prevent
loading.

Optionally set `HF_HOME` **before** starting the server to choose Hugging
Face's cache location:

```powershell
$env:HF_HOME = 'C:\hf-cache'
uv run uvicorn app.main:app --reload
```

This setting is used by the Hugging Face libraries; `MODEL_CACHE_DIR` in
`app/core/config.py` reads it but is not passed to the pipeline by this app.
The directory must be writable. An already populated cache can support later
runs without a download, but offline loading is not separately configured or
guaranteed by this application.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Reports the application name, version and `healthy` status; does not load or check models. |
| GET | `/api/v1/models` | Lists the configured tasks, model IDs and descriptions; does not load them. |
| POST | `/api/v1/sentiment` | Predicts positive or negative sentiment. |
| POST | `/api/v1/classify` | Returns emotion labels and scores. |
| POST | `/api/v1/generate` | Continues a prompt with generated text. |

All POST endpoints accept `text`, a string stripped of surrounding whitespace
and limited to 1-5,000 characters after stripping. Generation also accepts
`max_new_tokens` from 1 to 256, defaulting to 64. This is a maximum number of
**new tokens**, not a word or character count. Tokenization and model-specific
limits are separate from the API's character limit; inputs are passed with
truncation enabled.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/api/v1/models

Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/v1/sentiment `
  -ContentType 'application/json' -Body '{"text":"I enjoyed learning Python."}'

Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/v1/classify `
  -ContentType 'application/json' -Body '{"text":"I am excited but nervous."}'

Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/v1/generate `
  -ContentType 'application/json' `
  -Body '{"text":"Artificial intelligence","max_new_tokens":32}'
```

Each successful inference response has `task`, `model`, and `results` fields.
For example, the following is an **illustrative** sentiment result; actual
labels and scores depend on the input and model:

```json
{
  "task": "sentiment",
  "model": "distilbert/distilbert-base-uncased-finetuned-sst-2-english",
  "results": [{"label": "POSITIVE", "score": 0.99}]
}
```

Classification results contain multiple label/score objects; generation
results contain `generated_text`, normally including the supplied prompt.
Invalid requests return `422`, model-loading errors return `503`, and
inference errors return `500`. Model outputs are predictions, not guaranteed
facts; generated text may be inaccurate or inappropriate.

## Models and dependencies

| Task | Model | Transformers pipeline | Purpose |
| --- | --- | --- | --- |
| Sentiment | `distilbert/distilbert-base-uncased-finetuned-sst-2-english` | `sentiment-analysis` | Positive/negative sentiment. |
| Classification | `SamLowe/roberta-base-go_emotions` | `text-classification` | Emotion scores; `top_k=None` requests all labels. |
| Generation | `distilgpt2` | `text-generation` | Prompt continuation; `do_sample=False` disables sampling. |

- **Transformers** provides the pipeline interface, tokenizers, model
  architectures and pretrained model loading. It handles much of the
  preprocessing and output formatting around inference.
- **PyTorch (`torch`)** supplies the tensor operations and neural-network
  runtime used to execute these model computations. The configured uv index
  supplies CPU builds, and `MODEL_DEVICE = -1` selects CPU inference.
- **FastAPI** provides routes, dependency injection and OpenAPI documentation;
  **Pydantic** validates request and response data.
- **Uvicorn** serves the ASGI application; **uv** manages the environment and
  lockfile. NumPy is also declared as a dependency.

These are different layers, not competing tools: FastAPI receives an HTTP
request, Transformers prepares and runs the selected pipeline, and PyTorch
executes its tensor computations. Transformers can support other backends in
other configurations; this project's declared backend is PyTorch.

## Architecture and request flow

```text
HTTP client
    -> FastAPI route (app/main.py)
    -> Pydantic request validation (app/schemas.py)
    -> injected shared ModelService
    -> registry -> cached pipeline or first-use model load
    -> tokenizer + model inference on CPU
    -> response schema -> JSON
```

For example, `POST /api/v1/sentiment` validates `text`, then the route calls
`execute_inference`, which invokes `ModelService.predict("sentiment", ...)`.
The service looks up the model, loads its pipeline if necessary, runs it with
truncation and returns the task, model and results. The route converts a
`ModelLoadError` to `503` and a `ModelInferenceError` to `500`.

The registry keeps model selection in one place. Lazy loading makes startup
lighter but shifts download and loading latency to the first request. The
in-memory cache avoids reloading on later requests but consumes memory and is
per process; separate workers do not share it. The code does not synchronize
simultaneous first loads, so caching should not be treated as a concurrency
guarantee. FastAPI dependency injection also lets tests replace the service
without downloading models.

## Project files

| File | Responsibility |
| --- | --- |
| `app/main.py` | FastAPI app, shared service dependency, routes and HTTP error translation. |
| `app/schemas.py` | Pydantic request/response contracts, validation and task names. |
| `app/core/config.py` | App metadata, CPU setting and input/generation limits. |
| `app/services/model_service.py` | Model registry, lazy pipeline cache, inference options and service errors. |
| `app/__init__.py`, `app/core/__init__.py`, `app/services/__init__.py` | Package markers. |
| `tests/test_api.py` | API validation, endpoint and error handling tests using a fake service. |
| `tests/test_model_service.py` | Registry, cache and pipeline-argument tests using substitutes. |
| `pyproject.toml` | Python requirement, dependencies, uv index, pytest and Ruff settings. |
| `uv.lock`, `.python-version` | Resolved dependency lock and selected Python version. |
| `.gitignore` | Project-specific generated-file exclusions. |
| `main.py` | Starter placeholder that prints a greeting; it is **not** the API entry point. |

## Testing and troubleshooting

From the project directory:

```powershell
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Tests replace the service or pipeline; they do **not** demonstrate a real
model download or real-model inference. To check a real model, start the server
and submit one of the POST examples above. This may download model artifacts.

- If setup fails, check Python 3.12, `uv`, network access and available disk
  space. The lockfile and dependency indexes must be reachable when packages
  are not already cached.
- A `503` on first inference means model loading failed. Check connectivity,
  certificate trust, model availability, cache permissions and compatibility.
- A `500` means inference failed after loading was attempted; try shorter input
  or a smaller generation limit. The API returns a general error message and
  does not explicitly log the underlying exception, so diagnosis may require
  debugging the service.
- A `422` means the request did not meet the schema. Check the `text` field
  and, for generation, the `max_new_tokens` range.
- `/health` returning healthy does not prove that any model can load or run.

## Revision and interview checkpoints

1. **Why pretrained models?** They let us use learned parameters for inference
   without training from scratch. The trade-offs include download size,
   resource use, model bias and limited control over model behavior.
2. **Why both Transformers and PyTorch?** Transformers supplies
   model/tokenizer abstractions and pipelines; PyTorch provides the underlying
   tensor and model execution runtime. The HTTP layer is separate from both.
3. **Why lazy loading and caching?** Startup avoids loading every model, and
   repeated calls reuse a pipeline. First requests are slower, and loaded models
   stay in process memory.
4. **How do the tasks differ?** Sentiment predicts polarity, classification
   returns emotion scores, and generation predicts a continuation. A score is
   not a guarantee of correctness.
5. **How do we test without models?** API tests override the service dependency;
   service tests substitute pipelines. This makes tests fast and isolated but
   leaves real downloads, compatibility and model quality to separate checks.
6. **What is missing for production?** Authentication, rate limits, resource
   controls, synchronized loading, robust monitoring and real-model
   integration checks are not implemented. Assess privacy and model licensing
   before using real data or deploying the service.

This week builds on Week 1's API validation and text processing, and Week 2's
attention concepts. Unlike Week 2's fixed toy calculations, these models use
pretrained learned parameters.