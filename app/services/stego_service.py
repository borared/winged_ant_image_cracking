"""High-level hide / reveal / capacity / x-ray operations."""
from dataclasses import dataclass

from PIL import Image

from ..core import payload as payload_codec
from ..core.analysis import diff_heatmap, lsb_plane
from ..core.crypto import get_cipher_by_id, get_cipher_by_name
from ..core.exceptions import CorruptedPayloadError, ValidationError
from ..core.stego import get_engine

MAX_MESSAGE_CHARS = 100_000


@dataclass
class RevealResult:
    message: str
    cipher: str


class StegoService:
    def __init__(self, engine_name: str = "lsb", kdf_iterations: int = 200_000):
        self.engine = get_engine(engine_name)
        self.kdf_iterations = kdf_iterations

    # ---------- capacity ----------
    def capacity(self, img: Image.Image) -> dict:
        total = self.engine.capacity(img)
        w, h = img.size
        return {
            "engine": self.engine.name,
            "width": w,
            "height": h,
            "max_bytes": max(total - payload_codec.HEADER_SIZE, 0),
            # AES adds salt(16)+iter(4)+nonce(12)+tag(16) = 48 bytes overhead
            "aes_overhead": 48,
        }

    # ---------- hide ----------
    def hide(self, img: Image.Image, message: str, cipher_name: str, password: str | None) -> Image.Image:
        if not message:
            raise ValidationError("The secret message cannot be empty.")
        if len(message) > MAX_MESSAGE_CHARS:
            raise ValidationError(f"Message is too long (max {MAX_MESSAGE_CHARS} characters).")
        cipher = get_cipher_by_name(cipher_name, iterations=self.kdf_iterations)
        if cipher.requires_password and not password:
            raise ValidationError(f"A password/key is required for {cipher.label}.")
        data = cipher.encrypt(message.encode("utf-8"), password)
        return self.engine.embed(img, payload_codec.pack(data, cipher.id))

    # ---------- reveal ----------
    def reveal(self, img: Image.Image, password: str | None) -> RevealResult:
        cipher_id, data = payload_codec.unpack(self.engine.extract(img))
        cipher = get_cipher_by_id(cipher_id)
        plaintext = cipher.decrypt(data, password)
        try:
            message = plaintext.decode("utf-8")
        except UnicodeDecodeError:
            raise CorruptedPayloadError() from None
        return RevealResult(message=message, cipher=cipher.name)

    # ---------- x-ray ----------
    @staticmethod
    def xray(stego: Image.Image, original: Image.Image | None = None) -> tuple[Image.Image, dict]:
        if original is None:
            return lsb_plane(stego), {"mode": "lsb-plane"}
        heatmap, changed = diff_heatmap(original, stego)
        total = stego.size[0] * stego.size[1]
        return heatmap, {
            "mode": "diff",
            "changed_pixels": changed,
            "total_pixels": total,
            "changed_percent": round(changed * 100 / total, 4) if total else 0,
        }
