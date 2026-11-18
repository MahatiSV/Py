import asyncio

from fastapi import FastAPI, Depends

app = FastAPI()


# GET / → Return {"message": "My first FastAPI application"}.
@app.get("/") 
def my_first_fastapi_application():
    return {"message": "My first FastAPI application"}

# GET /documents → Return a list containing three document titles.
@app.get("/documents")
def get_documents():
    return {
        "documents": [
            "Python Basics",
            "RAG Fundamentals",
            "FastAPI Guide"
        ]
    }

# GET /health → Return {"status": "healthy"}.
@app.get("/health")
def health():
    return {"status": "healthy"}

# GET /documents/{document_id}/chunks → Return the chunks of a specific document with pagination. 
# path parameters: document_id, query parameters: page, limit
@app.get("/documents/{document_id}/chunks")
def get_document_chunks(
    document_id: int,
    page: int = 1,
    limit: int = 10
):
    return {
        "document_id": document_id,
        "page": page,
        "limit": limit
    }
# example - GET /documents/101/chunks?page=2&limit=5

# GET /documents/{document_id} - accept integer parameter and return document ID
@app.get("/documents/{document_id}")
def get_document(document_id: int):
    return {"document_id": document_id}

# GET /search
# two query parameters: category, limit
@app.get("/search")
@app.post("/documents", status_code=status.HTTP_201_CREATED)
def create_document(document: Document):
    return {
        "message": "Document created successfully",
        "document": document.model_dump()
    }

# POST /documents 
# Accept a JSON body with a document title, content and category and return the submitted document using model_dump() and http status code 201.
from pydantic import BaseModel
from fastapi import status

class Document(BaseModel):
    title: str
    content: str
    category: str

@app.post("/documents", status_code=status.HTTP_201_CREATED)
def create_document(document: Document):
    return {
        "message": "Document created successfully",
        "document": document.model_dump()
    }

class DocumentResponse(BaseModel):
    id: int
    title: str
    category: str
# response model example
# response model - validate/ serialize/ filter the response data (from API endpoint) according to the model
@app.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int):
    # Example response data
    response_data = {
        "id": document_id,
        "title": "Sample Document",
        "category": "AI",
        "internal_notes": "Private information" # This field will be ignored by the response model (as it's not defined in DocumentResponse)
    }
    return response_data

# Dependency Injection - obj/ function gets the resrc/ services it needs 
# instead of itself creating manually
def get_current_user():
    return {"username": "john"}

@app.get("/profile")
def get_profile(user: dict = Depends(get_current_user)):
    # returned values is injected into endpoint as user
    return {
        "user": user
    }

# Dependency Injection is a design pattern where dependencies are provided to a function or class rather than created inside it. 
# FastAPI implements this using Depends(), helping us reuse database connections, authentication logic and other shared resources.

# synchronous endpoint
@app.get("/sync")
def sync_endpoint():
    return {"message": "Synchronous endpoint"}

# asynchronous
@app.get("/async")
async def async_endpoint():
    await asyncio.sleep(2)
    return {"message": "Asynchronous endpoint"}
