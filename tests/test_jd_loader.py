import io

import pytest
from docx import Document
from pypdf import PdfWriter

from src import config
from src.jd_loader import load_jd_file
from src.security import ValidationError


def make_docx(text: str) -> bytes:
    document = Document()
    document.add_paragraph(text)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def make_blank_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_txt_utf8():
    assert load_jd_file("jd.txt", "Python developer – remote".encode()) == "Python developer – remote"


def test_txt_cp1252_fallback():
    assert "café" in load_jd_file("jd.TXT", "café role".encode("cp1252"))


def test_docx():
    assert "Senior Data Scientist" in load_jd_file("jd.docx", make_docx("Senior Data Scientist"))


def test_pdf_without_text_rejected():
    with pytest.raises(ValidationError, match="No text"):
        load_jd_file("jd.pdf", make_blank_pdf())


@pytest.mark.parametrize("name", ["jd.exe", "jd", "jd.doc", "jd.png"])
def test_unsupported_type(name):
    with pytest.raises(ValidationError, match="Unsupported"):
        load_jd_file(name, b"data")


def test_empty_file():
    with pytest.raises(ValidationError, match="empty"):
        load_jd_file("jd.txt", b"")


def test_too_large():
    with pytest.raises(ValidationError, match="too large"):
        load_jd_file("jd.txt", b"a" * (config.MAX_UPLOAD_BYTES + 1))


def test_renamed_file_rejected():
    with pytest.raises(ValidationError, match="does not match"):
        load_jd_file("jd.pdf", b"just text pretending to be a pdf")


def test_corrupt_docx():
    with pytest.raises(ValidationError, match="could not be read"):
        load_jd_file("jd.docx", b"PK\x03\x04 broken zip")
