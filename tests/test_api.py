import io
import json

from PIL import Image

from tests.conftest import make_image, to_bytes


def _hide(client, img, message="The winged ant flies at dawn", cipher="aes-gcm", password="3301"):
    data = {"image": (to_bytes(img), "cover.png"), "message": message, "cipher": cipher}
    if password is not None:
        data["password"] = password
    return client.post("/api/v1/hide", data=data, content_type="multipart/form-data")


def _reveal(client, png_bytes, password=None):
    data = {"image": (io.BytesIO(png_bytes), "s.png")}
    if password is not None:
        data["password"] = password
    return client.post("/api/v1/reveal", data=data, content_type="multipart/form-data")


def test_health(client):
    assert client.get("/api/v1/health").get_json() == {"status": "ok"}


def test_index_page(client):
    r = client.get("/")
    assert r.status_code == 200 and b"WINGED ANT" in r.data


def test_capacity(client, image):
    r = client.post("/api/v1/capacity", data={"image": (to_bytes(image), "a.png")})
    body = r.get_json()
    assert r.status_code == 200
    assert body["max_bytes"] == 200 * 200 * 3 // 8 - 11


def test_hide_reveal_aes(client, image):
    r = _hide(client, image)
    assert r.status_code == 200 and r.mimetype == "image/png"
    rv = _reveal(client, r.data, "3301")
    assert rv.get_json() == {"message": "The winged ant flies at dawn", "cipher": "aes-gcm"}


def test_wrong_password(client, image):
    r = _hide(client, image)
    rv = _reveal(client, r.data, "nope")
    assert rv.status_code == 401
    assert rv.get_json()["error"]["code"] == "INVALID_PASSWORD"


def test_caesar_and_none(client, image):
    for cipher, pw in [("caesar", "7"), ("none", None)]:
        r = _hide(client, image, cipher=cipher, password=pw)
        assert r.status_code == 200
        assert _reveal(client, r.data, pw).get_json()["cipher"] == cipher


def test_no_hidden_data(client, image):
    rv = _reveal(client, to_bytes(image).getvalue())
    assert rv.status_code == 422
    assert rv.get_json()["error"]["code"] == "NO_HIDDEN_DATA"


def test_jpeg_destroys_message(client, image):
    r = _hide(client, image, cipher="none", password=None)
    jpeg = to_bytes(Image.open(io.BytesIO(r.data)), "JPEG").getvalue()
    rv = _reveal(client, jpeg)
    assert rv.status_code in (401, 422)


def test_capacity_exceeded(client):
    r = _hide(client, make_image(10, 10), message="x" * 500, cipher="none", password=None)
    assert r.status_code == 413
    assert r.get_json()["error"]["code"] == "CAPACITY_EXCEEDED"


def test_invalid_image(client):
    r = client.post("/api/v1/capacity", data={"image": (io.BytesIO(b"not an image"), "x.png")})
    assert r.status_code == 415


def test_missing_message(client, image):
    r = _hide(client, image, message="")
    assert r.status_code == 400


def test_xray_lsb_and_diff(client, image):
    stego = _hide(client, image, cipher="none", password=None).data
    r = client.post("/api/v1/xray", data={"image": (io.BytesIO(stego), "s.png")})
    assert r.status_code == 200 and r.mimetype == "image/png"
    assert json.loads(r.headers["X-WingedAnt-Meta"])["mode"] == "lsb-plane"

    r = client.post("/api/v1/xray", data={
        "image": (io.BytesIO(stego), "s.png"),
        "original": (to_bytes(image), "o.png"),
    })
    meta = json.loads(r.headers["X-WingedAnt-Meta"])
    assert meta["mode"] == "diff" and 0 < meta["changed_pixels"] < meta["total_pixels"]
