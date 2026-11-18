
from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    # Defines what the client must send
    # above one gives us data validation, serialization, type checking, and more for the input data.
    title: str = Field(min_length=1, max_length=100) # Field for title with validation constraints
    content: str = Field(min_length=1) # Field for content with validation constraints
    author: str = Field(min_length=1, max_length=80) # Field for author with validation constraints


class DocumentResponse(BaseModel):
    # Defines what the API returns

    # Since we're returning a dataclass through Pydantic, we need to enable attribute-based validation
    # This allows Pydantic to read the attributes of the dataclass directly rather than expecting a dictionary.
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    content: str
    author: str

class DocumentUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)
    author: str = Field(min_length=1, max_length=80)