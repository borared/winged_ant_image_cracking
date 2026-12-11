"""Plaintext passthrough (no encryption)."""
from . import register_cipher
from .base import Cipher


@register_cipher
class NoCipher(Cipher):
    id = 0
    name = "none"
    label = "None (plain text)"
    requires_password = False

    def encrypt(self, data: bytes, password: str | None) -> bytes:
        return data

    def decrypt(self, data: bytes, password: str | None) -> bytes:
        return data
