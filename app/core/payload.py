"""Self-describing payload format stored inside the image.

    | MAGIC "WGANT" (5B) | VERSION (1B) | CIPHER_ID (1B) | LENGTH uint32 BE (4B) | DATA (N bytes) |

Images made before the rename carry the old magic "C3301"; they are still read.
"""
import struct

from .exceptions import CorruptedPayloadError, NoHiddenDataError

MAGIC = b"WGANT"
LEGACY_MAGICS = (b"C3301",)
VERSION = 1
_HEADER = struct.Struct(">5sBBI")
HEADER_SIZE = _HEADER.size  # 11 bytes


def pack(data: bytes, cipher_id: int) -> bytes:
    """Prefix ``data`` with the header."""
    return _HEADER.pack(MAGIC, VERSION, cipher_id, len(data)) + data


def parse_header(header: bytes) -> tuple[int, int]:
    """Validate a header and return ``(cipher_id, data_length)``."""
    if len(header) < HEADER_SIZE:
        raise NoHiddenDataError()
    magic, version, cipher_id, length = _HEADER.unpack(header[:HEADER_SIZE])
    if magic != MAGIC and magic not in LEGACY_MAGICS:
        raise NoHiddenDataError()
    if version != VERSION:
        raise CorruptedPayloadError(f"Unsupported payload version {version}.")
    return cipher_id, length


def unpack(raw: bytes) -> tuple[int, bytes]:
    """Parse a full payload and return ``(cipher_id, data)``."""
    cipher_id, length = parse_header(raw)
    data = raw[HEADER_SIZE:HEADER_SIZE + length]
    if len(data) != length:
        raise CorruptedPayloadError()
    return cipher_id, data
