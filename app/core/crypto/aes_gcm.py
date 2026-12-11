"""AES-256-GCM authenticated encryption with a PBKDF2-derived key.

Output layout:  salt (16B) | iterations uint32 BE (4B) | nonce (12B) | ciphertext + tag (16B)
Storing the iteration count keeps old images decryptable if the config changes.
"""
import os
import struct

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from ..exceptions import InvalidPasswordError, ValidationError
from . import register_cipher
from .base import Cipher

SALT_SIZE = 16
NONCE_SIZE = 12
_ITER = struct.Struct(">I")
DEFAULT_ITERATIONS = 200_000


def _derive_key(password: str, salt: bytes, iterations: int) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations)
    return kdf.derive(password.encode("utf-8"))


@register_cipher
class AESGCMCipher(Cipher):
    id = 1
    name = "aes-gcm"
    label = "AES-256-GCM (strong)"
    requires_password = True

    def encrypt(self, data: bytes, password: str | None) -> bytes:
        if not password:
            raise ValidationError("A password is required for AES encryption.")
        iterations = int(self.options.get("iterations", DEFAULT_ITERATIONS))
        salt = os.urandom(SALT_SIZE)
        nonce = os.urandom(NONCE_SIZE)
        key = _derive_key(password, salt, iterations)
        return salt + _ITER.pack(iterations) + nonce + AESGCM(key).encrypt(nonce, data, None)

    def decrypt(self, data: bytes, password: str | None) -> bytes:
        if not password:
            raise InvalidPasswordError("This message is encrypted. Please enter the password.")
        min_len = SALT_SIZE + _ITER.size + NONCE_SIZE + 16
        if len(data) < min_len:
            raise InvalidPasswordError()
        salt = data[:SALT_SIZE]
        (iterations,) = _ITER.unpack(data[SALT_SIZE:SALT_SIZE + _ITER.size])
        offset = SALT_SIZE + _ITER.size
        nonce = data[offset:offset + NONCE_SIZE]
        ciphertext = data[offset + NONCE_SIZE:]
        key = _derive_key(password, salt, iterations)
        try:
            return AESGCM(key).decrypt(nonce, ciphertext, None)
        except InvalidTag:
            raise InvalidPasswordError() from None
