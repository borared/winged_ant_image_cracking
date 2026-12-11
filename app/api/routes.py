"""HTTP endpoints. Only parsing + response formatting; logic lives in services."""
import io
import json

from flask import current_app, jsonify, request, send_file

from ..core.crypto import list_ciphers
from ..core.stego import list_engines
from ..services.image_service import load_image, to_png_bytes
from ..services.stego_service import StegoService
from . import api_v1
from .schemas import get_file, get_text


def _service() -> StegoService:
    return StegoService(engine_name="lsb", kdf_iterations=current_app.config["KDF_ITERATIONS"])


def _png_response(png: bytes, filename: str, meta: dict | None = None, download: bool = True):
    resp = send_file(io.BytesIO(png), mimetype="image/png", as_attachment=download, download_name=filename)
    if meta:
        resp.headers["X-WingedAnt-Meta"] = json.dumps(meta)
        resp.headers["Access-Control-Expose-Headers"] = "X-WingedAnt-Meta"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@api_v1.get("/health")
def health():
    return jsonify({"status": "ok"})


@api_v1.get("/algorithms")
def algorithms():
    return jsonify({"engines": list_engines(), "ciphers": list_ciphers()})


@api_v1.post("/capacity")
def capacity():
    loaded = load_image(get_file(request, "image"))
    result = _service().capacity(loaded.image)
    result["warning"] = loaded.warning
    return jsonify(result)


@api_v1.post("/hide")
def hide():
    loaded = load_image(get_file(request, "image"))
    message = get_text(request, "message", required=True)
    cipher = get_text(request, "cipher", default="aes-gcm")
    password = get_text(request, "password")
    stego = _service().hide(loaded.image, message, cipher, password)
    meta = {"cipher": cipher, "warning": loaded.warning}
    return _png_response(to_png_bytes(stego), "wingedant_secret.png", meta)


@api_v1.post("/reveal")
def reveal():
    loaded = load_image(get_file(request, "image"))
    result = _service().reveal(loaded.image, get_text(request, "password"))
    return jsonify({"message": result.message, "cipher": result.cipher})


@api_v1.post("/xray")
def xray():
    stego = load_image(get_file(request, "image")).image
    original_file = get_file(request, "original", required=False)
    original = load_image(original_file).image if original_file else None
    out, meta = _service().xray(stego, original)
    return _png_response(to_png_bytes(out), "xray.png", meta, download=False)
