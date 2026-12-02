import re

import fitz  # PyMuPDF


class PDFParseError(Exception):
    pass


def extract_text_from_pdf(data: bytes) -> tuple[str, int]:
    """Return (clean_text, page_count) for the PDF bytes."""
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception as exc:  # fitz raises various error types for corrupt files
        raise PDFParseError("This file could not be read as a PDF.") from exc

    if doc.needs_pass:
        raise PDFParseError("This PDF is password-protected. Remove the password and upload it again.")

    pages = [page.get_text("text") for page in doc]
    page_count = len(pages)
    doc.close()

    text = "\n".join(pages)
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text, page_count
