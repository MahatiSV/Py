# class InvalidDocumentError(Exception):
#     pass


# def process_document(content):

#     try:
#         if not content:
#             raise InvalidDocumentError("Empty document")

#         print("Processing document")

#     except ValueError:
#         print("Invalid value")

#     else:
#         print("Processing successful")

#     finally:
#         print("Cleanup completed")


# process_document("")


def add(a: int, b: int) -> int:
    return a + b

print(add('A', 'ab'))

# no TypeError as no runtime type checking is enforced by placing type hints
def process_documents(documents: list[str]) -> int:
    return len(documents)

print(process_documents([1,2,3,"a"]))