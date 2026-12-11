"""Request parsing helpers (keep routes thin)."""
from flask import Request

from ..core.exceptions import ValidationError


def get_text(req: Request, field: str, default: str | None = None, required: bool = False) -> str | None:
    value = req.form.get(field, default)
    if value is not None:
        value = value if field in {"message", "password"} else value.strip()
    if required and not value:
        raise ValidationError(f"Field '{field}' is required.")
    return value or default


def get_file(req: Request, field: str, required: bool = True):
    f = req.files.get(field)
    if (f is None or f.filename == "") and required:
        raise ValidationError(f"File '{field}' is required.")
    return f if f and f.filename else None
