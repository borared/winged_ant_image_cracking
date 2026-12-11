"""Text content handler (kind=0)."""
from dataclasses import dataclass

from ..exceptions import CorruptedPayloadError, ValidationError
from . import register_handler
from .base import ContentHandler
from .envelope import KIND_TEXT, Envelope, pack_envelope

MAX_MESSAGE_CHARS = 100_000


@dataclass(frozen=True)
class TextContent:
    message: str
    sha256: str = ""
    kind: str = "text"


@register_handler
class TextContentHandler(ContentHandler):
    kind = KIND_TEXT
    name = "text"

    def pack(self, message: str = "", compress: bool = True, **_) -> bytes:
        if not message:
            raise ValidationError("The secret message cannot be empty.")
        if len(message) > MAX_MESSAGE_CHARS:
            raise ValidationError(f"Message is too long (max {MAX_MESSAGE_CHARS} characters).")
        return pack_envelope(message.encode("utf-8"), kind=self.kind, mime="text/plain", compress=compress)

    def unpack(self, env: Envelope) -> TextContent:
        try:
            text = env.data.decode("utf-8")
        except UnicodeDecodeError:
            raise CorruptedPayloadError() from None
        return TextContent(message=text, sha256=env.sha256)
