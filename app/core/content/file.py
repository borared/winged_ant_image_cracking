"""File content handler (kind=1): PDF, DOCX, XLSX, TXT."""
from dataclasses import dataclass

from ..exceptions import FileTooLargeError
from ..filetypes import validate_file
from . import register_handler
from .base import ContentHandler
from .envelope import DEFAULT_MAX_DECOMPRESSED, KIND_FILE, Envelope, pack_envelope


@dataclass(frozen=True)
class FileContent:
    filename: str
    mime: str
    data: bytes
    sha256: str
    kind: str = "file"


@register_handler
class FileContentHandler(ContentHandler):
    kind = KIND_FILE
    name = "file"

    def pack(self, filename: str = "", data: bytes = b"", max_bytes: int = DEFAULT_MAX_DECOMPRESSED, **_) -> bytes:
        if len(data) > max_bytes:
            mb = max_bytes // (1024 * 1024)
            raise FileTooLargeError(f"File exceeds the {mb} MB limit.")
        clean_name, spec = validate_file(filename, data)
        return pack_envelope(data, kind=self.kind, filename=clean_name, mime=spec.mime, compress=True)

    def unpack(self, env: Envelope) -> FileContent:
        clean_name, spec = validate_file(env.filename, env.data)
        return FileContent(
            filename=clean_name,
            mime=spec.mime,
            data=env.data,
            sha256=env.sha256,
        )
