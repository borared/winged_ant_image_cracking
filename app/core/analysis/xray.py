"""X-Ray analysis: make invisible LSB data visible.

- ``lsb_plane``: shows only the least significant bit of every channel (0 -> black, 1 -> white).
  Natural photos look like random noise with structure; hidden data shows up as a band of
  uniform noise at the top of the image (where LSB embedding starts).
- ``diff_heatmap``: compares original vs stego image and paints changed pixels bright red.
"""
from PIL import Image, ImageChops, ImageEnhance

from ..exceptions import ValidationError

_LSB_LUT = [255 if v & 1 else 0 for v in range(256)]


def lsb_plane(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    return img.point(_LSB_LUT * 3)


def diff_heatmap(original: Image.Image, stego: Image.Image) -> tuple[Image.Image, int]:
    """Return ``(heatmap_image, changed_pixel_count)``."""
    original = original.convert("RGB")
    stego = stego.convert("RGB")
    if original.size != stego.size:
        raise ValidationError("Original and stego images must have the same dimensions.")

    diff = ImageChops.difference(original, stego).convert("L")
    mask = diff.point(lambda v: 255 if v else 0)
    changed = mask.histogram()[255]

    base = ImageEnhance.Brightness(original.convert("L").convert("RGB")).enhance(0.35)
    red = Image.new("RGB", original.size, (255, 32, 64))
    return Image.composite(red, base, mask), changed
