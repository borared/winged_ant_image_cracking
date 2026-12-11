"""Abstract interface every steganography engine must implement."""
from abc import ABC, abstractmethod

from PIL import Image


class StegoEngine(ABC):
    #: unique registry name, e.g. "lsb"
    name: str = ""
    #: human readable label for the UI
    label: str = ""

    @abstractmethod
    def capacity(self, img: Image.Image) -> int:
        """Return the maximum number of payload bytes (including header) the image can hold."""

    @abstractmethod
    def embed(self, img: Image.Image, payload: bytes) -> Image.Image:
        """Return a new image with ``payload`` hidden inside."""

    @abstractmethod
    def extract(self, img: Image.Image) -> bytes:
        """Return the full payload (header + data) hidden inside ``img``."""
