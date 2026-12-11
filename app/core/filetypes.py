"""File-type allowlist and magic-byte validation.

Add a new allowed file type by adding one FileTypeSpec entry to _TYPES.
"""
import io
import os
import zipfile
from dataclasses import dataclass
from typing import Callable

from werkzeug.utils import secure_filename

from .exceptions import UnsupportedFileTypeError, ValidationError


@dataclass(frozen=True)
class FileTypeSpec:
    ext: str
    mime: str
    label: str
    validator: Callable[[bytes], bool]


def _is_pdf(data: bytes) -> bool:
    return data.startswith(b"%PDF-")


def _is_zip_with_member(data: bytes, member: str) -> bool:
    if not data.startswith(b"PK\x03\x04"):
        return False
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            return member in zf.namelist()
    except zipfile.BadZipFile:
        return False


def _is_docx(data: bytes) -> bool:
    return _is_zip_with_member(data, "word/document.xml")


def _is_xlsx(data: bytes) -> bool:
    return _is_zip_with_member(data, "xl/workbook.xml")


def _is_txt(data: bytes) -> bool:
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


_TYPES: dict[str, FileTypeSpec] = {
    ".pdf": FileTypeSpec(".pdf", "application/pdf", "PDF Document", _is_pdf),
    ".docx": FileTypeSpec(
        ".docx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "Word Document",
        _is_docx,
    ),
    ".xlsx": FileTypeSpec(
        ".xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "Excel Spreadsheet",
        _is_xlsx,
    ),
    ".txt": FileTypeSpec(".txt", "text/plain", "Text File", _is_txt),
}


def sanitize_filename(filename: str) -> str:
    """Clean a filename against path traversal and enforce length limits."""
    if not filename:
        raise ValidationError("Filename is required.")
    # Strip any directory components (both / and \) before secure_filename.
    base = filename.replace("\\", "/").split("/")[-1]
    clean = secure_filename(base)
    if not clean:
        raise ValidationError("Invalid filename.")
    if len(clean) > 255:
        root, ext = os.path.splitext(clean)
        clean = root[: 255 - len(ext)] + ext
    return clean


def validate_file(filename: str, data: bytes) -> tuple[str, FileTypeSpec]:
    """Validate filename extension and magic bytes. Returns (clean_filename, spec)."""
    clean = sanitize_filename(filename)
    _, ext = os.path.splitext(clean.lower())
    spec = _TYPES.get(ext)
    if spec is None:
        allowed = ", ".join(sorted(_TYPES))
        raise UnsupportedFileTypeError(f"Unsupported file type '{ext or 'none'}'. Allowed: {allowed}.")
    if not data:
        raise ValidationError("The file is empty.")
    if not spec.validator(data):
        raise UnsupportedFileTypeError(f"File content does not match a valid {spec.label} ({spec.ext}).")
    return clean, spec


def list_file_types() -> list[dict]:
    return [{"ext": t.ext, "mime": t.mime, "label": t.label} for t in _TYPES.values()]
