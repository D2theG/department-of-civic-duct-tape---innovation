# BGI / DCDTI brand kit

Everything here is generated: edit `build_brand.py`, then rebuild.

    pip install fonttools pillow        # Pillow >= 11.3 for AVIF
    python3 design/brand/build_brand.py # svg/   (vector masters, text outlined)
    python3 design/brand/export.py      # export/ + overlays/bgi-portal/public/

`export.py` renders with Node + Playwright Chromium (`render_svg.js`).
Lettering is Inter (SIL Open Font License), converted to outlines, so no
font ships with the assets.

## What's in it

| File | Use |
| --- | --- |
| `svg/bgi-mark-color.svg`, `export/bgi-mark-color-{180,600}.png` | BGI mark on light backgrounds |
| `svg/bgi-mark-reversed.svg`, `export/bgi-mark-reversed-{180,600}.png` | BGI mark on the navy toolbar; shipped as `public/images/bgi-seal.png` |
| `svg/bgi-favicon.svg` | Simplified glyph; shipped as `public/bgi-favicon.ico` (16/32/48/64) |
| `svg/bgi-seal-full.svg`, `export/bgi-seal-full-600.png` | Lettered BGI seal ("Meaning Well Since FY 1974") for About page, print, stickers |
| `svg/dcdti-seal.svg`, `export/dcdti-seal-600.png` | DCDTI seal: an art deco suspension bridge: tape-wrapped tower tops, main cables of tape unrolling from a roll at each deck end |
| `svg/bgi-welcome-banner.svg` | Welcome banner 1200×300: BGI seal leads, DCDTI signs off small as the parent; shipped as `public/images/bgi-welcome-banner.png` |
| `svg/dcdti-end-card.svg`, `export/dcdti-end-card-1280x720.png` | Promotion video end card |
| `svg/product-*.svg` | All 10 catalogue illustrations (flat style, 1350×1500), shipped to `public/images/products/` as 1x/2x/3x AVIF + 300×333 JPG. The tape dispenser exports carry the `OpenSCAD` / `DCDTI-BGI-CPE-CAD` EXIF strings. Drawings live in `products.py` (and the first two in `build_brand.py`). |
| `svg/carousel-{1..7}.svg` | About-page carousel (4:3), shipped as `public/images/carousel/1.jpg`–`7.jpg` (`5.png`) at 400×300 |
| `svg/deluxe-blankBoxes.svg` | Deluxe page art, shipped as `public/images/deluxe/blankBoxes.png` (720×720). Navy labels sit exactly where the page draws the logo |
| `svg/recycle-*.svg` | Recycle page ("Used Tape Core Return Program"), shipped as `public/images/products/bgi-recycle-*.jpg` (300×333) and named in `recyclePage` |
| `svg/bgi-tapie.svg` | Chatbot avatar "Tapie the Civic Assistant", shipped as `public/images/bgi-tapie.png` (380×656, transparent) |

Scenes, Deluxe, recycle art and Tapie are drawn in `scenes.py`.

## Concept

- **BGI:** a roll of civic tape whose core hole is a heart. Good intentions,
  literally at the centre of the work. No wordmark, so it sits beside the
  "BGI Citizen Portal" text in the navbar.
- **DCDTI:** an art deco suspension bridge whose main cables are duct tape,
  with a deco sunburst behind it, from the mission to bridge "yesterday's infrastructure with
  tomorrow's mandates" (and the pothole *bridging* permits).
- **BGI first:** the welcome banner's stamp reads "EST. 11 MONTHS BEFORE HQ",
  per the BGI charter.
- Fictional throughout: no eagles, stars, flags or anything modelled on a
  real seal.

## Palette

| Name | Hex | Role | Contrast |
| --- | --- | --- | --- |
| Bureau Navy | `#1E3A5F` | primary, toolbar, cookie bar | white on navy 11.5:1 |
| Permit Amber | `#F2B33D` | accent, tape core, buttons | ink `#1B1F24` on amber 8.9:1; amber on navy 6.2:1 |
| Red Tape | `#B3261E` | warn, rubber stamps | white on red 6.5:1 |
| Tape Silver | `#B9C0C8` (light `#DDE2E7`, dark `#7B8590`) | tape, rules | light silver on navy 8.8:1 |
| Carbon Paper | `#F7F2E6` | light surfaces, banner | navy on paper 10.3:1 |
| Link Blue | `#1D5FA8` | links | 6.5:1 on white, 5.8:1 on paper |

All pairs meet WCAG AA. Applied in `overlays/bgi-portal/public/css/bgi-theme.css`.

## Open questions (v0.1 guesses)

1. Palette direction (navy + amber) is a guess.
2. Product art: flat illustration, chosen over product photography.
3. Both seals say FY 1974 (confirmed); BGI's head start lives in the
   banner stamp.
4. `bgi-theme.css` selectors have not been checked against a running v20.5 build.
