# Python Learning Projects

This repository contains Python learning exercises and focused API projects. All standalone projects include their own dependencies, tests, and documentation.

## Structure

```text
Py/
├── Python fundamentals (classMethods.py, decorators.py, etc.)
│
├── genai-learning/              # GenAI learning projects aligned with syllabus
│   ├── week-01-text-analyzer/   # FastAPI text preprocessing demo
│   ├── week-02-attention-visualizer/  # Interactive Transformer attention demo
│   └── week-03-huggingface-explorer/ # Local pretrained-model inference API
│
└── document-management-api/     # FastAPI + CRUD foundation project
    ├── app/
    ├── tests/
    ├── main.py
    ├── pyproject.toml
    └── README.md
```

## Projects

**GenAI Learning** projects demonstrate concepts from the GenAI curriculum:
- [**Week 1: Text Analyzer**](genai-learning/week-01-text-analyzer/) — FastAPI, Pydantic validation, text preprocessing, Bag of Words
- [**Week 2: Attention Visualizer**](genai-learning/week-02-attention-visualizer/) — Positional encoding, Q/K/V projections, scaled dot-product attention, multi-head mechanics
- [**Week 3: Hugging Face Explorer**](genai-learning/week-03-huggingface-explorer/) — Local CPU inference using pretrained sentiment, emotion classification, and text-generation models; model downloads are normally required on first use.

**Foundation Projects:**
- [**Document Management API**](document-management-api/) — Demonstrates FastAPI, Pydantic, local CRUD, testing patterns. See its README for setup.

## Learning Files

Python fundamentals covering core language concepts used throughout the projects:

| File | Main concepts |
| --- | --- |
| `classMethods.py` | Class, instance, and static methods; class and instance attributes; attribute shadowing; `property`. |
| `composition.py` | Composition: a `Document` contains a `Metadata` object (a has-a relationship). |
| `comprehensions.py` | List, dict, set, and generator comprehensions; conditional comprehensions; nested iteration. |
| `decorators.py` | Functions that wrap other functions; `functools.wraps` preserves the wrapped function's metadata. |
| `duckTyping.py` | Code depends on an object's behavior (`process()`), not its inheritance or declared type. |
| `encapsulation.py` | Controlled access to state, validation, and name mangling. Its examples are currently commented out. |
| `excptionsTypeHs.py` | Exception handling examples and type hints. The filename is spelled exactly this way on disk. |
| `generators.py` | `yield`, lazy iteration, exhausted generators, and processing data in batches. |
| `Inheritance.py` | Base and child classes, overriding methods, and `super()` to initialize the base class. |
| `lambda.py` | Anonymous functions; `map()`, `filter()`, `sorted()` with lambdas; return tuples. |
| `property.py` | Getter/setter validation and exposing controlled state with attribute-style access. |
| `Pydantic.py` | Runtime data validation, field constraints, nested models, and serialization. |
| `main.py` | Exploratory FastAPI routes and request/response examples; this is not the maintained document API. |

## Core Concepts

- **Class attribute:** Stored on the class and shared as a default by its instances. In `classMethods.py`, `document_count` starts as a class attribute.
- **Instance attribute:** Stored on one object, usually through `self.name`. Each document can have its own `title` or `content`.
- **Attribute shadowing:** Assigning `doc.document_count = 54` creates an instance attribute that takes precedence when reading that name from `doc`; it does not change `Document.document_count`.
- **Class method:** Receives the class as `cls`; useful for class-level state or alternate constructors. **Static method:** Receives no implicit instance or class; useful for a related utility that needs neither.
- **Property:** Makes a method available through attribute syntax, such as `doc.word_count`. A property is useful for computed values or controlled reads/writes without changing the public interface into method calls.
- **Composition:** Builds an object from other objects. Prefer it when one object owns or uses another object without needing to be a subtype.
- **Inheritance:** Models an is-a relationship and reuses or specializes a base class. Use it when subclasses genuinely follow the base class's contract; otherwise composition or duck typing is often simpler.
- **Duck typing:** Accepts objects that provide the required behavior. It avoids unnecessary inheritance requirements and lets unrelated classes work with the same function.
- **Type hints:** Help readers, editors, and static analyzers. Python does not enforce ordinary annotations at runtime; validate untrusted input separately.
- **Dataclass:** `@dataclass` generates common data-container methods such as `__init__` and `__repr__`. It is lightweight for trusted, already-validated internal data, but does not validate values at runtime.
- **Pydantic:** Validates and parses data at runtime, including API input, and can serialize model values. It is useful at external boundaries where data must be checked; it complements rather than replaces dataclasses used internally.
- **Exceptions:** Represent and handle error conditions explicitly. Catch only errors the caller can meaningfully handle; use `finally` for cleanup that must happen either way.
- **Generators:** Produce values on demand instead of building a complete result list. They suit large or streamed inputs; a generator is normally consumed once.

## Environment and Tools

- **Virtual environment (`.venv`):** Keeps a project's installed packages separate from other Python projects. The API project has its own environment; activate it in PowerShell with `.venv\Scripts\Activate.ps1` after entering `document-management-api/`, or use `uv run` so activation is unnecessary.
- **uv:** Manages the API project's Python environment and dependencies from `pyproject.toml`; `uv.lock` records resolved versions for repeatable installs. From the API directory, use `uv sync` to install and `uv run <command>` to run a command in the project environment.
- **HTTPX and FastAPI `TestClient`:** `tests/test_documents.py` sends requests to the app in tests without starting a separate server. HTTPX provides the client transport used by the installed Starlette/FastAPI test client.
- **Uvicorn:** Runs the FastAPI application as an ASGI server for local HTTP requests.

For exact commands and API behavior, see [`document-management-api/README.md`](document-management-api/README.md).
