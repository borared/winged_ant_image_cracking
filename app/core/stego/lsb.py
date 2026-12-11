"""Least Significant Bit (LSB) steganography: 1 bit in each R, G, B channel value.

Uses NumPy vectorization so multi-megabyte files embed and extract in milliseconds.
"""
import numpy as np
from PIL import Image

from .. import payload as payload_codec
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
                f"Data needs {len(payload):,} bytes but this image can only hold {cap:,} bytes."
            )
        arr = np.array(img, dtype=np.uint8, copy=True)
        flat = arr.ravel()
        bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
        flat[: bits.size] = (flat[: bits.size] & np.uint8(0xFE)) | bits
        stego = Image.fromarray(arr, mode="RGB")
        if alpha is not None:
            stego.putalpha(alpha)  # transparency is kept as-is; only RGB carries data
        return stego

    def extract(self, img: Image.Image) -> bytes:
        img = self._rgb(img)
        flat = np.asarray(img, dtype=np.uint8).ravel()
        header_bits = payload_codec.HEADER_SIZE * 8
        if flat.size < header_bits:
            raise NoHiddenDataError()
        header = np.packbits(flat[:header_bits] & np.uint8(1)).tobytes()
        _, length = payload_codec.parse_header(header)
        total_bits = (payload_codec.HEADER_SIZE + length) * 8
        if total_bits > flat.size:
            raise NoHiddenDataError()
        return np.packbits(flat[:total_bits] & np.uint8(1)).tobytes()
