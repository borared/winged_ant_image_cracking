"""Classic Caesar cipher (A-Z / a-z only). Weak on purpose — great for puzzle mode."""
from ..exceptions import ValidationError
from . import register_cipher
from .base import Cipher


def _parse_shift(password: str | None) -> int:
    try:
        return int(str(password).strip()) % 26
    except (TypeError, ValueError):
        raise ValidationError("Caesar key must be a whole number (e.g. 3).") from None


def caesar_shift(text: str, shift: int) -> str:
    out = []
    for ch in text:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        else:
            out.append(ch)
    return "".join(out)


@register_cipher
class CaesarCipher(Cipher):
    id = 2
    name = "caesar"
    label = "Caesar (weak, puzzle mode)"
    requires_password = True
    supports_binary = False

    def encrypt(self, data: bytes, password: str | None) -> bytes:
        return caesar_shift(data.decode("utf-8"), _parse_shift(password)).encode("utf-8")

    def decrypt(self, data: bytes, password: str | None) -> bytes:
        return caesar_shift(data.decode("utf-8"), -_parse_shift(password)).encode("utf-8")
