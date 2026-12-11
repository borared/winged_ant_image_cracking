"""High-level hide / reveal / capacity / x-ray operations (text and files)."""
from dataclasses import dataclass

from PIL import Image

from ..core import payload as payload_codec
from ..core.analysis import diff_heatmap, lsb_plane
from ..core.content import get_handler_by_kind, get_handler_by_name
from ..core.content.envelope import DEFAULT_MAX_DECOMPRESSED, unpack_envelope
from ..core.content.file import FileContent
from ..core.content.text import TextContent
from ..core.crypto import get_cipher_by_id, get_cipher_by_name
from ..core.exceptions import CorruptedPayloadError, ValidationError
from ..core.stego import get_engine


@dataclass
class RevealResult:
    cipher: str
    content: TextContent | FileContent

    @property
    def kind(self) -> str:
        return self.content.kind

    @property
    def message(self) -> str:
        if isinstance(self.content, TextContent):
            return self.content.message
        raise AttributeError("RevealResult holds a file, not text.")


class StegoService:
    def __init__(
        self,
        engine_name: str = "lsb",
        kdf_iterations: int = 200_000,
        max_file_bytes: int = DEFAULT_MAX_DECOMPRESSED,
    ):
        self.engine = get_engine(engine_name)
        self.kdf_iterations = kdf_iterations
        self.max_file_bytes = max_file_bytes

    # ---------- capacity ----------
    def capacity(self, img: Image.Image) -> dict:
        total = self.engine.capacity(img)
        w, h = img.size
        return {
            "engine": self.engine.name,
            "width": w,
            "height": h,
            "max_bytes": max(total - payload_codec.HEADER_SIZE, 0),
            # AES adds salt(16)+iter(4)+nonce(12)+tag(16) = 48 bytes; envelope adds ~50-100 bytes
            "aes_overhead": 48,
            "envelope_overhead": 80,
        }

    # ---------- hide text ----------
    def hide(self, img: Image.Image, message: str, cipher_name: str, password: str | None) -> Image.Image:
        cipher = get_cipher_by_name(cipher_name, iterations=self.kdf_iterations)
        if cipher.requires_password and not password:
            raise ValidationError(f"A password/key is required for {cipher.label}.")

        if not cipher.supports_binary:
            # Text-only cipher (e.g. Caesar): use v1 raw-text payload format.
            if not message:
                raise ValidationError("The secret message cannot be empty.")
            encrypted = cipher.encrypt(message.encode("utf-8"), password)
            return self.engine.embed(img, payload_codec.pack(encrypted, cipher.id, version=1))

        envelope = get_handler_by_name("text").pack(message=message)
        encrypted = cipher.encrypt(envelope, password)
        return self.engine.embed(img, payload_codec.pack(encrypted, cipher.id, version=2))

    # ---------- hide file ----------
    def hide_file(
        self,
        img: Image.Image,
        filename: str,
        file_bytes: bytes,
        cipher_name: str,
        password: str | None,
    ) -> Image.Image:
        cipher = get_cipher_by_name(cipher_name, iterations=self.kdf_iterations)
        if not cipher.supports_binary:
            raise ValidationError(f"{cipher.label} only supports text messages, not files. Use AES-256-GCM or None.")
        if cipher.requires_password and not password:
            raise ValidationError(f"A password/key is required for {cipher.label}.")

        envelope = get_handler_by_name("file").pack(
            filename=filename, data=file_bytes, max_bytes=self.max_file_bytes
        )
        encrypted = cipher.encrypt(envelope, password)
        return self.engine.embed(img, payload_codec.pack(encrypted, cipher.id, version=2))

    # ---------- reveal (auto-detects v1 text, v2 text, or v2 file) ----------
    def reveal(self, img: Image.Image, password: str | None) -> RevealResult:
        version, cipher_id, data = payload_codec.unpack_v(self.engine.extract(img))
        cipher = get_cipher_by_id(cipher_id)
        plaintext = cipher.decrypt(data, password)

        if version == 1:
            try:
                message = plaintext.decode("utf-8")
            except UnicodeDecodeError:
                raise CorruptedPayloadError() from None
            return RevealResult(cipher=cipher.name, content=TextContent(message=message))

        env = unpack_envelope(plaintext, max_size=self.max_file_bytes)
        content = get_handler_by_kind(env.kind).unpack(env)
        return RevealResult(cipher=cipher.name, content=content)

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
