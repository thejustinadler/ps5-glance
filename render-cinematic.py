"""Compose a private Glance overlay using local art and a transparent logo."""
from argparse import ArgumentParser
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps


def render(art, logo, center=(.55, .42), dark_logo=False):
    """Render one 192 × 32 frame. No network and no account data."""
    bg = (170, 183, 193) if dark_logo else (7, 10, 15)
    frame = Image.new("RGB", (192, 32), bg)
    right = ImageOps.fit(art.convert("RGB"), (86, 32), Image.Resampling.LANCZOS,
                         centering=center)
    right = Image.blend(right, ImageOps.autocontrast(right, cutoff=1, preserve_tone=True), .30)
    right = ImageEnhance.Color(right).enhance(1.10)
    y, cb, cr = right.convert("YCbCr").split()
    right = Image.merge("YCbCr", (y.filter(ImageFilter.UnsharpMask(
        radius=.62, percent=115, threshold=4)), cb, cr)).convert("RGB")
    for x in range(86):
        fade = min(1, x / 18)
        fade = fade * fade * (3 - 2 * fade)
        for y in range(32):
            rgb = right.getpixel((x, y))
            frame.putpixel((106 + x, y), tuple(round(a + (b-a)*fade) for a, b in zip(bg, rgb)))
    mark = logo.convert("RGBA")
    if mark.getchannel("A").getextrema()[0] == 255:
        raise ValueError("Supply a logo PNG with a transparent background.")
    box = mark.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    if box is None:
        raise ValueError("The logo is transparent everywhere.")
    mark = mark.crop(box)
    scale = min(98 / mark.width, 27 / mark.height)
    size = max(1, round(mark.width * scale)), max(1, round(mark.height * scale))
    mark = mark.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")
    mark.putalpha(mark.getchannel("A").filter(ImageFilter.UnsharpMask(
        radius=.45, percent=95, threshold=2)))
    frame.paste(mark, (6 + (98-mark.width)//2, (32-mark.height)//2), mark)
    return frame


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--art", type=Path, required=True)
    p.add_argument("--logo", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--x", type=float, default=.55, help="Crop focus, left (0) to right (1)")
    p.add_argument("--y", type=float, default=.42, help="Crop focus, top (0) to bottom (1)")
    p.add_argument("--dark-logo", action="store_true", help="Use a light field behind a dark logo")
    a = p.parse_args()
    if not (0 <= a.x <= 1 and 0 <= a.y <= 1) or a.output.suffix.lower() != ".png":
        p.error("Crop coordinates must be in [0,1] and output must end in .png.")
    Image.MAX_IMAGE_PIXELS = 25_000_000
    with Image.open(a.art, formats=["PNG", "JPEG", "WEBP"]) as art:
        with Image.open(a.logo, formats=["PNG"]) as logo:
            render(art, logo, (a.x, a.y), a.dark_logo).save(a.output, "PNG", optimize=True)


if __name__ == "__main__":
    main()
