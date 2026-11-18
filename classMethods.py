
"""Quick notes: classmethod uses the class; staticmethod is a utility; property reads like an attribute."""


class Document:
    document_count = 0

    def __init__(self, title, content):
        self.title = title
        self.content = content
        Document.document_count += 1

    @classmethod
    def get_document_count(cls, doc1):  # cls refers to the class, not an instance
        print("Passed document doc1 title:", doc1.title) # print the title of the passed document instance
        return cls.document_count
    
    ## Use self for instance methods and cls for classmethods. 
    ## A classmethod can access instance data only if you explicitly pass an instance to it.

    @staticmethod
    def validate_title(title):  # No self or cls needed
        return bool(title.strip())

    @property
    def word_count(self):  # Access as doc.word_count, without ()
        return len(self.content.split())


if __name__ == "__main__":
    docs = [
        Document("Python", "Python"),
        Document("OOP", "Python has classes and objects"),
    ]
    doc1 = docs[0]
    doc1.document_count = 54
    print("*******doc1 document_count:", doc1.document_count) # attribute shadowing class variable
    doc2 = docs[1]
    print("*******doc2 document_count:", doc2.document_count) # class variable remains unchanged
    print("Documents:", Document.get_document_count(doc1))
    print("Valid title:", Document.validate_title("Python"))
    print("Empty title:", Document.validate_title(" "))
    for doc in docs:
        print(f"{doc.title}: {doc.word_count} words")


