"""Hide/reveal across input formats, output formats, transparency and animation."""
import io

import pytest
from PIL import Image

from tests.conftest import make_image

MESSAGE = "Formats are no obstacle"
PASSWORD = "3301"


def _encode(img: Image.Image, fmt: str, **kwargs) -> io.BytesIO:
    buf = io.BytesIO()
    img.save(buf, format=fmt, **kwargs)
    buf.seek(0)
    return buf


def _hide(client, buf, name, out_format=None):
    data = {"image": (buf, name), "message": MESSAGE, "cipher": "aes-gcm", "password": PASSWORD}
    if out_format:
        data["format"] = out_format
    return client.post("/api/v1/hide", data=data, content_type="multipart/form-data")


def _reveal(client, raw: bytes, name="s.png"):
    data = {"image": (io.BytesIO(raw), name), "password": PASSWORD}
    return client.post("/api/v1/reveal", data=data, content_type="multipart/form-data")


@pytest.mark.parametrize("fmt, kwargs", [
    ("PNG", {}),
    ("JPEG", {"quality": 90}),
    ("WEBP", {"quality": 80}),
    ("GIF", {}),
    ("BMP", {}),
    ("TIFF", {}),
    ("HEIF", {}),
])
def test_any_input_format_can_hide_and_reveal(client, fmt, kwargs):
    r = _hide(client, _encode(make_image(120, 90), fmt, **kwargs), f"cover.{fmt.lower()}")
    assert r.status_code == 200, r.get_json()
    assert _reveal(client, r.data).get_json()["message"] == MESSAGE


@pytest.mark.parametrize("out, mimetype, magic", [
    ("png", "image/png", b"\x89PNG"),
    ("webp", "image/webp", b"RIFF"),
    ("tiff", "image/tiff", b"II*\x00"),
    ("bmp", "image/bmp", b"BM"),
])
def test_every_output_format_reveals(client, out, mimetype, magic):
    r = _hide(client, _encode(make_image(), "PNG"), "cover.png", out_format=out)
    assert r.status_code == 200 and r.mimetype == mimetype and r.data.startswith(magic)
    assert f"wingedant_secret.{out}" in r.headers["Content-Disposition"]
    assert _reveal(client, r.data, f"s.{out}").get_json()["message"] == MESSAGE


def _transparent_image() -> tuple[Image.Image, Image.Image]:
    img = make_image(100, 100).convert("RGBA")
    alpha = Image.new("L", img.size, 255)
    alpha.paste(0, (0, 0, 50, 100))      # left half fully transparent
    alpha.paste(128, (50, 0, 100, 50))   # top-right half see-through
    img.putalpha(alpha)
    return img, alpha


@pytest.mark.parametrize("out", ["png", "webp", "tiff"])
def test_transparency_is_kept(client, out):
    img, alpha = _transparent_image()
    r = _hide(client, _encode(img, "PNG"), "cover.png", out_format=out)
    assert r.status_code == 200
    out_img = Image.open(io.BytesIO(r.data))
    assert out_img.mode == "RGBA"
    assert out_img.getchannel("A").tobytes() == alpha.tobytes()
    assert _reveal(client, r.data, f"s.{out}").get_json()["message"] == MESSAGE


def test_bmp_drops_transparency_with_warning(client):
    img, _ = _transparent_image()
    r = _hide(client, _encode(img, "PNG"), "cover.png", out_format="bmp")
    assert r.status_code == 200
    assert "transparency" in r.headers["X-WingedAnt-Meta"]
    assert _reveal(client, r.data, "s.bmp").get_json()["message"] == MESSAGE


def test_animated_gif_uses_first_frame_with_warning(client):
    frames = [make_image(80, 80, seed=s).convert("P") for s in (1, 2, 3)]
    buf = io.BytesIO()
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:], duration=100, loop=0)
    buf.seek(0)
    r = _hide(client, buf, "anim.gif")
    assert r.status_code == 200
    assert "first frame" in r.headers["X-WingedAnt-Meta"]
    assert _reveal(client, r.data).get_json()["message"] == MESSAGE


def test_reveal_from_jpeg_explains_why(client):
    r = _hide(client, _encode(make_image(), "PNG"), "cover.png")
    jpeg = _encode(Image.open(io.BytesIO(r.data)), "JPEG", quality=95).getvalue()
    body = _reveal(client, jpeg, "s.jpg").get_json()
    assert "lossy format" in body["error"]["message"]


def test_svg_upload_gets_clear_error(client):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>'
    r = _hide(client, io.BytesIO(svg), "logo.svg")
    assert r.status_code == 415 and "SVG" in r.get_json()["error"]["message"]


def test_unknown_output_format_rejected(client):
    r = _hide(client, _encode(make_image(), "PNG"), "cover.png", out_format="jpeg")
    assert r.status_code == 400
