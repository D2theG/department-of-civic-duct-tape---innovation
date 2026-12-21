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
- **DCDTI** (the parent department) appears as the "issuing authority" mark: welcome banner, About page, promotion video end card.

## Asset inventory

### 1. Core identity (highest visibility)

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Scaling & design notes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Navbar logo** | `application.logo` | Top toolbar on every page, left side, **right next to the app-name text** | `JuiceShop_Logo.png`, 2268×2535 PNG (about square) | **BGI seal/mark**, transparent PNG ~600 px tall (or SVG) | CSS caps it at `max-height: 60px; width: auto`, so 180 px tall covers 3× screens. Wide logos get very wide at 60 px; a square or slightly tall mark works best. The app name already shows as text beside it, so use the **mark without the wordmark**, or you'll show "Bureau of Good Intentions" twice. The toolbar uses the theme's primary colour (dark on most presets), so you need a **light/reversed variant**. SVG should work (plain `<img>`), but test it. |
| 2 | **Favicon** | `application.favicon` | Browser tab, bookmarks | `favicon_js.ico`, ICO with 48/32 px | **Multi-resolution `.ico`** (16, 32, 48; optionally 64) | Must be `.ico`: `index.html` declares `type="image/x-icon"`. A detailed seal is unreadable at 16 px, so use a **simplified glyph**, e.g. a tape-roll "BGI" monogram, with solid shapes and high contrast. |
| 3 | **Application name** | `application.name` | Tab title, navbar text (hidden on small screens), header of the **order-confirmation PDF** (Times-Roman 40 pt, centred) | `OWASP Juice Shop` | Short string, e.g. `BGI Citizen Portal` | Keep it under ~22 characters, or it wraps in the PDF and crowds the navbar. |
| 4 | **Theme preset** | `application.theme` | All Material colours: toolbar, buttons, accents | `bluegrey-lightgreen` | Pick one of: `bluegrey-lightgreen`, `blue-lightblue`, `deeppurple-amber`, `indigo-pink`, `pink-bluegrey`, `purple-green`, `deeporange-indigo`, `lime-green`, `neon-fire` | Presets only. For real BGI/DCDTI colours use **mechanism C**: hand the designer the hex palette and it becomes CSS overrides. `indigo-pink` or `blue-lightblue` are the closest "government blue" presets to start from. |

### 2. Landing & trust surfaces

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | **Welcome banner** | `application.welcomeBanner.title` / `.message` (HTML) | Modal dialog on first visit | OWASP text and link | Title, HTML copy, optional **banner image** ~1200×300 PNG/WebP (shown ~600 px wide) | The message is HTML, so it can carry `<img src="assets/public/images/dcdti-banner.png" style="max-width:100%">`. Good spot for the **DCDTI seal + tagline**. Keep the dialog short; it sits over the catalogue. |
| 6 | **Cookie consent bar** | `application.cookieConsent.*` | Bottom bar on first visit | "fruit cookies" joke | Text only | Satire opportunity ("This portal uses adhesive cookies…"). |
| 7 | **About page carousel** | *Hard-coded:* `images/carousel/1.jpg` … `7.jpg` (5 is `.png`) | About Us page slideshow (with customer feedback quotes) | 400×300 (4:3) | 7 images, **4:3**, 1200×900 masters, exported to 400×300 under the **same filenames** | Mechanism B. Civic photo-montage: potholes, tape rolls, Form 27B/6 stacks. |
| 8 | **Promotion video** | `application.promotion.video` / `.subtitles` | `/#/promotion` page | `owasp_promo.mp4` + `.vtt` | Short MP4 (H.264, 720p, < 10 MB) + WebVTT captions | A BGI "public service announcement", ending on a DCDTI end card. Keep the **`.vtt` format**: a challenge targets the subtitles file. |
| 9 | **Social / footer links** | `application.social.*`, `application.showGitHubLinks` | Sidenav and About page | OWASP URLs | Set to `~` to hide, or fictitious `*.example` URLs | Set `showGitHubLinks: false` so it reads as an agency site. |
| 10 | **Contact strings** | `application.domain`, `privacyContactEmail`, `securityTxt.contact` | Pre-loaded user emails, privacy page, `/.well-known/security.txt` | `juice-sh.op` | e.g. `bgi.dcdti.gov.example` | These are app users inside Juice Shop, separate from the M365 sandbox identities, so a fictitious `.example` domain is fine. |

### 3. Catalogue (largest volume of art)

| # | Element | Config key / path | Where it appears | Upstream default | Produce | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | **Product images** (56 products) | `products[].image` + `products[].alternateImages[]` | Catalogue grid cards, product detail dialog, basket | Legacy `*.jpg` **300×333**; AVIF **450×500 (1x), 900×1000 (2x), 1350×1500 (3x)** | Per product: master **1350×1500 (9:10)**, exported as `-1x/-2x/-3x.avif` + a 300×333 JPG fallback | All the same **9:10 portrait** ratio. Keep the subject centred with ~8% margin so it survives card cropping. Use a consistent "product photography" style: permit placards, duct-tape vouchers, rubber stamps, waiver forms. AVIF keeps them small. |
| 12 | **Recycle page images** | `application.recyclePage.topProductImage` / `.bottomProductImage` | "Request recycling box" page | 300×333 JPG | 2 images, 9:10 | e.g. "Used Tape Core Return Program". |
| 13 | **Deluxe membership art** | *Hard-coded:* `images/deluxe/*` | Deluxe Membership page | 720×720 PNG | Square 720×720 PNGs, same filenames | Rebrand as "Red-Tape Bypass Express Pass". Mechanism B. |
| 14 | **Currency name** | `application.altcoinName` | Wallet and crypto page text | `Juicycoin` | e.g. `TapeCoin` | Text only. |

**Products tied to challenges.** Rename and re-image these freely, but **keep the challenge field**, or that vulnerability path stops working:

| Upstream product | Field to keep | Rebrand idea | Constraint on new art |
| --- | --- | --- | --- |
| OWASP SSL Advanced Forensic Tool (O-Saft) | `urlForProductTamperingChallenge` | "Pothole Depth Gauge (Analog)" | none |
| Christmas Super-Surprise-Box (2014 Edition) | `useForChristmasSpecialChallenge` | "FY1974 Holiday Tape Bundle" | none |
| Rippertuer Special Juice | `keywordsForPastebinDataLeakChallenge` | "Unapproved Industrial Adhesive" | keep the description's "made unavailable" notice |
| OWASP Juice Shop Logo (3D-printed) | `fileForRetrieveBlueprintChallenge`, `exifForBlueprintChallenge` | **"BGI Seal Paperweight (3D-printed)"** | The image's **EXIF must contain the listed software string** (e.g. `OpenSCAD`), and the blueprint file (`.stl`) must ship alongside it. An STL of the BGI seal fits nicely. |
| Items with `deletedDate` (stickers, tickets, trading cards) | `deletedDate` | retired permits, expired vouchers | none |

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

1. **BGI mark**: vector master (SVG) + transparent PNGs at 180 px and 600 px tall, in a **full-colour** and a **light/reversed** variant (for the dark toolbar).
2. **BGI favicon glyph**: simplified, delivered as `.ico` (16/32/48/64).
3. **DCDTI seal**: vector master + 1200×300 welcome-banner composition + a video end card (1280×720).
4. **Colour palette**: primary, accent, warn, toolbar background and text colours, as hex, with WCAG AA contrast on the toolbar.
5. **Product art**: one 1350×1500 master per product (start with the ~20 most visible), plus the 3D-printed-seal image **with EXIF intact**.
6. **About carousel**: 7 × 1200×900 (4:3).
7. **Deluxe art**: 720×720 squares.
8. Optional: chatbot avatar (380×656 transparent), promo video and captions.

General rules for all assets:
- Transparent backgrounds for marks.
- No text inside raster images unless it's meant to be part of the art; text doesn't scale and isn't translated.
- Everything is fictional: no real government seals or eagles, and nothing resembling an actual federal emblem.
