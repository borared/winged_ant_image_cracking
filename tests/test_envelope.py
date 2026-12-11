import pytest

from app.core.content.envelope import KIND_FILE, KIND_TEXT, pack_envelope, unpack_envelope
from app.core.exceptions import FileTooLargeError, IntegrityError


def test_envelope_roundtrip_and_compression():
    text = ("Cicada 3301 " * 200).encode("utf-8")
    raw = pack_envelope(text, kind=KIND_TEXT, mime="text/plain")
    assert len(raw) < len(text)  # zlib compressed it
    env = unpack_envelope(raw)
    assert env.kind == KIND_TEXT
    assert env.data == text
    assert env.compressed is True
    assert len(env.sha256) == 64


def test_envelope_file_metadata():
    pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n"
    raw = pack_envelope(pdf, kind=KIND_FILE, filename="secret.pdf", mime="application/pdf")
    env = unpack_envelope(raw)
    assert env.filename == "secret.pdf"
    assert env.mime == "application/pdf"
    assert env.data == pdf


def test_envelope_integrity_mismatch():
    raw = bytearray(pack_envelope(b"hello world", kind=KIND_TEXT, compress=False))
    raw[-1] ^= 0xFF
    with pytest.raises(IntegrityError):
        unpack_envelope(bytes(raw))


def test_envelope_decompression_limit():
    big = b"A" * 50_000
    raw = pack_envelope(big, kind=KIND_FILE, filename="big.txt", mime="text/plain")
    with pytest.raises(FileTooLargeError):
        unpack_envelope(raw, max_size=1000)
