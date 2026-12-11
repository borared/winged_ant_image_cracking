from flask import render_template

from ..core.crypto import list_ciphers
from . import web


@web.get("/")
def index():
    return render_template("index.html", ciphers=list_ciphers())
