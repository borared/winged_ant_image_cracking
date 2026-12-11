"""Content envelope codec (v2).

Layout (stored INSIDE the encryption layer so filename and mime stay secret):
  | KIND (1B) | FLAGS (1B) | NAME_LEN (2B) | NAME (utf-8) | MIME_LEN (1B) | MIME | SHA256 (32B) | DATA |

KIND:  0 = text, 1 = file
FLAGS: bit 0 = zlib-compressed
"""
import hashlib
import struct
import zlib
from dataclasses import dataclass

from ..exceptions import CorruptedPayloadError, FileTooLargeError, IntegrityError

KIND_TEXT = 0
KIND_FILE = 1

FLAG_COMPRESSED = 0x01

_PREFIX = struct.Struct(">BBH")  # kind, flags, name_len
SHA256_SIZE = 32
DEFAULT_MAX_DECOMPRESSED = 5 * 1024 * 1024  # 5 MB


@dataclass(frozen=True)
class Envelope:
    kind: int
    data: bytes
    filename: str = ""
    mime: str = ""
    sha256: str = ""
    compressed: bool = False


def pack_envelope(
    data: bytes,
    kind: int,
    filename: str = "",
    mime: str = "",
    compress: bool = True,
) -> bytes:
    """Pack data and metadata into an envelope, compressing only if smaller."""
    digest = hashlib.sha256(data).digest()
    flags = 0
    body = data
    if compress and data:
        comp = zlib.compress(data, level=6)
        if len(comp) < len(data):
            body = comp
            flags |= FLAG_COMPRESSED

    name_bytes = filename.encode("utf-8")
    mime_bytes = mime.encode("utf-8")
    if len(name_bytes) > 65535 or len(mime_bytes) > 255:
        raise CorruptedPayloadError("Envelope metadata too long.")

    return (
        _PREFIX.pack(kind, flags, len(name_bytes))
        + name_bytes
        + bytes([len(mime_bytes)])
        + mime_bytes
        + digest
        + body
    )


def unpack_envelope(raw: bytes, max_size: int = DEFAULT_MAX_DECOMPRESSED) -> Envelope:
    """Parse an envelope, decompress with a hard size limit, and verify SHA-256."""
    if len(raw) < _PREFIX.size + 1 + SHA256_SIZE:
        raise CorruptedPayloadError()

    kind, flags, name_len = _PREFIX.unpack(raw[: _PREFIX.size])
    pos = _PREFIX.size

    if pos + name_len + 1 > len(raw):
        raise CorruptedPayloadError()
    try:
        filename = raw[pos : pos + name_len].decode("utf-8")
    except UnicodeDecodeError:
        raise CorruptedPayloadError() from None
    pos += name_len

    mime_len = raw[pos]
    pos += 1
    if pos + mime_len + SHA256_SIZE > len(raw):
        raise CorruptedPayloadError()
    try:
        mime = raw[pos : pos + mime_len].decode("utf-8")
    except UnicodeDecodeError:
        raise CorruptedPayloadError() from None
    pos += mime_len

    expected_digest = raw[pos : pos + SHA256_SIZE]
    body = raw[pos + SHA256_SIZE :]

    compressed = bool(flags & FLAG_COMPRESSED)
    if compressed:
        try:
            decomp = zlib.decompressobj()
            data = decomp.decompress(body, max_size + 1)
            if len(data) > max_size or decomp.unconsumed_tail:
                raise FileTooLargeError("Decompressed file exceeds maximum allowed size.")
            data += decomp.flush()
            if len(data) > max_size:
                raise FileTooLargeError("Decompressed file exceeds maximum allowed size.")
        except zlib.error:
            raise CorruptedPayloadError("Failed to decompress hidden data.") from None
    else:
        data = body

    actual_digest = hashlib.sha256(data).digest()
    if actual_digest != expected_digest:
        raise IntegrityError()

    return Envelope(
        kind=kind,
        data=data,
        filename=filename,
        mime=mime,
        sha256=actual_digest.hex(),
        compressed=compressed,
    )
