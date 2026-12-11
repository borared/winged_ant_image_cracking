"""HTTP endpoints. Only parsing + response formatting; logic lives in services."""
import io
import json

from flask import current_app, jsonify, request, send_file

from ..core.content.file import FileContent
from ..core.crypto import list_ciphers
from ..core.exceptions import ValidationError
from ..core.filetypes import list_file_types
from ..core.stego import list_engines
from ..services.image_service import load_image, to_png_bytes
from ..services.stego_service import StegoService
from . import api_v1
from .schemas import get_file, get_text


def _service() -> StegoService:
    return StegoService(
        engine_name="lsb",
        kdf_iterations=current_app.config["KDF_ITERATIONS"],
        max_file_bytes=current_app.config["MAX_FILE_BYTES"],
    )


def _file_response(data: bytes, mimetype: str, filename: str, meta: dict | None = None, download: bool = True):
    resp = send_file(io.BytesIO(data), mimetype=mimetype, as_attachment=download, download_name=filename)
    if meta:
        resp.headers["X-WingedAnt-Meta"] = json.dumps(meta)
        resp.headers["Access-Control-Expose-Headers"] = "X-WingedAnt-Meta, Content-Disposition"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@api_v1.get("/health")
def health():
    return jsonify({"status": "ok"})


@api_v1.get("/algorithms")
def algorithms():
    return jsonify({
        "engines": list_engines(),
        "ciphers": list_ciphers(),
        "supported_file_types": list_file_types(),
    })


@api_v1.post("/capacity")
def capacity():
    loaded = load_image(get_file(request, "image"))
    result = _service().capacity(loaded.image)
    result["warning"] = loaded.warning
    return jsonify(result)


@api_v1.post("/hide")
def hide():
    loaded = load_image(get_file(request, "image"))
    cipher = get_text(request, "cipher", default="aes-gcm")
    password = get_text(request, "password")
    secret_file = get_file(request, "file", required=False)

    if secret_file is not None:
        raw = secret_file.read()
        stego = _service().hide_file(loaded.image, secret_file.filename, raw, cipher, password)
        meta = {"kind": "file", "cipher": cipher, "warning": loaded.warning}
    else:
        message = get_text(request, "message")
        if not message:
            raise ValidationError("Provide either a secret message or a file to hide.")
        stego = _service().hide(loaded.image, message, cipher, password)
        meta = {"kind": "text", "cipher": cipher, "warning": loaded.warning}

    return _file_response(to_png_bytes(stego), "image/png", "cicada_secret.png", meta)


@api_v1.post("/reveal")
def reveal():
    loaded = load_image(get_file(request, "image"))
    result = _service().reveal(loaded.image, get_text(request, "password"))

    if isinstance(result.content, FileContent):
        fc = result.content
        meta = {
            "kind": "file",
            "cipher": result.cipher,
            "filename": fc.filename,
            "mime": fc.mime,
            "size": len(fc.data),
            "sha256": fc.sha256,
        }
        return _file_response(fc.data, fc.mime, fc.filename, meta, download=True)

    return jsonify({
        "kind": "text",
        "message": result.content.message,
        "cipher": result.cipher,
        "sha256": result.content.sha256,
    })


@api_v1.post("/xray")
def xray():
    stego = load_image(get_file(request, "image")).image
    original_file = get_file(request, "original", required=False)
    original = load_image(original_file).image if original_file else None
    out, meta = _service().xray(stego, original)
    return _file_response(to_png_bytes(out), "image/png", "xray.png", meta, download=False)
