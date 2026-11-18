from pydantic import BaseModel, Field

# # This is a simple Document class without Pydantic validation
# # although we have type hints, they are not enforced at runtime
# class Document:
#     title: str
#     content: str
#     page_count: int
#     def __init__(self, title: str, content: str, page_count: int):
#         self.title = title
#         self.content = content
#         self.page_count = page_count

# # Example usage
# doc = Document(title="Sample Document", content="This is a sample document.", page_count="five")
# print(doc.page_count)


# # This is a simple Document class with Pydantic validation
# class Document(BaseModel):
#     # along with type validation at runtime, using Pydantic's Field constraints
#     title: str = Field(min_length=3, max_length=100)
#     content: str = Field(min_length=10)
#     page_count: int = Field(gt=0, le=1000)

# # Example usage
# doc = Document(
#     title="RAG",
#     content="Learn retrieval augmented generation",
#     page_count=25
# )
# print(doc.model_dump_json()) # This will print the JSON representation of the valid Document instance

# # This will raise a validation error because "five" is not an int
# # doc = Document(title="Sample Document", content="This is a sample document.", page_count="five")
# # print(doc.page_count)

# # This will raise a validation error because the page_count is negative, title is too short, and content is too short
# doc = Document(
#     title="AI",
#     content="Learn RAG",
#     page_count=-5
# )
# print(doc.model_dump_json()) # This will raise a validation error and print the details of the error


# Custom validation using field_validator
# from pydantic import field_validator

# class DocumentWithCustomValidation(BaseModel):
#     title: str = Field(min_length=1, max_length=100)
#     content: str = Field(min_length=10)
#     page_count: int = Field(gt=0, le=1000)

#     @field_validator('title')
#     def title_must_not_be_ai_min_length(cls, value):
#         if len(value) < 2:
#             raise ValueError('Title must be at least 2 characters long')
#         if value.lower() == 'ai':
#             raise ValueError('Title cannot be "AI"')
#         return value

# # Example usage
# doc = DocumentWithCustomValidation(
#     title="RAG",
#     content="Learn retrieval augmented generation",
#     page_count=25
# )
# print(doc.model_dump_json())

# # This will raise a validation error because the title is "AI"
# # doc = DocumentWithCustomValidation(
# #     title="AI",
# #     content="Learn retrieval augmented generation",
# #     page_count=25
# # )
# # print(doc.model_dump_json())

# # This will raise a validation error because the title is too short (less than 3 characters)
# doc = DocumentWithCustomValidation(
#     title=" ",
#     content="Learn retrieval augmented generation",
#     page_count=25
# )
# print(doc.model_dump_json())


# Nested Pydantic models example
class Author(BaseModel):
    name: str
    email: str


class Metadata(BaseModel):
    category: str
    page_count: int


class Document(BaseModel):
    title: str
    content: str
    author: Author
    metadata: Metadata

doc = Document(
    title="RAG Fundamentals",
    content="Learn RAG",
    author={
        "name": "John",
        "email": "john@example.com"
    },
    metadata={
        "category": "AI",
        "page_count": 25
    }
)
print(doc.model_dump_json())
print(doc.author.name)
print(doc.metadata.category)
print(doc.metadata.page_count)