#!/usr/bin/env python3
"""Generate stand-in art for the BGI Citizen Portal overlay.

Writes plain, clearly-labelled placeholders into
overlays/bgi-portal/placeholders/public/, mirroring Juice Shop's
frontend/dist/frontend/assets/public/ layout. Dockerfile.bgi copies the
designer's files from overlays/bgi-portal/public/ first, then fills any
remaining gaps from these placeholders (no-clobber), so the portal never
shows broken images.

Every file name comes from overlays/bgi-portal/config/bgi-portal.yml, so
re-run this after changing the catalogue:

    pip install pillow pyyaml
    python3 scripts/make-placeholders.py

Requires Pillow with AVIF support (Pillow >= 11.3 wheels include it).
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "overlays/bgi-portal/config/bgi-portal.yml"
OUT = ROOT / "overlays/bgi-portal/placeholders/public"

# Neutral, obviously-not-final palette. The real one comes from the designer.
BG = (236, 239, 241)
INK = (55, 71, 79)
ACCENT = (120, 144, 156)
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except OSError:
        return ImageFont.load_default(size)


def centred(draw: ImageDraw.ImageDraw, box_w: int, y: int, text: str, f, fill) -> int:
    l, t, r, b = draw.textbbox((0, 0), text, font=f)
    draw.text(((box_w - (r - l)) / 2, y), text, font=f, fill=fill)
    return y + (b - t)


def product_master(name: str) -> Image.Image:
    """1350x1500 (9:10) card: product name plus a PLACEHOLDER band."""
    w, h = 1350, 1500
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    m = int(w * 0.08)  # the 8% safe margin from the branding guide
    d.rectangle([m, m, w - m, h - m], outline=ACCENT, width=6)
    d.ellipse([w / 2 - 170, 260, w / 2 + 170, 600], outline=INK, width=14)
    d.ellipse([w / 2 - 60, 370, w / 2 + 60, 490], outline=INK, width=14)  # a tape roll
    y = 700
    for line in textwrap.wrap(name, width=24):
        y = centred(d, w, y, line, font(64, bold=True), INK) + 24
    d.rectangle([m, h - m - 170, w - m, h - m - 70], fill=ACCENT)
    centred(d, w, h - m - 155, "PLACEHOLDER ART", font(56, bold=True), (255, 255, 255))
    return img


def exif_for(product: dict) -> bytes | None:
    """Embed the Retrieve Blueprint EXIF strings so the hint survives."""
    words = product.get("exifForBlueprintChallenge")
    if not words:
        return None
    exif = Image.Exif()
    exif[0x0131] = words[0]  # Software
    exif[0x010E] = " ".join(words)  # ImageDescription
    return exif.tobytes()


def write_product(product: dict) -> None:
    master = product_master(product["name"])
    exif = exif_for(product)
    out = OUT / "images/products"
    out.mkdir(parents=True, exist_ok=True)
    jpg = master.resize((300, 333), Image.LANCZOS)
    jpg.save(out / product["image"], "JPEG", quality=85, **({"exif": exif} if exif else {}))
    sizes = {"1x": (450, 500), "2x": (900, 1000), "3x": (1350, 1500)}
    for alt in product.get("alternateImages", []):
        img = master.resize(sizes[alt["density"]], Image.LANCZOS)
        img.save(out / alt["file"], "AVIF", quality=60, **({"exif": exif} if exif else {}))


def write_seal(path: Path, size: int = 600) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = size * 0.04
    d.ellipse([pad, pad, size - pad, size - pad], fill=(255, 255, 255, 255), outline=INK, width=int(size * 0.05))
    d.ellipse([size * 0.2, size * 0.2, size * 0.8, size * 0.8], outline=ACCENT, width=int(size * 0.025))
    f = font(int(size * 0.24), bold=True)
    l, t, r, b = d.textbbox((0, 0), "BGI", font=f)
    d.text(((size - (r - l)) / 2 - l, (size - (b - t)) / 2 - t), "BGI", font=f, fill=INK)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)
    return img


def write_favicon(path: Path) -> None:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 62, 62], radius=12, fill=INK)
    f = font(30, bold=True)
    l, t, r, b = d.textbbox((0, 0), "B", font=f)
    d.text(((64 - (r - l)) / 2 - l, (64 - (b - t)) / 2 - t), "B", font=f, fill=(255, 255, 255))
    img.save(path, "ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])


def main() -> None:
    cfg = yaml.safe_load(CONFIG.read_text())
    app = cfg["application"]
    write_seal(OUT / "images" / app["logo"])
    write_favicon(OUT / app["favicon"])
    for product in cfg["products"]:
        write_product(product)
    print(f"placeholders written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
