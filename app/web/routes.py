from flask import render_template

from ..core.crypto import list_ciphers
from ..core.filetypes import list_file_types
from . import web


@web.get("/")
def index():
    return render_template("index.html", ciphers=list_ciphers(), file_types=list_file_types())
