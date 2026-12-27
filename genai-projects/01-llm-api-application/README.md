Week 04 – LLM API Application

A production-oriented FastAPI application demonstrating Large Language Model (LLM) integration using LangChain and OpenRouter.

The application provides text generation, structured output generation, and token streaming through REST API endpoints. It also includes a deterministic provider for offline development and testing.

Features
FastAPI: REST API implementation with request validation.
LangChain: Composable LLM workflows using LCEL.
OpenRouter: Integration with externally hosted language models.
Deterministic Provider: Offline inference for repeatable testing without API costs.
Text Generation: Generate natural language responses.
Structured Output: Generate Pydantic-validated responses.
Streaming: Stream generated responses using Server-Sent Events (SSE).
Configuration Management: Provider configuration through environment variables.
Resource Management: Explicit HTTP client lifecycle management.
Testing: Automated API and service tests using pytest.
Code Quality: Ruff linting and formatting checks.
Technology Stack
Technology	Purpose
Python 3.12	Programming language
FastAPI	REST API framework
LangChain Core	LLM orchestration
LangChain OpenRouter	Model integration
OpenRouter	LLM inference provider
Pydantic	Data validation
HTTPX	HTTP client
Truststore	System certificate trust integration
uv	Dependency and environment management
Pytest	Automated testing
Ruff	Linting
Project Structure
text
01-llm-api-application/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   └── services/
│       ├── __init__.py
│       ├── llm_service.py
│       └── model_adapter.py
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_llm_service.py
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md

Getting Started
1. Prerequisites
Python 3.12
uv package manager
An OpenRouter API key (only when using the OpenRouter provider)
2. Clone the repository
bash
git clone <repository-url>
cd genai-projects/01-llm-api-application

3. Install dependencies
bash
uv sync

4. Configure environment variables

Create a .env file in the project root.

For deterministic offline execution:

env
LLM_PROVIDER=deterministic


For OpenRouter inference:

env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openrouter/free


The application reads environment variables directly. Ensure they are available in the process environment before starting the server.

Never commit API keys or other secrets.

5. Run the application
bash
uv run uvicorn app.main:app --reload


The application will be available at:

text
http://127.0.0.1:8000


Interactive API documentation:

text
http://127.0.0.1:8000/docs

API Endpoints
Method	Endpoint	Description
GET	/health	Health check
POST	/api/v1/generate	Generate a text response
POST	/api/v1/generate/structured	Generate structured output
POST	/api/v1/generate/stream	Stream generated text
Text Generation

Request:

json
{
  "question": "What is LangChain?"
}


Endpoint:

text
POST /api/v1/generate

Structured Generation

Endpoint:

text
POST /api/v1/generate/structured


Returns a validated response containing an answer, key points, and confidence score.

Streaming Generation

Endpoint:

text
POST /api/v1/generate/stream


Uses Server-Sent Events (SSE) to deliver generated text progressively.

Running Tests

The automated tests use the deterministic provider, avoiding repeated external API calls, API costs, rate limits, and network dependencies.

Run all tests:

bash
uv run pytest -v


Run lint checks:

bash
uv run ruff check .


Run Ruff formatting checks:

bash
uv run ruff format --check .

Architecture

The application separates responsibilities into three layers:

API Layer (main.py) – Handles HTTP requests, responses, and streaming.
Service Layer (llm_service.py) – Implements text generation, structured output, and streaming workflows using LangChain.
Infrastructure Layer (model_adapter.py) – Initializes the OpenRouter model and manages HTTP resources.

The deterministic provider implements the same service workflows without requiring external inference.

Learning Outcomes
Building LLM-powered REST APIs with FastAPI.
Understanding LangChain Expression Language (LCEL).
Integrating external LLM providers using OpenRouter.
Working with Pydantic structured outputs.
Implementing Server-Sent Events for streaming.
Managing configuration and external resources.
Writing deterministic tests for LLM applications.
Applying separation of concerns and dependency injection.
Future Improvements
Add additional LLM providers.
Introduce asynchronous inference workflows.
Improve structured-output error handling.
Add authentication and rate limiting.
Add observability and request tracing.
Add Docker support and CI/CD automation.

Project: GenAI Projects – Week 04
Focus: Building an LLM-powered API using FastAPI, LangChain, and OpenRouter.