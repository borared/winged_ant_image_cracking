import pytest

from app.core import payload
from app.core.bits import bits_to_bytes, bytes_to_bits
from app.core.exceptions import CorruptedPayloadError, NoHiddenDataError


def test_bits_roundtrip():
    data = b"\x00\xffWingedAnt"
    assert bits_to_bytes(bytes_to_bits(data)) == data


def test_bits_msb_first():
    assert list(bytes_to_bits(b"\x80")) == [1, 0, 0, 0, 0, 0, 0, 0]


def test_pack_unpack():
    raw = payload.pack(b"hello", cipher_id=1)
    assert raw.startswith(b"WGANT")
    assert len(raw) == payload.HEADER_SIZE + 5
    assert payload.unpack(raw) == (1, b"hello")


def test_legacy_magic_still_readable():
    raw = b"C3301" + payload.pack(b"hello", cipher_id=1)[5:]
    assert payload.unpack(raw) == (1, b"hello")


def test_bad_magic():
    with pytest.raises(NoHiddenDataError):
        payload.unpack(b"XXXXX" + b"\x00" * 20)


def test_truncated():
    raw = payload.pack(b"hello world", 0)
    with pytest.raises(CorruptedPayloadError):
        payload.unpack(raw[:-3])
