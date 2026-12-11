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
    body = rv.get_json()
    assert body["message"] == "The winged ant flies at dawn"
    assert body["cipher"] == "aes-gcm"
    assert body["kind"] == "text"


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


def _make_docx_bytes() -> bytes:
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("word/document.xml", b"<w:document>Classified</w:document>")
    return buf.getvalue()


def _make_xlsx_bytes() -> bytes:
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("xl/workbook.xml", b"<workbook/>")
    return buf.getvalue()


def _hide_file(client, img, filename, content, cipher="aes-gcm", password="3301"):
    data = {
        "image": (to_bytes(img), "cover.png"),
        "file": (io.BytesIO(content), filename),
        "cipher": cipher,
    }
    if password is not None:
        data["password"] = password
    return client.post("/api/v1/hide", data=data, content_type="multipart/form-data")


def test_hide_reveal_all_file_types(client, image):
    samples = [
        ("mission.pdf", b"%PDF-1.7\n%secret pdf content\n%%EOF", "application/pdf"),
        ("plan.docx", _make_docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ("sheet.xlsx", _make_xlsx_bytes(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
        ("clue.txt", b"Follow the white rabbit.\n3301", "text/plain"),
    ]
    for fname, raw, mime in samples:
        r = _hide_file(client, image, fname, raw)
        assert r.status_code == 200 and r.mimetype == "image/png"
        rv = _reveal(client, r.data, "3301")
        assert rv.status_code == 200
        assert rv.data == raw
        meta = json.loads(rv.headers["X-WingedAnt-Meta"])
        assert meta["kind"] == "file"
        assert meta["filename"] == fname
        assert meta["mime"] == mime
        assert meta["size"] == len(raw)


def test_file_wrong_password(client, image):
    r = _hide_file(client, image, "clue.txt", b"secret text")
    rv = _reveal(client, r.data, "wrong")
    assert rv.status_code == 401
    assert rv.get_json()["error"]["code"] == "INVALID_PASSWORD"


def test_file_caesar_rejected(client, image):
    r = _hide_file(client, image, "clue.txt", b"secret", cipher="caesar", password="3")
    assert r.status_code == 400
    assert r.get_json()["error"]["code"] == "VALIDATION_ERROR"


def test_file_unsupported_type_rejected(client, image):
    r = _hide_file(client, image, "virus.exe", b"MZ\x90\x00")
    assert r.status_code == 415
    assert r.get_json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"


def test_v1_backward_compatible(client):
    """Existing v1 puzzle_stego.png (created before v2) must still decode."""
    from pathlib import Path
    puzzle = Path("demo/puzzle_stego.png")
    if puzzle.exists():
        rv = _reveal(client, puzzle.read_bytes(), "3301")
        assert rv.status_code == 200
        assert "3301" in rv.get_json()["message"]
