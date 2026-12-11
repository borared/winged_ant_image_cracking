"""Steganography engine registry.

Add a new engine by creating a module with a ``StegoEngine`` subclass decorated
with ``@register_engine`` and importing it at the bottom of this file.
"""
from ..exceptions import UnknownAlgorithmError
from .base import StegoEngine

_ENGINES: dict[str, type[StegoEngine]] = {}


def register_engine(cls: type[StegoEngine]) -> type[StegoEngine]:
    _ENGINES[cls.name] = cls
    return cls


def get_engine(name: str = "lsb") -> StegoEngine:
    try:
        return _ENGINES[name]()
    except KeyError:
        raise UnknownAlgorithmError(f"Unknown stego engine '{name}'.") from None


def list_engines() -> list[dict]:
    return [{"name": c.name, "label": c.label} for c in _ENGINES.values()]


from . import lsb  # noqa: E402,F401  (register built-in engines)
