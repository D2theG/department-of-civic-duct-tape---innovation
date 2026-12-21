# BGI Citizen Portal — Branding & Visual Asset Guide

Which parts of OWASP Juice Shop (v20.5.x) can be rebranded for the BGI Citizen
Portal, where each one appears, and what size and format to produce.
Sizes come from the upstream defaults and the frontend CSS on `master`
(December 2026).

## How rebranding works (and stays upstream-clean)

There are three ways to change what the portal looks like. None of them edits
the `upstream/juice-shop` submodule (DCDTI-STD-001 §4.1).

| Mechanism | What it covers | How |
| --- | --- | --- |
| **A. Config file** `overlays/bgi-portal/config/bgi-portal.yml` (`NODE_ENV=bgi-portal`) | App name, logo, favicon, theme preset, banners, chatbot avatar, products, photo wall, video | At startup Juice Shop copies (or downloads, if the value is a URL) the named file into `frontend/dist/frontend/assets/public/...` and rewrites `index.html`. Plain filenames are looked up in `assets/public/images` (favicon: `assets/public`). |
| **B. File overwrite at image build** | Images the frontend hard-codes (About carousel, Deluxe page art) | `Dockerfile.bgi` copies BGI files over the same paths in `frontend/dist/frontend/assets/public/images/...`. |
| **C. Injected stylesheet** | True brand colours, fonts, small layout tweaks | `Dockerfile.bgi` adds one `<link rel="stylesheet" href="assets/public/css/bgi-theme.css">` line to `frontend/dist/frontend/index.html`. Put it on its **own line**: the startup theme rewrite uses a greedy `/".*-theme"/` match per line. |

Suggested split between the two marks:
- **BGI** (the operating bureau) is the portal's own identity: navbar logo, favicon, chatbot avatar.
- **DCDTI** (the parent department) appears as the parent "issuing authority" mark: a small sign-off on the welcome banner, About page, promotion video end card.

**Placeholders.** Until the designer delivers, the image build fills every
missing file from `overlays/bgi-portal/placeholders/public/`, which is generated
by `make placeholders`, so the portal never shows broken images. Final assets
go in `overlays/bgi-portal/public/` with the same file names and always win.

## Asset inventory

### 1. Core identity (highest visibility)

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Scaling & design notes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Navbar logo** | `application.logo` | Top toolbar on every page, left side, **right next to the app-name text** | `JuiceShop_Logo.png`, 2268×2535 PNG (about square) | **BGI seal/mark**, transparent PNG ~600 px tall (or SVG) | CSS caps it at `max-height: 60px; width: auto`, so 180 px tall covers 3× screens. Wide logos get very wide at 60 px; a square or slightly tall mark works best. The app name already shows as text beside it, so use the **mark without the wordmark**, or you'll show "Bureau of Good Intentions" twice. The toolbar uses the theme's primary colour (dark on most presets), so you need a **light/reversed variant**. SVG should work (plain `<img>`), but test it. |
| 2 | **Favicon** | `application.favicon` | Browser tab, bookmarks | `favicon_js.ico`, ICO with 48/32 px | **Multi-resolution `.ico`** (16, 32, 48; optionally 64) | Must be `.ico`: `index.html` declares `type="image/x-icon"`. A detailed seal is unreadable at 16 px, so use a **simplified glyph**, e.g. a tape-roll "BGI" monogram, with solid shapes and high contrast. |
| 3 | **Application name** | `application.name` | Tab title, navbar text (hidden on small screens), header of the **order-confirmation PDF** (Times-Roman 40 pt, centred) | `OWASP Juice Shop` | Set to `BGI Citizen Portal` | Keep it under ~22 characters, or it wraps in the PDF and crowds the navbar. The full department name lives in the welcome banner. |
| 4 | **Theme preset** | `application.theme` | All Material colours: toolbar, buttons, accents | `bluegrey-lightgreen` | Pick one of: `bluegrey-lightgreen`, `blue-lightblue`, `deeppurple-amber`, `indigo-pink`, `pink-bluegrey`, `purple-green`, `deeporange-indigo`, `lime-green`, `neon-fire` | Configured as `blue-lightblue`; the BGI palette (`design/brand/README.md`) is applied with **mechanism C** (CSS overrides) on top of the closest preset. |

### 2. Landing & trust surfaces

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | **Welcome banner** | `application.welcomeBanner.title` / `.message` (HTML) | Modal dialog on first visit | OWASP text and link | Title, HTML copy, optional **banner image** ~1200×300 PNG/WebP (shown ~600 px wide) | The message is HTML, so it can carry `<img src="assets/public/images/bgi-welcome-banner.png" style="max-width:100%">`. The **BGI seal** leads, with DCDTI as a small "a bureau of" sign-off, so the Department seal never reads as the Bureau's. Keep the dialog short; it sits over the catalogue. |
| 6 | **Cookie consent bar** | `application.cookieConsent.*` | Bottom bar on first visit | "fruit cookies" joke | Text set in config (OMB Form 00-DUCT notice) | Juice Shop's config only takes the text. **Banner background, text and button colours are part of the designer's palette** and get applied in `bgi-theme.css`. |
| 7 | **About page carousel** | *Hard-coded:* `images/carousel/1.jpg` … `7.jpg` (5 is `.png`) | About Us page slideshow (with customer feedback quotes) | 400×300 (4:3) | 7 images, **4:3**, 1200×900 masters, exported to 400×300 under the **same filenames** | Mechanism B. Civic photo-montage: potholes, tape rolls, Form 27B/6 stacks. |
| 8 | **Promotion video** | `application.promotion.video` / `.subtitles` | `/#/promotion` page | `owasp_promo.mp4` + `.vtt` | Short MP4 (H.264, 720p, < 10 MB) + WebVTT captions | A BGI "public service announcement", ending on a DCDTI end card. Keep the **`.vtt` format**: a challenge targets the subtitles file. |
| 9 | **Social / footer links** | `application.social.*`, `application.showGitHubLinks` | Sidenav and About page | OWASP URLs | Set to `~` to hide, or fictitious `*.example` URLs | Set `showGitHubLinks: false` so it reads as an agency site. |
| 10 | **Contact strings** | `application.domain`, `privacyContactEmail`, `securityTxt.contact` | Pre-loaded user emails, privacy page, `/.well-known/security.txt` | `juice-sh.op` | e.g. `bgi.dcdti.gov.example` | These are app users inside Juice Shop, separate from the M365 sandbox identities, so a fictitious `.example` domain is fine. |

### 3. Catalogue (largest volume of art)

The catalogue is defined in `overlays/bgi-portal/config/bgi-portal.yml`: **10 products** that replace all 56 upstream ones.

**Format for every product image** (all the same 9:10 portrait ratio):

| File | Size | Use |
| --- | --- | --- |
| master (source, not shipped) | 1350×1500 or larger | design source |
| `<name>-3x.avif` | 1350×1500 | high-density screens |
| `<name>-2x.avif` | 900×1000 | retina laptops |
| `<name>-1x.avif` | 450×500 | standard screens |
| `<name>.jpg` | 300×333 | fallback / older browsers |

- Keep the subject centred with ~8% safe margin; cards crop slightly at some widths.
- Use one consistent "official product photography" style across all ten: same lighting, same background treatment.
- Don't put readable prices or product names in the image. The card already shows them as text, and they'd go stale if the config changes.

| # | Product (as configured) | Image base name | Role in the demo | Art direction | Special requirement |
| --- | --- | --- | --- | --- | --- |
| 1 | Form 27B/6 — Standard Civic Duct Tape Requisition (Single Roll) | `bgi-form-27b6-requisition` | Hook for the *Product Tampering* challenge | A single gray tape roll resting on a stamped carbon-copy requisition form | none |
| 2 | Mil-Spec Civic Tape Dispenser (3D-Printable CAD Permit) | `bgi-tape-dispenser-3d` | Hook for the *Retrieve Blueprint* challenge | A visibly **3D-printed** desktop tape dispenser (layer lines, single-colour filament) with a serrated tear-bar | **EXIF metadata must contain `OpenSCAD` and `DCDTI-BGI-CPE-CAD`** (e.g. in the *Software* / *ImageDescription* tags) in every exported file. Image optimizers strip EXIF by default, so re-check after export. Optional: a matching `.stl` model (see below). |
| 3 | Provisional Pothole Bridging Permit (Tier 1 — Cardboard & Foil) | `bgi-pothole-bridging-permit` | Standard catalogue item | Laminated permit placard over a cardboard-and-silver-tape pothole patch | none |
| 4 | BGI 'Good Intentions' Commemorative Hardhat Sticker | `bgi-hardhat-sticker` | Standard catalogue item | Reflective vinyl decal with the **BGI mark** on a scuffed hardhat | Uses the BGI logo, so produce it after the mark is final |
| 5 | Expedited Red-Tape Bypass Stamp (Form EZ-NOPE) | `bgi-ez-nope-bypass-stamp` | High-dollar item for basket / negative-quantity demos | A premium rubber stamp and a red-ink "EZ-NOPE" impression cutting through red tape | Should look like the "expensive" item |
| 6 | Structural Zip-Tie Addendum (Bundle of 50, UV-Resistant) | `bgi-zip-tie-addendum` | Low-stock item (only 3 in stock) | A bundle of black zip ties with an official addendum tag | none |
| 7 | Annual Neighborhood Lemonade & Adhesive Kiosk License | `bgi-kiosk-license` | Standard catalogue item | A framed municipal license on a lemonade stand that doubles as a tape-lending library | none |
| 8 | DCDTI Field Manual Vol. IV: Load-Bearing Office Supplies | `bgi-field-manual-vol4` | Standard catalogue item | A thick government pocket manual with the **DCDTI seal** on the cover; binder clips and rubber bands nearby | Uses the DCDTI seal |
| 9 | FY2014 Year-End Surplus Silver Tape Crate (Holiday Clearance) | `bgi-fy2014-surplus-crate` | Hook for the *Christmas Special* challenge; **hidden** from the catalogue | A wooden surplus crate of metallic tape rolls with ceremonial safety scissors and a faded "FY2014" stencil | Only seen once a player finds it, but still needed |
| 10 | Form 99-HAZ Self-Heating Pothole Patch Kit (Recalled) | `bgi-99haz-patch-kit` | Hook for the *Leaked Unsafe Product* challenge; **hidden** from the catalogue | A hazard-striped patch kit box with a "RECALLED" sticker and a faint caramel-coloured drip | Only seen once a player finds it, but still needed |

**Related deliverables:**
- **Optional `bgi-tape-dispenser.stl`:** a printable model of product #2. Until it exists, the config points at upstream's `JuiceShop.stl` so the challenge still works.
- **Leaked memo for challenge #10:** already written: `overlays/bgi-portal/ftp/bgi-safety-memo-2019-02-99haz.md`, marked as simulated CUI (see `docs/dspm-cui-fixture.md`). No design work is needed; a DCDTI/BGI letterhead PDF version is optional.

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 12 | **Recycle page images** | `application.recyclePage.topProductImage` / `.bottomProductImage` | "Request recycling box" page | 300×333 JPG | 2 images, 9:10 | e.g. "Used Tape Core Return Program". Still the upstream fruit images until replaced. |
| 13 | **Deluxe membership art** | *Hard-coded:* `images/deluxe/*` | Deluxe Membership page | 720×720 PNG | Square 720×720 PNGs, same filenames | Rebrand as "Red-Tape Bypass Express Pass". Mechanism B. |
| 14 | **Currency name** | `application.altcoinName` | Wallet and crypto page text | `Juicycoin` | Set to `TapeCoin` | Text only. |

### 4. Photo wall & characters

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 15 | **Photo wall** | `memories[]` | `/#/photo-wall` | Mixed photos | Square-ish photos (any size; shown as cards) | **Keep `favorite-hiking-place.png` and `IMG_4253.jpg`** or rewrite their challenge answers: the geo-stalking challenges depend on what's visible in those images. Others can become "citizen-submitted pothole photos". |
| 16 | **Chatbot avatar** | `application.chatBot.avatar` | Support chat page | `JuicyChatBot.png` 190×328, transparent | Transparent PNG, **portrait ~0.58:1**, 380×656 for 2× | v20 chatbot needs an LLM endpoint (`llmApiUrl`, default local Ollama). Without one the page won't answer. Decide whether to run a small model or treat it as decorative. Name it via `chatBot.name` (e.g. "Tapey the Civic Assistant"). |
| 17 | Hacking-instructor avatar | `hackingInstructor.avatarImage` | Tutorial overlay | `JuicyBot.png` 105×105 | Optional | Low priority: hints and tutorials are disabled in the BGI profile. |
| 18 | Easter-egg planet | `application.easterEggPlanet.*` | Hidden easter-egg page | 2K AVIF texture map | Optional equirectangular 2048×1024 texture | Fun but invisible unless someone solves the easter egg. |

### What can't be changed without a frontend rebuild

- Material component shapes, layout and icon set.
- Brand fonts and exact colours, except through the injected stylesheet (mechanism C).
- Most interface text. `application.name` replaces the main product name, but other wording comes from translation files.

The order-confirmation PDF is **text only** (no logo), so the app name is its only branding.

## Deliverables checklist for the design work

1. **Colour palette (designer's choice):**
   - primary, accent, warn
   - toolbar background and text
   - cookie-consent banner background, text, button and button text
   - link colour

   All as hex, meeting WCAG AA contrast (toolbar text and cookie banner especially). Optional brand font (web-licensed, WOFF2).
2. **BGI mark:** vector master (SVG) plus transparent PNGs at 180 px and 600 px tall, in a **full-colour** and a **light/reversed** variant (for the toolbar). File: `bgi-seal.png`.
3. **BGI favicon glyph:** simplified, delivered as `bgi-favicon.ico` (16/32/48/64).
4. **DCDTI seal:** vector master and a video end card (1280×720); plus a 1200×300 BGI welcome banner with DCDTI as the parent sign-off.
5. **Product art:** all 10 products in the table above, each as `-1x/-2x/-3x.avif` plus a `.jpg` fallback, using the exact base names. Product #2 must keep its **EXIF strings**.
6. **About carousel:** 7 × 1200×900 (4:3), exported to 400×300 as `1.jpg`–`7.jpg` (`5.png`).
7. **Deluxe art and recycle-page images**, per the tables above.
8. Optional: chatbot avatar (380×656 transparent), promo video and captions, `bgi-tape-dispenser.stl`.

General rules for all assets:
- Transparent backgrounds for marks.
- No text inside raster images unless it's meant to be part of the art; text doesn't scale and isn't translated.
- Everything is fictional: no real government seals or eagles, and nothing resembling an actual federal emblem.

## Designer brief (copy-paste)

> **Project:** Visual identity and catalogue art for the *BGI Citizen Portal*, a satirical, fictional government self-service web portal. The **Bureau of Good Intentions (BGI)** is part of the equally fictional **Department of Civic Duct Tape & Innovation (DCDTI)**. Tone: earnest-looking civic-government design with deadpan humour: duct tape, rubber stamps, carbon-copy forms, potholes, red tape. It must not resemble any real government seal, eagle, flag or agency branding.
>
> **You choose the colour palette.** Deliver hex values for primary, accent, warn, toolbar background and text, cookie-banner background, text, button and button text, and links. Everything must meet WCAG AA contrast. The portal is an Angular Material web app, and your palette will be applied as CSS overrides.
>
> **Deliverables:**
> 1. **BGI mark** without a wordmark (the portal name appears as text beside it). SVG master + transparent PNGs 180 px and 600 px tall, full-colour and light/reversed variants. It's displayed at only 60 px tall on a coloured toolbar, so it must read clearly at that size.
> 2. **BGI favicon:** a simplified glyph (not the full seal) as `.ico` with 16/32/48/64 px.
> 3. **DCDTI seal:** SVG master, a 1200×300 welcome banner (seal + tagline "Holding Modern Governance Together, One Roll at a Time."), and a 1280×720 end card.
> 4. **10 product images** at a **9:10 portrait ratio** (master 1350×1500), each exported as AVIF at 450×500, 900×1000 and 1350×1500, plus a 300×333 JPG. Use the file names and art direction in the catalogue table. Use one consistent product-photography style, keep ~8% safe margin, and put no prices or product names in the images.
>    - The **3D-printed tape dispenser** image must carry the EXIF strings `OpenSCAD` and `DCDTI-BGI-CPE-CAD` in every exported file.
> 5. **About-page carousel:** 7 images at 4:3 (1200×900 masters, exported 400×300).
> 6. **Deluxe membership art** (720×720) and 2 recycle-page images (9:10).
> 7. Optional: chatbot avatar (portrait, ~380×656, transparent), a short promo video with captions.
