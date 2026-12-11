"""Load, validate and serialize images entirely in memory."""
import io
from dataclasses import dataclass
from typing import BinaryIO

from PIL import Image, UnidentifiedImageError

from ..core.exceptions import InvalidImageError, ValidationError

LOSSY_FORMATS = {"JPEG", "WEBP", "GIF"}


@dataclass
class LoadedImage:
    image: Image.Image
    source_format: str
    warning: str | None = None


def load_image(stream: BinaryIO | None) -> LoadedImage:
    """Open an uploaded file, verify it is a real image, and return it in RGB mode."""
    if stream is None:
        raise ValidationError("No image was uploaded.")
    data = stream.read()
    if not data:
        raise ValidationError("The uploaded image is empty.")
    try:
        # verify() catches truncated/corrupt files; it invalidates the object, so reopen.
        Image.open(io.BytesIO(data)).verify()
        img = Image.open(io.BytesIO(data))
        img.load()
    except Image.DecompressionBombError:
        raise InvalidImageError("Image is too large.") from None
    except (UnidentifiedImageError, OSError, SyntaxError):
        raise InvalidImageError() from None

    fmt = (img.format or "UNKNOWN").upper()
    warning = None
    if fmt in LOSSY_FORMATS:
        warning = (
            f"Input was {fmt}. The result will be saved as PNG — never re-save it as JPEG "
            "or the hidden message will be destroyed."
        )
    if img.mode != "RGB":
        img = img.convert("RGB")
    return LoadedImage(image=img, source_format=fmt, warning=warning)


def to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False)
    return buf.getvalue()
