from io import BytesIO

import fitz
from app.services.text_utils import clean_extracted_text, readable_text_ratio


def extract_pdf_text(file_bytes: bytes) -> tuple[str, int]:
    with fitz.open(stream=BytesIO(file_bytes), filetype="pdf") as document:
        pages = document.page_count
        text = "\n".join(clean_extracted_text(page.get_text("text")) for page in document)
    return text.strip(), pages


def extract_pdf_pages(file_bytes: bytes) -> list[tuple[int, str]]:
    with fitz.open(stream=BytesIO(file_bytes), filetype="pdf") as document:
        page_texts: list[tuple[int, str]] = []
        for index, page in enumerate(document, start=1):
            raw_text = page.get_text("text")
            text = clean_extracted_text(raw_text)
            if text and readable_text_ratio(raw_text) >= 0.2:
                page_texts.append((index, text))
    return page_texts
