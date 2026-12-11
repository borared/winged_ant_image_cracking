"""Load, validate and serialize images entirely in memory."""
import io
from dataclasses import dataclass
from typing import BinaryIO

from PIL import Image, UnidentifiedImageError

from ..core.exceptions import InvalidImageError, ValidationError

try:  # iPhone photos (HEIC/HEIF); optional so the app still runs without it
    from pillow_heif import register_heif_opener

    register_heif_opener()
    HEIF_SUPPORTED = True
except ImportError:  # pragma: no cover
    HEIF_SUPPORTED = False

LOSSY_FORMATS = {"JPEG", "WEBP", "GIF", "HEIF", "MPO"}

# Lossless formats the hidden image can be saved as: name -> (extension, mimetype, save kwargs).
# Lossy formats (JPEG, lossy WebP, HEIC) would destroy the hidden bits, so they are not offered.
OUTPUT_FORMATS: dict[str, tuple[str, str, dict]] = {
    "png": ("png", "image/png", {"format": "PNG", "optimize": False}),
    "webp": ("webp", "image/webp", {"format": "WEBP", "lossless": True, "quality": 100, "exact": True}),
    "tiff": ("tiff", "image/tiff", {"format": "TIFF", "compression": "tiff_lzw"}),
    "bmp": ("bmp", "image/bmp", {"format": "BMP"}),
}
# BMP has no reliable transparency: most readers (Pillow included) ignore its alpha bytes.
NO_ALPHA_FORMATS = {"bmp"}


@dataclass
class LoadedImage:
    image: Image.Image
    source_format: str
    warning: str | None = None


def _has_alpha(img: Image.Image) -> bool:
    return img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info)


def load_image(stream: BinaryIO | None) -> LoadedImage:
    """Open an uploaded file, verify it is a real image, and return it as RGB or RGBA."""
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
        if b"<svg" in data[:2048]:
            raise InvalidImageError(
                "SVG is a vector format: convert it to a bitmap first (the web page does this for you)."
            ) from None
        hint = "" if HEIF_SUPPORTED else " HEIC support is not installed on the server."
        raise InvalidImageError(f"The uploaded file is not a valid image.{hint}") from None

    fmt = (img.format or "UNKNOWN").upper()
    warnings = []
    if fmt in LOSSY_FORMATS:
        warnings.append(
            f"Input was {fmt}. The result is saved in a lossless format — never re-save it as JPEG "
            "or the hidden message will be destroyed."
        )
    if getattr(img, "n_frames", 1) > 1:
        warnings.append("Animated image: only the first frame is used, so the result is a still image.")

    img = img.convert("RGBA" if _has_alpha(img) else "RGB")
    if img.mode == "RGBA" and img.getchannel("A").getextrema() == (255, 255):
        img = img.convert("RGB")  # alpha channel present but fully opaque
    return LoadedImage(image=img, source_format=fmt, warning=" ".join(warnings) or None)


def to_image_bytes(img: Image.Image, fmt: str = "png") -> tuple[bytes, str, str]:
    """Serialize losslessly. Returns ``(bytes, extension, mimetype)``."""
    try:
        ext, mimetype, kwargs = OUTPUT_FORMATS[fmt.lower()]
    except KeyError:
        allowed = ", ".join(OUTPUT_FORMATS)
        raise ValidationError(f"Unsupported output format '{fmt}'. Choose one of: {allowed}.") from None
    if img.mode == "RGBA" and fmt.lower() in NO_ALPHA_FORMATS:
        img = img.convert("RGB")  # drops alpha only; the hidden RGB bits are unchanged
    buf = io.BytesIO()
    img.save(buf, **kwargs)
    return buf.getvalue(), ext, mimetype


def to_png_bytes(img: Image.Image) -> bytes:
    return to_image_bytes(img, "png")[0]
