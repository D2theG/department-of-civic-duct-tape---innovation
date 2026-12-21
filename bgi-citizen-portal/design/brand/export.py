#!/usr/bin/env python3
"""Export the brand masters in svg/ to the files the portal ships.

    python3 design/brand/build_brand.py     # SVG masters
    python3 design/brand/export.py          # PNG / ICO / AVIF / JPG

Needs Node with Playwright (Chromium) for SVG rendering, and Pillow with
AVIF support. Writes portal files into overlays/bgi-portal/public/ (which
always win over the placeholders) and the rest of the kit into export/.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SVG = HERE / "svg"
KIT = HERE / "export"
PUBLIC = HERE.parent.parent / "overlays/bgi-portal/public"
TMP = Path(tempfile.mkdtemp(prefix="bgi-brand-"))

PRODUCTS = sorted(p.stem.removeprefix("product-") for p in SVG.glob("product-*.svg"))
RECYCLE = sorted(p.stem.removeprefix("recycle-") for p in SVG.glob("recycle-*.svg"))
CAROUSEL = {"1": "jpg", "2": "jpg", "3": "jpg", "4": "jpg", "5": "png", "6": "jpg", "7": "jpg"}

# Retrieve Blueprint challenge: these strings must survive in every export of
# the dispenser image (exifForBlueprintChallenge in bgi-portal.yml).
EXIF = {"bgi-tape-dispenser-3d": ["OpenSCAD", "DCDTI-BGI-CPE-CAD"]}


def exif_for(product: str) -> dict:
    words = EXIF.get(product)
    if not words:
        return {}
    exif = Image.Exif()
    exif[0x0131] = words[0]           # Software
    exif[0x010E] = " ".join(words)    # ImageDescription
    return {"exif": exif.tobytes()}


def render(jobs: list[dict]) -> None:
    for j in jobs:
        j["src"] = str(SVG / j["src"])
        Path(j["out"]).parent.mkdir(parents=True, exist_ok=True)
    spec = TMP / "jobs.json"
    spec.write_text(json.dumps(jobs))
    subprocess.run(["node", str(HERE / "render_svg.js"), str(spec)], check=True)


def main() -> None:
    jobs = []
    for variant in ("color", "reversed"):
        for px in (180, 600):
            jobs.append({"src": f"bgi-mark-{variant}.svg", "out": str(KIT / f"bgi-mark-{variant}-{px}.png"), "w": px, "h": px})
    jobs += [
        {"src": "bgi-seal-full.svg", "out": str(KIT / "bgi-seal-full-600.png"), "w": 600, "h": 600},
        {"src": "dcdti-seal.svg", "out": str(KIT / "dcdti-seal-600.png"), "w": 600, "h": 600},
        {"src": "dcdti-end-card.svg", "out": str(KIT / "dcdti-end-card-1280x720.png"), "w": 1280, "h": 720},
        {"src": "bgi-welcome-banner.svg", "out": str(PUBLIC / "images/bgi-welcome-banner.png"), "w": 1200, "h": 300},
    ]
    for px in (16, 32, 48, 64):
        jobs.append({"src": "bgi-favicon.svg", "out": str(TMP / f"fav-{px}.png"), "w": px, "h": px})
    for p in PRODUCTS:
        jobs.append({"src": f"product-{p}.svg", "out": str(TMP / f"{p}.png"), "w": 1350, "h": 1500})
    for n in CAROUSEL:
        jobs.append({"src": f"carousel-{n}.svg", "out": str(TMP / f"carousel-{n}.png"), "w": 1200, "h": 900})
    for p in RECYCLE:
        jobs.append({"src": f"recycle-{p}.svg", "out": str(TMP / f"recycle-{p}.png"), "w": 1350, "h": 1500})
    jobs.append({"src": "bgi-tapie.svg", "out": str(PUBLIC / "images/bgi-tapie.png"), "w": 380, "h": 656})
    jobs.append({"src": "deluxe-blankBoxes.svg", "out": str(PUBLIC / "images/deluxe/blankBoxes.png"), "w": 720, "h": 720})
    render(jobs)

    # About carousel: 4:3 masters, shipped at upstream's 400×300 names.
    (PUBLIC / "images/carousel").mkdir(parents=True, exist_ok=True)
    for n, ext in CAROUSEL.items():
        img = Image.open(TMP / f"carousel-{n}.png").convert("RGB").resize((400, 300), Image.LANCZOS)
        img.save(PUBLIC / f"images/carousel/{n}.{ext}", **({"quality": 88} if ext == "jpg" else {}))

    # Navbar logo: the reversed mark, since the toolbar is Bureau Navy.
    (PUBLIC / "images").mkdir(parents=True, exist_ok=True)
    Image.open(KIT / "bgi-mark-reversed-600.png").save(PUBLIC / "images/bgi-seal.png")

    # Favicon: each size rendered on its own pixel grid, not downscaled.
    sizes = [16, 32, 48, 64]
    frames = [Image.open(TMP / f"fav-{px}.png").convert("RGBA") for px in sizes]
    frames[-1].save(PUBLIC / "bgi-favicon.ico", format="ICO",
                    sizes=[(s, s) for s in sizes], append_images=frames[:-1])

    # Product art: 3x/2x/1x AVIF plus a 300×333 JPG fallback.
    out = PUBLIC / "images/products"
    out.mkdir(parents=True, exist_ok=True)
    for p in PRODUCTS:
        master = Image.open(TMP / f"{p}.png").convert("RGB")
        for tag, size in (("3x", (1350, 1500)), ("2x", (900, 1000)), ("1x", (450, 500))):
            master.resize(size, Image.LANCZOS).save(out / f"{p}-{tag}.avif", quality=70, **exif_for(p))
        master.resize((300, 333), Image.LANCZOS).save(out / f"{p}.jpg", quality=88, **exif_for(p))

    for p in RECYCLE:
        Image.open(TMP / f"recycle-{p}.png").convert("RGB").resize((300, 333), Image.LANCZOS).save(
            PUBLIC / f"images/products/{p}.jpg", quality=88)

    for f in sorted([*KIT.glob("*"), *PUBLIC.rglob("*.*")]):
        print(f.relative_to(HERE.parent.parent))


if __name__ == "__main__":
    main()
