"""Abstract interface every cipher provider must implement."""
from abc import ABC, abstractmethod


class Cipher(ABC):
    #: unique numeric id stored in the payload header (0-255)
    id: int = -1
    #: unique registry name, e.g. "aes-gcm"
    name: str = ""
    #: human readable label for the UI
    label: str = ""
    requires_password: bool = True
    supports_binary: bool = True

    def __init__(self, **options):
        self.options = options

    @abstractmethod
    def encrypt(self, data: bytes, password: str | None) -> bytes:
        ...

    @abstractmethod
    def decrypt(self, data: bytes, password: str | None) -> bytes:
        ...
