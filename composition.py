class Metadata:
    def __init__(self, author):
        self.author = author

# Composition means building a class using objects of other classes.
class Document:
    def __init__(self, title, author):
        self.title = title
        self.metadata = Metadata(author)

doc = Document("Python", "John")

print(doc.title)
print(doc.metadata.author)