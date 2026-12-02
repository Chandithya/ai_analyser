"""Module 1 + 2 (part 1): validate uploads and extract raw text.

Works with a file path OR a file-like object (e.g. Streamlit UploadedFile).
Nothing is written to disk, so resumes are never stored.
"""
import io
from pypdf import PdfReader
from docx import Document

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE_MB = 5


class ResumeParseError(Exception):
    """Raised when a resume cannot be validated or read."""


def _extension(filename: str) -> str:
    return "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_file(filename: str, size_bytes: int) -> None:
    ext = _extension(filename)
    if ext not in ALLOWED_EXTENSIONS:
        raise ResumeParseError("Unsupported file type. Please upload a PDF or DOCX file.")
    if size_bytes > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise ResumeParseError(f"File too large. Maximum size is {MAX_FILE_SIZE_MB} MB.")
    if size_bytes == 0:
        raise ResumeParseError("The uploaded file is empty.")


def extract_text_from_pdf(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:           # every page
        pages.append(page.extract_text() or "")
    return "\n".join(pages)


def extract_text_from_docx(data: bytes) -> str:
    doc = Document(io.BytesIO(data))
    parts = [p.text for p in doc.paragraphs]        # every paragraph
    for table in doc.tables:                        # resumes often use tables
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


def parse_resume(source, filename: str = None) -> str:
    """Return raw text from a PDF/DOCX path or uploaded file object."""
    if isinstance(source, str):
        filename = filename or source
        with open(source, "rb") as f:
            data = f.read()
    else:
        filename = filename or getattr(source, "name", "")
        data = source.getvalue() if hasattr(source, "getvalue") else source.read()

    validate_file(filename, len(data))
    try:
        if _extension(filename) == ".pdf":
            text = extract_text_from_pdf(data)
        else:
            text = extract_text_from_docx(data)
    except Exception as exc:
        raise ResumeParseError(f"Could not read the file: {exc}") from exc

    if len(text.strip()) < 30:
        raise ResumeParseError(
            "Very little text was found. The file may be a scanned image - "
            "please upload a text-based PDF or DOCX."
        )
    return text
