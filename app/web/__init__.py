"""Server-rendered pages."""
from flask import Blueprint

web = Blueprint("web", __name__)

from . import routes  # noqa: E402,F401
