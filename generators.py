def get_numbers():
    return [1, 2, 3]


result = get_numbers()

print(result)
print(type(result))

def numbers():
    print("A")

    yield 10

    print("B")

    yield 20

    print("C")


gen = numbers()

print("1")

print(next(gen))

print("2")

print(next(gen))

print("3")
# print(next(gen))  # This would raise StopIteration because the generator is exhausted

# Generator function to yield batches of documents
# generators are one time use, once exhausted they cannot be reused
def batch_documents(documents, batch_size):

    for i in range(0, len(documents), batch_size):
        yield documents[i:i + batch_size]


documents = [f"Document {i}" for i in range(1000)]

for batch in batch_documents(documents, 100):
    print(len(batch))