# Duck Typing in Python
# Duck typing is a concept where the type or class of an object is determined by its behavior (methods and properties) rather than its inheritance from a specific class.
# The name comes from the phrase "If it looks like a duck and quacks like a duck, it must be a duck."

class PDFDocument:
    def process(self):
        return "Processing PDF"


class TextDocument:
    def process(self):
        return "Processing TXT"


def process_document(document):
    print(document.process())

# Example usage
pdf = PDFDocument()
txt = TextDocument()

process_document(pdf)  # Output: Processing PDF
process_document(txt)  # Output: Processing TXT

# Both classes can be passed to process_document() without inheriting from a common parent.