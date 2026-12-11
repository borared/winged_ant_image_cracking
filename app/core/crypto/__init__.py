"""Cipher provider registry (lookup by name for encoding, by id for decoding)."""
from ..exceptions import UnknownAlgorithmError
from .base import Cipher

_BY_NAME: dict[str, type[Cipher]] = {}
_BY_ID: dict[int, type[Cipher]] = {}


def register_cipher(cls: type[Cipher]) -> type[Cipher]:
    if cls.id in _BY_ID:
        raise RuntimeError(f"Duplicate cipher id {cls.id}")
    _BY_NAME[cls.name] = cls
    _BY_ID[cls.id] = cls
    return cls


def get_cipher_by_name(name: str, **options) -> Cipher:
    try:
        return _BY_NAME[name](**options)
    except KeyError:
        raise UnknownAlgorithmError(f"Unknown cipher '{name}'.") from None


def get_cipher_by_id(cipher_id: int, **options) -> Cipher:
    try:
        return _BY_ID[cipher_id](**options)
    except KeyError:
        raise UnknownAlgorithmError(f"Unknown cipher id {cipher_id}.") from None


def list_ciphers() -> list[dict]:
    return [
        {
            "name": c.name,
            "label": c.label,
            "requires_password": c.requires_password,
            "supports_binary": c.supports_binary,
        }
        for c in sorted(_BY_ID.values(), key=lambda c: (c.id == 0, c.id))  # strongest first, "none" last
    ]


from . import aes_gcm, caesar, none  # noqa: E402,F401  (register built-in ciphers)
