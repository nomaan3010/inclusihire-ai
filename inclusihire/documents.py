"""Safe, bounded extraction from supported job-description formats."""
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader
from docx import Document

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_TEXT_CHARS = 40_000
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}


class DocumentError(ValueError):
    """Raised when a document cannot be safely or meaningfully extracted."""


def extract_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower().lstrip(".")
    if extension not in ALLOWED_EXTENSIONS:
        raise DocumentError("Please upload a PDF, DOCX or TXT file.")
    if not content:
        raise DocumentError("The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise DocumentError("The file is larger than the 10 MB upload limit.")
    try:
        if extension == "txt":
            text = content.decode("utf-8-sig")
        elif extension == "pdf":
            reader = PdfReader(BytesIO(content))
            if reader.is_encrypted:
                raise DocumentError("Password-protected PDFs are not supported. Please upload an unlocked copy.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            doc = Document(BytesIO(content))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    paragraphs.append(" | ".join(cell.text.strip() for cell in row.cells))
            text = "\n".join(paragraphs)
    except DocumentError:
        raise
    except Exception as exc:
        raise DocumentError("We could not read this file. Try exporting it again or paste the job description as text.") from exc
    text = text.replace("\x00", "").strip()
    if not text:
        raise DocumentError("No readable text was found. This may be a scanned PDF; use a text-based PDF or paste its contents.")
    if len(text) > MAX_TEXT_CHARS:
        raise DocumentError(f"The extracted text exceeds {MAX_TEXT_CHARS:,} characters. Please shorten the job description.")
    return text
