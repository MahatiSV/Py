# Document Management API

A small FastAPI CRUD service for documents. It demonstrates a separation between HTTP endpoints, validated request/response schemas, and document-storage operations.

## Project Structure

```text
document-management-api/
├── app/
│   ├── __init__.py
│   ├── crud.py       # In-memory create, read, update, and delete operations
│   ├── main.py       # FastAPI app and HTTP routes
│   ├── models.py     # Internal Document dataclass
│   └── schemas.py    # Pydantic request and response models
├── tests/
│   └── test_documents.py
├── main.py           # uv project starter placeholder; not the API entry point
├── pyproject.toml    # Dependencies and project/test configuration
└── uv.lock           # Locked dependency versions
```

## Run and Test

Requires Python 3.14 or newer and `uv`.

```powershell
uv sync
uv run uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation. Run the tests from this directory:

```powershell
uv run pytest
```

`uv` creates and uses the project's `.venv`; `uv.lock` keeps dependency resolution repeatable. A virtual environment isolates this project's packages from other Python projects. `uv run` executes a command in that environment without requiring manual activation.

## Endpoints

| Method | Path | Behavior |
| --- | --- | --- |
| `GET` | `/` | Welcome message. |
| `POST` | `/documents` | Validate and create a document; returns `201`. |
| `GET` | `/documents` | Return all documents. |
| `GET` | `/documents/{document_id}` | Return one document or `404`. |
| `PUT` | `/documents/{document_id}` | Replace a document's fields or return `404`. |
| `DELETE` | `/documents/{document_id}` | Delete a document or return `404`. |

## Design and Concepts

- **`models.py` and dataclasses:** `Document` is the internal data object. `@dataclass` supplies routine methods such as `__init__` and `__repr__` with little boilerplate. A dataclass does not validate runtime input, so it is used after request validation.
- **`schemas.py` and Pydantic:** `DocumentCreate` and `DocumentUpdate` define accepted input and enforce constraints such as non-empty titles. `DocumentResponse` defines the public output shape. `from_attributes=True` lets Pydantic build that response from the dataclass's attributes.
- **`main.py` and FastAPI:** Routes translate HTTP requests into calls to CRUD functions, select status codes, and report missing documents as `404`. FastAPI uses the schemas to validate input and document responses.
- **`crud.py`:** Owns data operations, not HTTP details. This separation makes the route layer easier to read and the storage implementation easier to replace.
- **`tests/test_documents.py`, pytest, and HTTPX:** Tests exercise endpoints through FastAPI's `TestClient` without starting a server. The fixture clears the in-memory store before and after each test so cases do not depend on execution order. HTTPX is a test dependency used by the installed Starlette/FastAPI test-client stack.

## Storage Limitation

Documents are stored in the module-level `documents` dictionary. Data is lost when the process restarts, and this storage is not shared between multiple server workers. This project is for learning and local demonstration; persistent storage requires a database and appropriate transaction handling.
