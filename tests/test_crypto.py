import pytest

from app.core.crypto import get_cipher_by_id, get_cipher_by_name, list_ciphers
from app.core.crypto.caesar import caesar_shift
from app.core.exceptions import InvalidPasswordError, UnknownAlgorithmError, ValidationError


def test_aes_roundtrip():
    c = get_cipher_by_name("aes-gcm", iterations=1000)
    ct = c.encrypt(b"top secret", "pw")
    assert b"top secret" not in ct
    # decrypt works without passing iterations (stored inside ciphertext)
    assert get_cipher_by_id(1).decrypt(ct, "pw") == b"top secret"


def test_aes_wrong_password():
    c = get_cipher_by_name("aes-gcm", iterations=1000)
    ct = c.encrypt(b"data", "right")
    with pytest.raises(InvalidPasswordError):
        c.decrypt(ct, "wrong")


def test_aes_requires_password():
    with pytest.raises(ValidationError):
        get_cipher_by_name("aes-gcm").encrypt(b"x", "")


def test_caesar_known_vector():
    assert caesar_shift("HELLO", 3) == "KHOOR"
    c = get_cipher_by_name("caesar")
    assert c.encrypt(b"Hello, World!", "3") == b"Khoor, Zruog!"
    assert c.decrypt(b"Khoor, Zruog!", "3") == b"Hello, World!"


def test_caesar_bad_key():
    with pytest.raises(ValidationError):
        get_cipher_by_name("caesar").encrypt(b"x", "abc")


def test_none_passthrough():
    assert get_cipher_by_name("none").encrypt(b"abc", None) == b"abc"


def test_unknown():
    with pytest.raises(UnknownAlgorithmError):
        get_cipher_by_name("rot13")


def test_list_order():
    assert [c["name"] for c in list_ciphers()] == ["aes-gcm", "caesar", "none"]
