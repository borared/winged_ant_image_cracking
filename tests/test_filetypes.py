import io
import zipfile

import pytest

from app.core.exceptions import UnsupportedFileTypeError, ValidationError
from app.core.filetypes import sanitize_filename, validate_file


def _make_zip(member: str, body: bytes = b"<xml/>") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(member, body)
    return buf.getvalue()


def test_valid_pdf():
    name, spec = validate_file("mission.pdf", b"%PDF-1.7\nhello")
    assert name == "mission.pdf" and spec.mime == "application/pdf"


def test_valid_docx():
    name, spec = validate_file("report.docx", _make_zip("word/document.xml"))
    assert name == "report.docx" and spec.ext == ".docx"


def test_valid_xlsx():
    name, spec = validate_file("budget.xlsx", _make_zip("xl/workbook.xml"))
    assert name == "budget.xlsx" and spec.ext == ".xlsx"


def test_valid_txt():
    name, spec = validate_file("notes.txt", "Hello 3301".encode("utf-8"))
    assert name == "notes.txt" and spec.mime == "text/plain"


def test_reject_exe():
    with pytest.raises(UnsupportedFileTypeError):
        validate_file("virus.exe", b"MZ\x90\x00")


def test_reject_fake_pdf():
    with pytest.raises(UnsupportedFileTypeError):
        validate_file("fake.pdf", b"MZ\x90\x00not a pdf")


def test_reject_binary_as_txt():
    with pytest.raises(UnsupportedFileTypeError):
        validate_file("bad.txt", b"hello\x00world")


def test_sanitize_path_traversal():
    assert sanitize_filename("../../etc/evil.pdf") == "evil.pdf"
    assert sanitize_filename("..\\..\\windows\\secret.txt") == "secret.txt"


def test_empty_file_rejected():
    with pytest.raises(ValidationError):
        validate_file("empty.txt", b"")
