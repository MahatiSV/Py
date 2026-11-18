
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import crud


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_documents():
    """Reset in-memory storage before and after every test."""
    crud.documents.clear()
    crud.next_document_id = 1

    yield

    crud.documents.clear()
    crud.next_document_id = 1


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Document Management API"
    }


def test_create_document():
    payload = {
        "title": "Python Basics",
        "content": "Learning FastAPI and Pytest",
        "author": "John"
    }

    response = client.post("/documents", json=payload)

    assert response.status_code == 201

    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Python Basics"
    assert data["content"] == "Learning FastAPI and Pytest"
    assert data["author"] == "John"


def test_get_all_documents():
    payload = {
        "title": "Python Basics",
        "content": "Learning Python",
        "author": "John"
    }

    client.post("/documents", json=payload)

    response = client.get("/documents")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Python Basics"


def test_get_document_by_id():
    payload = {
        "title": "FastAPI",
        "content": "Building APIs",
        "author": "Jane"
    }

    create_response = client.post("/documents", json=payload)
    document_id = create_response.json()["id"]

    response = client.get(f"/documents/{document_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "FastAPI"


def test_get_nonexistent_document():
    response = client.get("/documents/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


def test_update_document():
    payload = {
        "title": "Python Basics",
        "content": "Initial content",
        "author": "John"
    }

    create_response = client.post("/documents", json=payload)
    document_id = create_response.json()["id"]

    updated_payload = {
        "title": "Advanced Python",
        "content": "Updated content",
        "author": "Jane"
    }

    response = client.put(
        f"/documents/{document_id}",
        json=updated_payload
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Advanced Python"
    assert response.json()["content"] == "Updated content"
    assert response.json()["author"] == "Jane"


def test_update_nonexistent_document():
    payload = {
        "title": "Python",
        "content": "Content",
        "author": "John"
    }

    response = client.put("/documents/999", json=payload)

    assert response.status_code == 404


def test_delete_document():
    payload = {
        "title": "Python Basics",
        "content": "Learning Python",
        "author": "John"
    }

    create_response = client.post("/documents", json=payload)
    document_id = create_response.json()["id"]

    response = client.delete(f"/documents/{document_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Document deleted successfully"
    assert response.json()["document_id"] == document_id

    # Verify that the document is actually deleted
    get_response = client.get(f"/documents/{document_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_document():
    response = client.delete("/documents/999")

    assert response.status_code == 404


def test_create_document_with_invalid_payload():
    payload = {
        "title": "",
        "content": "Some content",
        "author": "John"
    }

    response = client.post("/documents", json=payload)

    assert response.status_code == 422
