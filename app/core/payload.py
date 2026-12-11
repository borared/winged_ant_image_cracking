"""Self-describing payload format stored inside the image.

    | MAGIC "C3301" (5B) | VERSION (1B) | CIPHER_ID (1B) | LENGTH uint32 BE (4B) | DATA (N bytes) |

VERSION 1: DATA is raw UTF-8 text (legacy / backward compatible).
VERSION 2: DATA is an encrypted/plain Content Envelope (text or file + metadata + SHA-256).
"""
import struct

from .exceptions import CorruptedPayloadError, NoHiddenDataError

MAGIC = b"WGANT"
LEGACY_MAGICS = {b"WGANT", b"C3301"}
VERSION = 2
SUPPORTED_VERSIONS = {1, 2}
_HEADER = struct.Struct(">5sBBI")
HEADER_SIZE = _HEADER.size  # 11 bytes


def pack(data: bytes, cipher_id: int, version: int = VERSION) -> bytes:
    """Prefix ``data`` with the header."""
    return _HEADER.pack(MAGIC, version, cipher_id, len(data)) + data


def parse_header_v(header: bytes) -> tuple[int, int, int]:
    """Validate a header and return ``(version, cipher_id, data_length)``."""
    if len(header) < HEADER_SIZE:
        raise NoHiddenDataError()
    magic, version, cipher_id, length = _HEADER.unpack(header[:HEADER_SIZE])
    if magic not in LEGACY_MAGICS:
        raise NoHiddenDataError()
    if version not in SUPPORTED_VERSIONS:
        raise CorruptedPayloadError(f"Unsupported payload version {version}.")
    return version, cipher_id, length


def parse_header(header: bytes) -> tuple[int, int]:
    """Validate a header and return ``(cipher_id, data_length)``."""
    _, cipher_id, length = parse_header_v(header)
    return cipher_id, length


def unpack_v(raw: bytes) -> tuple[int, int, bytes]:
    """Parse a full payload and return ``(version, cipher_id, data)``."""
    version, cipher_id, length = parse_header_v(raw)
    data = raw[HEADER_SIZE : HEADER_SIZE + length]
    if len(data) != length:
        raise CorruptedPayloadError()
    return version, cipher_id, data


def unpack(raw: bytes) -> tuple[int, bytes]:
    """Parse a full payload and return ``(cipher_id, data)``."""
    _, cipher_id, data = unpack_v(raw)
    return cipher_id, data
