"""Flask application factory."""
import logging

from flask import Flask
from PIL import Image

from .config import get_config


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    # Protect against decompression bombs.
    Image.MAX_IMAGE_PIXELS = app.config["MAX_IMAGE_PIXELS"]

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    from .api import api_v1
    from .api.errors import register_error_handlers
    from .web import web

    app.register_blueprint(web)
    app.register_blueprint(api_v1)
    register_error_handlers(app)
    return app
