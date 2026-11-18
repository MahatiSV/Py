class Document:
    def __init__(self, title, content, documentType):
        self.title = title
        self.content = content
        self.documentType = documentType
    @property
    def word_count(self):  # Access as doc.word_count, without ()
        return len(self.content.split())
    
    # Add a get_summary() method that returns the first 10 words.
    def get_summary(self):
        return ' '.join(self.content.split()[:10])
    def document_type(self):
        return self.documentType

class PDFDocument(Document):
    def __init__(self, title, content, page_count):
        super().__init__(title, content, "PDF")
        self.page_count = page_count
    
    def document_type(self):
        return self.documentType + " with " + str(self.page_count) + " pages"

pdf_doc = PDFDocument("Sample PDF", "This is the content of the PDF document.", 5)
print(pdf_doc.word_count)
print(pdf_doc.get_summary())
print("Overridden Document Type by PDFDocument:", pdf_doc.document_type())




class Document:
    def __init__(self, title):
        self.title = title

    def display(self):
        print("Document - 2nd class:", self.title)


class PDFDocument(Document):
    def __init__(self, title, pages): # only child initializer is called
        super().__init__(title) 
        # without super, parent class __init__ won't be called, 
        # title won't be set in the parent class and display() won't work correctly
        # The parent initializer is not automatically called.

        # Therefore:

        # self.pages is initialized.

        # self.title is never initialized.

        # Calling pdf.display() tries to access a missing attribute.
        self.pages = pages


pdf = PDFDocument("Python", 100)

pdf.display()