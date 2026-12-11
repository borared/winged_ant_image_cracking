"""Generate the WingedAnt demo puzzle images.

Usage:  python demo/make_puzzle.py [--cover path/to/your.png] [--password 3301]

Creates:
  demo/puzzle_original.png  - the innocent-looking cover image
  demo/puzzle_stego.png     - same image with an AES-encrypted message hidden inside
"""
import argparse
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.services.stego_service import StegoService  # noqa: E402

HERE = Path(__file__).resolve().parent

SECRET = (
    "Hello.\n"
    "We are looking for highly intelligent individuals.\n"
    "To find them, we have devised a test.\n"
    "You found the message hidden in this image. Well done.\n"
    "Now find the professor and say the word: 3301.\n"
    "Good luck.\n"
    "- WINGED ANT"
)


def make_cover(size=(900, 600)) -> Image.Image:
    """Dark, grainy image with a cryptic caption — in the style of the original Cicada 3301 post."""
    w, h = size
    rnd = random.Random(3301)
    img = Image.new("RGB", size, (8, 8, 8))
    draw = ImageDraw.Draw(img)
    # film grain (natural noise makes LSB changes even harder to detect)
    for _ in range(w * h // 6):
        x, y = rnd.randrange(w), rnd.randrange(h)
        v = rnd.randrange(10, 45)
        draw.point((x, y), fill=(v, v, v))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("consola.ttf", 26)
        small = ImageFont.truetype("consola.ttf", 16)
    except OSError:
        font = small = ImageFont.load_default()
    lines = ["Hello.", "", "There is a message hidden in this image.", "", "Find it.", "", "Good luck."]
    y = 170
    for line in lines:
        tw = draw.textlength(line, font=font)
        draw.text(((w - tw) / 2, y), line, fill=(225, 225, 220), font=font)
        y += 34
    draw.text((w - 70, h - 34), "3301", fill=(90, 90, 90), font=small)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cover", help="optional cover image to use instead of the generated one")
    ap.add_argument("--password", default="3301")
    ap.add_argument("--cipher", default="aes-gcm", choices=["aes-gcm", "caesar", "none"])
    args = ap.parse_args()

    cover = Image.open(args.cover).convert("RGB") if args.cover else make_cover()
    cover.save(HERE / "puzzle_original.png")

    stego = StegoService().hide(cover, SECRET, args.cipher, args.password)
    stego.save(HERE / "puzzle_stego.png")

    check = StegoService().reveal(Image.open(HERE / "puzzle_stego.png"), args.password)
    assert check.message == SECRET
    print(f"OK -> demo/puzzle_stego.png  (cipher={args.cipher}, password={args.password})")


if __name__ == "__main__":
    main()
