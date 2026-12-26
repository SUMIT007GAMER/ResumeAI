
import fitz
from docx import Document
from io import BytesIO


def extract_text_from_pdf(file_content: bytes):
    text = ""

    pdf_document = fitz.open(
        stream=file_content,
        filetype="pdf"
    )

    for page in pdf_document:
        text += page.get_text() + "\n"

    pdf_document.close()

    return text.strip()


def extract_text_from_docx(file_content: bytes):
    document = Document(BytesIO(file_content))

    text = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)

    return "\n".join(text)


def extract_resume_text(filename: str, file_content: bytes):

    filename = filename.lower()

    if filename.endswith(".pdf"):
        return extract_text_from_pdf(file_content)

    elif filename.endswith(".docx"):
        return extract_text_from_docx(file_content)

    else:
        raise ValueError(
            "Only PDF and DOCX files are supported."
        )
