from io import BytesIO
import pytest
from docx import Document
from reportlab.pdfgen import canvas
from inclusihire.documents import extract_text, DocumentError


def test_extract_txt():
    assert extract_text("role.txt", b"People Operations Associate") == "People Operations Associate"


def test_reject_unsupported_extension():
    with pytest.raises(DocumentError):
        extract_text("role.exe", b"hello")


def test_reject_empty_upload():
    with pytest.raises(DocumentError):
        extract_text("role.txt", b"")


def test_extract_docx():
    stream = BytesIO()
    doc = Document()
    doc.add_paragraph("People Operations Associate")
    doc.save(stream)
    assert "People Operations Associate" in extract_text("role.docx", stream.getvalue())


def test_extract_pdf():
    stream = BytesIO()
    pdf = canvas.Canvas(stream)
    pdf.drawString(72, 720, "People Operations Associate")
    pdf.save()
    assert "People Operations Associate" in extract_text("role.pdf", stream.getvalue())


def test_reject_large_file():
    with pytest.raises(DocumentError):
        extract_text("role.txt", b"a" * (10 * 1024 * 1024 + 1))
