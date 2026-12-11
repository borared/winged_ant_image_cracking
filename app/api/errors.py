"""Map exceptions to consistent JSON error responses."""
import logging

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge

from ..core.exceptions import WingedAntError

log = logging.getLogger(__name__)


def _error(code: str, message: str, status: int):
    return jsonify({"error": {"code": code, "message": message}}), status


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(WingedAntError)
    def handle_wingedant(err: WingedAntError):
        return _error(err.code, err.message, err.status)

    @app.errorhandler(RequestEntityTooLarge)
    def handle_too_large(err):
        mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
        return _error("FILE_TOO_LARGE", f"Upload exceeds the {mb} MB limit.", 413)

    @app.errorhandler(HTTPException)
    def handle_http(err: HTTPException):
        if request.path.startswith("/api/"):
            return _error(err.name.upper().replace(" ", "_"), err.description, err.code)
        return err

    @app.errorhandler(Exception)
    def handle_unexpected(err: Exception):
        log.exception("Unhandled error on %s", request.path)  # never logs form data
        return _error("INTERNAL_ERROR", "Something went wrong.", 500)
