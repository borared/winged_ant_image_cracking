"""Least Significant Bit (LSB) steganography: 1 bit in each R, G, B channel value."""
from PIL import Image

from .. import payload as payload_codec
from ..bits import bits_to_bytes, bytes_to_bits
from ..exceptions import CapacityExceededError, NoHiddenDataError
from . import register_engine
from .base import StegoEngine


@register_engine
class LSBEngine(StegoEngine):
    name = "lsb"
    label = "LSB (1 bit / RGB channel)"

    @staticmethod
    def _rgb(img: Image.Image) -> Image.Image:
        # RGBA -> RGB in Pillow drops alpha without blending, so colour values stay exact.
        return img if img.mode == "RGB" else img.convert("RGB")

    def capacity(self, img: Image.Image) -> int:
        w, h = img.size
        return (w * h * 3) // 8

    def embed(self, img: Image.Image, payload: bytes) -> Image.Image:
        alpha = img.getchannel("A") if img.mode == "RGBA" else None
        img = self._rgb(img)
        cap = self.capacity(img)
        if len(payload) > cap:
            raise CapacityExceededError(
                f"Message needs {len(payload)} bytes but the image can only hold {cap} bytes."
            )
        raw = bytearray(img.tobytes())
        for i, bit in enumerate(bytes_to_bits(payload)):
            raw[i] = (raw[i] & 0xFE) | bit
        stego = Image.frombytes("RGB", img.size, bytes(raw))
        if alpha is not None:
            stego.putalpha(alpha)  # transparency is kept as-is; only RGB carries data
        return stego

    def extract(self, img: Image.Image) -> bytes:
        img = self._rgb(img)
        raw = img.tobytes()
        header_bits = payload_codec.HEADER_SIZE * 8
        if len(raw) < header_bits:
            raise NoHiddenDataError()
        header = bits_to_bytes(b & 1 for b in raw[:header_bits])
        _, length = payload_codec.parse_header(header)
        total_bits = (payload_codec.HEADER_SIZE + length) * 8
        if total_bits > len(raw):
            raise NoHiddenDataError()
        return bits_to_bytes(b & 1 for b in raw[:total_bits])
