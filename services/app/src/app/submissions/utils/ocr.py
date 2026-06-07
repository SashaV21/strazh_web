import io

import pytesseract
from PIL import Image
from PyPDF2 import PdfReader


def extract_text_from_image(image_bytes: bytes) -> str:
    try:
        image = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(image, lang="rus+eng")
        return text.strip()
    except Exception:
        return ""


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        parts: list[str] = []
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                parts.append(extracted)
        return "\n".join(parts).strip()
    except Exception:
        return ""


def extract_text_from_docx(docx_bytes: bytes) -> str:
    try:
        from docx import Document

        doc = Document(io.BytesIO(docx_bytes))
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(parts).strip()
    except Exception:
        return ""


def detect_content_type(filename: str) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return "pdf"
    if lower.endswith(".docx"):
        return "docx"
    if lower.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff")):
        return "image"
    raise ValueError(f"Unsupported file type: {filename}")


def extract_text_from_bytes(content_type: str, file_bytes: bytes) -> str:
    if content_type == "pdf":
        return extract_text_from_pdf(file_bytes)
    if content_type == "docx":
        return extract_text_from_docx(file_bytes)
    if content_type == "image":
        return extract_text_from_image(file_bytes)
    return ""

