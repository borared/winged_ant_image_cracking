import pytest
from PIL import ImageChops

from app.core import payload
from app.core.exceptions import CapacityExceededError, NoHiddenDataError
from app.core.stego import get_engine
from tests.conftest import make_image


def test_roundtrip(image):
    engine = get_engine("lsb")
    raw = payload.pack("Secret ✓ 3301".encode(), 0)
    stego = engine.embed(image, raw)
    assert engine.extract(stego) == raw


def test_changes_are_at_most_one(image):
    stego = get_engine("lsb").embed(image, payload.pack(b"x" * 500, 0))
    diff = ImageChops.difference(image, stego)
    assert max(hi for _, hi in diff.getextrema()) <= 1


def test_capacity_exceeded():
    small = make_image(10, 10)  # 300 bits = 37 bytes
    with pytest.raises(CapacityExceededError):
        get_engine("lsb").embed(small, payload.pack(b"x" * 100, 0))


def test_clean_image_has_no_data(image):
    with pytest.raises(NoHiddenDataError):
        get_engine("lsb").extract(image)
