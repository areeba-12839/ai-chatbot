import csv
import io
from pathlib import Path

from fastapi import UploadFile

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx", ".pptx", ".csv", ".md"}


def get_supported_extensions_display() -> str:
    return ", ".join(sorted(SUPPORTED_EXTENSIONS))


async def extract_text_from_file(file: UploadFile) -> str:
    """Extract text content from an uploaded file. Supports TXT, PDF, DOCX, PPTX, CSV, MD."""
    if not file.filename:
        raise ValueError("No filename provided.")

    ext = Path(file.filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Supported: {get_supported_extensions_display()}"
        )

    content = await file.read()

    extractors = {
        ".txt": _extract_txt,
        ".md": _extract_txt,
        ".pdf": _extract_pdf,
        ".docx": _extract_docx,
        ".pptx": _extract_pptx,
        ".csv": _extract_csv,
    }

    text = extractors[ext](content)

    if not text.strip():
        raise ValueError("The file appears to be empty or contains no extractable text.")

    return text


def _extract_txt(content: bytes) -> str:
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("latin-1")


def _extract_pdf(content: bytes) -> str:
    import pymupdf

    doc = pymupdf.open(stream=content, filetype="pdf")
    pages = []
    for page in doc:
        text = page.get_text()
        if text.strip():
            pages.append(text)
    doc.close()
    return "\n\n".join(pages)


def _extract_docx(content: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                paragraphs.append(row_text)

    return "\n\n".join(paragraphs)


def _extract_pptx(content: bytes) -> str:
    from pptx import Presentation

    prs = Presentation(io.BytesIO(content))
    slides_text = []

    for i, slide in enumerate(prs.slides, 1):
        slide_parts = [f"--- Slide {i} ---"]
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        slide_parts.append(text)
            if shape.has_table:
                for row in shape.table.rows:
                    row_text = " | ".join(
                        cell.text.strip() for cell in row.cells if cell.text.strip()
                    )
                    if row_text:
                        slide_parts.append(row_text)
        if len(slide_parts) > 1:
            slides_text.append("\n".join(slide_parts))

    return "\n\n".join(slides_text)


def _extract_csv(content: bytes) -> str:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    reader = csv.reader(io.StringIO(text))
    rows = []
    for row in reader:
        row_text = " | ".join(cell.strip() for cell in row if cell.strip())
        if row_text:
            rows.append(row_text)
    return "\n".join(rows)
