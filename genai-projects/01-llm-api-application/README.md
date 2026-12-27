
# Week 04 – LLM API Application

A production-oriented Large Language Model (LLM) API application built with FastAPI, LangChain, and OpenRouter.

This project demonstrates how to build a modular LLM-powered REST API with support for natural language generation, Pydantic-validated structured responses, and real-time response streaming using Server-Sent Events (SSE).

The application supports two inference providers:

- **Deterministic Provider:** Provides predictable offline responses for development and automated testing.
- **OpenRouter Provider:** Connects to externally hosted language models through LangChain and OpenRouter.

The architecture separates API handling, LLM orchestration, provider integration, and resource management to make the application easier to maintain and extend.

---

## Features

- **FastAPI:** REST API implementation with request validation and automatic API documentation.
- **LangChain:** Composable LLM workflows using LangChain Expression Language (LCEL).
- **OpenRouter:** Integration with externally hosted language models.
- **Provider Abstraction:** Switch between deterministic and OpenRouter inference through configuration.
- **Text Generation:** Generate natural language responses using an LLM.
- **Structured Output:** Generate responses validated against Pydantic schemas.
- **Streaming:** Deliver generated responses progressively through Server-Sent Events (SSE).
- **Configuration Management:** Centralized provider configuration using environment variables and injectable settings.
- **Resource Management:** Explicit lifecycle management of synchronous and asynchronous HTTP clients.
- **TLS Certificate Handling:** Truststore integration for using the system certificate trust store.
- **Testing:** Automated API and service tests using pytest.
- **Code Quality:** Ruff linting and formatting checks.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API framework |
| LangChain Core | LLM orchestration and LCEL workflows |
| LangChain OpenRouter | OpenRouter model integration |
| OpenRouter | External LLM inference provider |
| Pydantic | Request validation and structured output |
| HTTPX | Synchronous and asynchronous HTTP clients |
| Truststore | System certificate trust integration |
| uv | Dependency and environment management |
| Pytest | Automated testing |
| Ruff | Linting and formatting |

---

## Architecture

The application follows a layered architecture that separates HTTP handling, business workflows, and provider-specific infrastructure.

```text
                 Client
                   |
                   v
          +------------------+
          |    FastAPI       |
          |    API Layer     |
          +------------------+
                   |
                   v
          +------------------+
          |   LLM Service    |
          |   Service Layer  |
          +------------------+
                   |
             LangChain LCEL
                   |
                   v
          +------------------+
          |  Model Adapter   |
          | Infrastructure   |
          +------------------+
                   |
                   v
          +------------------+
          |    OpenRouter    |
          | External Inference|
          +------------------+
```

The deterministic provider follows the same service interface without requiring an external model.

### Application Layers

**1. API Layer – `main.py`**

- Defines FastAPI endpoints.
- Handles incoming requests and response serialization.
- Exposes text generation, structured generation, and streaming endpoints.
- Manages application startup and shutdown through the lifespan mechanism.

**2. Service Layer – `llm_service.py`**

- Encapsulates LLM workflows.
- Builds reusable LangChain chains.
- Implements text generation and streaming.
- Validates structured responses using Pydantic output parsing.
- Supports both deterministic and OpenRouter-backed execution.

**3. Infrastructure Layer – `model_adapter.py`**

- Initializes the OpenRouter integration.
- Configures HTTPX clients.
- Integrates Truststore for TLS certificate validation.
- Manages external HTTP resources and their cleanup.

**4. Configuration Layer – `config.py`**

- Loads application settings.
- Selects the inference provider.
- Validates provider-specific configuration.
- Supports dependency injection through the Settings dataclass.

---

## Project Structure

```text
01-llm-api-application/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── llm_service.py
│       └── model_adapter.py
│
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_llm_service.py
│
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Getting Started

### 1. Prerequisites

- Python 3.12
- uv
- OpenRouter API key (only required for external inference)

### 2. Clone the Repository

```bash
git clone <repository-url>
cd genai-projects/01-llm-api-application
```

### 3. Install Dependencies

```bash
uv sync
```

### 4. Configure Environment Variables

Create a `.env` file in the project root or configure the environment variables directly in your terminal.

The application reads environment variables through its configuration module. A `.env` file is not automatically loaded unless an environment loader is configured separately.

**Option A: Deterministic Provider**

No API key is required.

```env
LLM_PROVIDER=deterministic
```

**Option B: OpenRouter Provider**

```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openrouter/free
```

Replace the model identifier with a model available to your OpenRouter account.

**Important:** Never commit API keys or other secrets.

### 5. Run the Application

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Alternative API documentation: http://127.0.0.1:8000/redoc

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/api/v1/generate` | Generate a text response |
| POST | `/api/v1/generate/structured` | Generate structured output |
| POST | `/api/v1/generate/stream` | Stream generated text |

### 1. Health Check

**Request**

```http
GET /health
```

**Example Response**

```json
{
  "status": "healthy"
}
```

### 2. Text Generation

**Request**

```http
POST /api/v1/generate
Content-Type: application/json
```

**Request Body**

```json
{
  "question": "What is LangChain?"
}
```

**Example Response**

```json
{
  "answer": "LangChain is a framework for building applications powered by language models...",
  "model": "openrouter/free",
  "mode": "openrouter"
}
```

The actual generated answer depends on the selected model.

### 3. Structured Generation

**Request**

```http
POST /api/v1/generate/structured
Content-Type: application/json
```

**Request Body**

```json
{
  "question": "Explain LangChain Expression Language"
}
```

**Example Response**

```json
{
  "answer": "LangChain Expression Language enables composable LLM workflows.",
  "key_points": [
    "Supports composable processing pipelines.",
    "Uses Runnable abstractions.",
    "Enables synchronous, asynchronous and streaming execution."
  ],
  "confidence": 0.95
}
```

The response is parsed and validated against the `StructuredAnswer` Pydantic schema.

The example illustrates the response structure; actual content is generated by the selected provider.

### 4. Streaming Generation

**Request**

```http
POST /api/v1/generate/stream
Content-Type: application/json
```

**Request Body**

```json
{
  "question": "Explain how LLM streaming works"
}
```

The endpoint returns a Server-Sent Events (SSE) stream.

**Example Events**

```text
data: {"chunk": "LLM"}

data: {"chunk": " streaming"}

data: {"chunk": " delivers"}

data: {"chunk": " incremental output."}

data: [DONE]
```

Each generated chunk is delivered as an SSE event. The final `[DONE]` event indicates completion.

---

## Configuration

The application supports provider selection through environment variables.

| Variable | Description | Default |
|---|---|---|
| `LLM_PROVIDER` | Inference provider | `deterministic` |
| `OPENROUTER_API_KEY` | OpenRouter API key | `None` |
| `OPENROUTER_MODEL` | OpenRouter model identifier | `openrouter/free` |

**Supported providers:**

- `deterministic`
- `openrouter`

The Settings dataclass provides injectable configuration, making it easier to create isolated application instances and test different configurations.

---

## Resource Management and TLS

The OpenRouter adapter explicitly manages synchronous and asynchronous HTTPX clients.

The application uses FastAPI's lifespan mechanism to:

1. Validate provider configuration.
2. Initialize model resources during startup.
3. Make the LLM service available to API endpoints.
4. Release HTTP resources during application shutdown.

Truststore integrates the operating system's certificate trust store with Python's SSL handling.

This was particularly useful when working in environments where outbound HTTPS traffic passes through corporate network infrastructure.

---

## Testing

The automated test suite uses the deterministic provider for repeatable offline testing.

This avoids:

- External API dependencies.
- API usage costs.
- Rate limits.
- Network-related test failures.

### Run Tests

```bash
uv run pytest -v
```

### Run Ruff Linting

```bash
uv run ruff check .
```

### Check Formatting

```bash
uv run ruff format --check .
```

### Automatically Apply Ruff Formatting

```bash
uv run ruff format .
```

### Test Coverage

The test suite covers:

- Health endpoint.
- Text generation endpoint.
- Structured generation endpoint.
- Streaming endpoint.
- Invalid request validation.
- Deterministic service workflows.
- OpenRouter model configuration validation.

**Note:** The deterministic tests verify application behavior without making real OpenRouter inference requests. Real-provider integration should be verified separately using valid credentials and network access.

---

## Key Engineering Decisions

### 1. LCEL for Workflow Composition

LangChain Expression Language provides a composable way to connect prompts, models, and output parsers.

For example:

```python
text_chain = prompt | model | StrOutputParser()
```

This separates prompt construction, inference, and response parsing into reusable components.

### 2. Deterministic Provider for Testing

A deterministic implementation allows the same service interface to be exercised without external inference.

This makes development and automated tests faster and more predictable.

### 3. Dependency Injection

The `create_app()` factory accepts a Settings instance.

This allows application configuration to be supplied explicitly rather than relying entirely on global environment state.

### 4. Explicit Resource Lifecycle

HTTP clients are initialized during application startup and closed during shutdown.

This provides predictable resource ownership and avoids leaving unmanaged HTTP connections.

### 5. Pydantic Structured Output

Structured responses are validated against a defined schema rather than relying exclusively on free-form model text.

---

## Learning Outcomes

Through this project, I explored:

- Building LLM-powered REST APIs with FastAPI.
- Understanding LangChain Expression Language (LCEL).
- Integrating externally hosted LLMs through OpenRouter.
- Implementing provider-independent service workflows.
- Generating Pydantic-validated structured responses.
- Implementing incremental response streaming using SSE.
- Managing application configuration through dependency injection.
- Managing synchronous and asynchronous HTTP resources.
- Handling TLS certificate trust in enterprise network environments.
- Writing deterministic automated tests for LLM applications.
- Applying separation of concerns and layered architecture.

---

## Future Improvements

Potential enhancements include:

- Additional LLM provider integrations.
- Fully asynchronous inference workflows.
- Improved structured-output retry and error handling.
- Authentication and rate limiting.
- Observability and request tracing.
- Docker containerization.
- CI/CD automation.
- More comprehensive real-provider integration tests.

---

## Project Information

| Attribute | Details |
|---|---|
| Project | GenAI Projects – Week 04 |
| Focus | Building an LLM-powered REST API |
| Framework | FastAPI |
| LLM Orchestration | LangChain |
| Inference Provider | OpenRouter |
| Language | Python 3.12 |
