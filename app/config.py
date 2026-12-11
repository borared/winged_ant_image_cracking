"""Application configuration classes, loaded from environment variables (.env)."""
import os

from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-key")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_MB", "25")) * 1024 * 1024
    MAX_FILE_BYTES = int(os.getenv("MAX_FILE_MB", "5")) * 1024 * 1024
    MAX_IMAGE_PIXELS = int(os.getenv("MAX_IMAGE_PIXELS", "25000000"))
    KDF_ITERATIONS = int(os.getenv("KDF_ITERATIONS", "200000"))
    DEBUG = False
    TESTING = False


class DevConfig(BaseConfig):
    DEBUG = True


class TestConfig(BaseConfig):
    TESTING = True
    KDF_ITERATIONS = 1000  # fast tests


class ProdConfig(BaseConfig):
    pass


CONFIGS = {"dev": DevConfig, "test": TestConfig, "prod": ProdConfig}


def get_config(name: str | None):
    return CONFIGS.get(name or os.getenv("FLASK_CONFIG", "dev"), DevConfig)
