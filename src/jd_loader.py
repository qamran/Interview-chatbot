"""Extract job-description text from uploaded .txt, .pdf and .docx files."""

import io

from src import config
from src.security import ValidationError

# Expected leading bytes, so a renamed file of another type is rejected.
_MAGIC = {"pdf": b"%PDF", "docx": b"PK\x03\x04"}


def _extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def _read_txt(data: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValidationError("The text file encoding is not supported. Save it as UTF-8.")


def _read_pdf(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted:
        raise ValidationError("The PDF is password-protected.")
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _read_docx(data: bytes) -> str:
    from docx import Document

    document = Document(io.BytesIO(data))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


_READERS = {"txt": _read_txt, "pdf": _read_pdf, "docx": _read_docx}


def load_jd_file(filename: str, data: bytes) -> str:
    """Return the text of an uploaded JD file, or raise ValidationError."""
    extension = _extension(filename)
    if extension not in config.ALLOWED_UPLOAD_TYPES:
        allowed = ", ".join(f".{t}" for t in config.ALLOWED_UPLOAD_TYPES)
        raise ValidationError(f"Unsupported file type. Please upload {allowed}.")
    if not data:
        raise ValidationError("The uploaded file is empty.")
    if len(data) > config.MAX_UPLOAD_BYTES:
        limit_mb = config.MAX_UPLOAD_BYTES // (1024 * 1024)
        raise ValidationError(f"The file is too large (maximum {limit_mb} MB).")
    magic = _MAGIC.get(extension)
    if magic and not data.startswith(magic):
        raise ValidationError(f"The file content does not match the .{extension} extension.")

    try:
        text = _READERS[extension](data)
    except ValidationError:
        raise
    except Exception as exc:  # parsers raise many different error types on bad files
        raise ValidationError("The file could not be read. Try pasting the text instead.") from exc

    if not text.strip():
        raise ValidationError(
            "No text found in the file (it may be a scanned image). Try pasting the text instead."
        )
    return text
