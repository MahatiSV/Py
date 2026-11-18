from dataclasses import dataclass


@dataclass # This decorator automatically generates special methods like __init__() and __repr__() for the class.
class Document: # A dataclass is useful for representing structured data without writing a lot of boilerplate code.

    id: int
    title: str
    content: str
    author: str