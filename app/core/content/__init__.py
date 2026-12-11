"""Content handler registry (text, file, ...future)."""
from ..exceptions import CorruptedPayloadError
from .base import ContentHandler

_BY_KIND: dict[int, type[ContentHandler]] = {}
_BY_NAME: dict[str, type[ContentHandler]] = {}


def register_handler(cls: type[ContentHandler]) -> type[ContentHandler]:
    _BY_KIND[cls.kind] = cls
    _BY_NAME[cls.name] = cls
    return cls


def get_handler_by_kind(kind: int) -> ContentHandler:
    try:
        return _BY_KIND[kind]()
    except KeyError:
        raise CorruptedPayloadError(f"Unknown content kind {kind}.") from None


def get_handler_by_name(name: str) -> ContentHandler:
    try:
        return _BY_NAME[name]()
    except KeyError:
        raise CorruptedPayloadError(f"Unknown content handler '{name}'.") from None


from . import file, text  # noqa: E402,F401  (register built-in handlers)
