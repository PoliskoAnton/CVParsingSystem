from docx import Document

def extract_text_from_docx(filepath: str) ->str:
    doc = Document(filepath)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text