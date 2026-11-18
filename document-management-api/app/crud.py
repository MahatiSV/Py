from app.models import Document
from app.schemas import DocumentCreate, DocumentUpdate


documents: dict[int, Document] = {} # In-memory storage for documents, keyed by their ID. Only persists for the lifetime of the application. 
# Restarting Uvicorn resets all documents.

next_document_id = 1

# The API route will receive this object and send it back as the HTTP response.

# Notice that our CRUD function doesn't know anything about HTTP status codes or API routing.

# That's separation of concerns. The CRUD layer handles data manipulation, while the API layer handles HTTP requests and responses.
def create_document(document_data: DocumentCreate) -> Document:
    global next_document_id

    document = Document(
        id=next_document_id,
        title=document_data.title,
        content=document_data.content,
        author=document_data.author
    )

    documents[next_document_id] = document

    next_document_id += 1

    return document

# Retrieves all documents from the in-memory storage.
def get_all_documents() -> list[Document]:
    return list(documents.values())

# Retrieves a single document by its ID from the in-memory storage.
def get_document_by_id(document_id: int) -> Document | None:
    return documents.get(document_id) # using get to safely retrieve the document by ID, returns None if not found (if used indexing, key error would occur)

# Updates an existing document by its ID. If the document is not found, returns None.
def update_document(
    document_id: int,
    document_data: DocumentUpdate
) -> Document | None:

    document = documents.get(document_id)

    if document is None:
        return None

    document.title = document_data.title
    document.content = document_data.content
    document.author = document_data.author

    return document

# Deletes an existing document by its ID. If the document is not found, returns None.
def delete_document(document_id: int) -> Document | None:
    return documents.pop(document_id, None)