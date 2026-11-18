from fastapi import FastAPI, status, HTTPException
from app import crud
from app.schemas import DocumentCreate, DocumentResponse, DocumentUpdate

app = FastAPI(
    title="Document Management API",
    description="An API to manage documents",
    version="1.0.0"
)

# Root endpoint for the API, returns a welcome message.
@app.get("/")
def home():
    return {"message": "Welcome to Document Management API"}

# Creates a new document.
@app.post(
    "/documents",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(document: DocumentCreate):
    return crud.create_document(document)

# Retrieves all documents.
@app.get(
    "/documents",
    response_model=list[DocumentResponse] # API returns a list of documents, with each document following the DocumentResponse schema.
)
def get_all_documents():
    return crud.get_all_documents()

# Retrieves a single document by its ID. If the document is not found, raises a 404 HTTP exception.
@app.get(
    "/documents/{document_id}",
    response_model=DocumentResponse
)
def get_document(document_id: int):
    document = crud.get_document_by_id(document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    return document

# Updates an existing document by its ID. If the document is not found, raises a 404 HTTP exception.
@app.put(
    "/documents/{document_id}",
    response_model=DocumentResponse
)
def update_document(
    document_id: int,
    document_data: DocumentUpdate
):
    document = crud.update_document(document_id, document_data)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return document

# Deletes an existing document by its ID. If the document is not found, raises a 404 HTTP exception.
@app.delete("/documents/{document_id}")
def delete_document(document_id: int):
    document = crud.delete_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }