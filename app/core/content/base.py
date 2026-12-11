"""Abstract interface for content handlers (text, file, ...future)."""
from abc import ABC, abstractmethod
from typing import Any

from .envelope import Envelope


class ContentHandler(ABC):
    kind: int = -1
    name: str = ""

    @abstractmethod
    def pack(self, **kwargs) -> bytes:
        ...

    @abstractmethod
    def unpack(self, env: Envelope) -> Any:
        ...
