#!/usr/bin/env python3
"""Build the BGI / DCDTI brand masters (SVG) for the BGI Citizen Portal.

Every SVG this writes is self-contained: lettering is converted to outlines
from Inter (SIL Open Font License), so the files render the same everywhere
and ship no font. Raster exports (PNG, ICO, AVIF, JPG) are made from these
masters by export.py.

    pip install fonttools
    python3 design/brand/build_brand.py

Output: design/brand/svg/*.svg
"""

from __future__ import annotations

import math
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "svg"
INTER = Path("/usr/share/fonts/opentype/inter")

# --- Palette (see palette.md) -------------------------------------------------
NAVY = "#1E3A5F"        # Bureau Navy: primary, toolbar
NAVY_DEEP = "#142942"   # shadows on navy
AMBER = "#F2B33D"       # Permit Amber: accent, tape core
AMBER_DEEP = "#C98A17"
RED = "#B3261E"         # Red Tape: warn, stamps
SILVER = "#B9C0C8"      # Tape Silver
SILVER_LIGHT = "#DDE2E7"
SILVER_DARK = "#7B8590"
PAPER = "#F7F2E6"       # Carbon Paper: light backgrounds
MARBLE = "#ECE7DB"
INK = "#1B1F24"
SLATE = "#4A5563"
WHITE = "#FFFFFF"


# --- Lettering → outlines ------------------------------------------------------
class Face:
    def __init__(self, filename: str):
        self.font = TTFont(INTER / filename)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.hmtx = self.font["hmtx"]

    def _name(self, ch: str) -> str:
        return self.cmap.get(ord(ch), self.cmap[ord("?")])

    def adv(self, ch: str, size: float) -> float:
        return self.hmtx[self._name(ch)][0] * size / self.upm

    def width(self, text: str, size: float, track: float = 0) -> float:
        return sum(self.adv(c, size) + track for c in text) - track

    def _glyph(self, ch: str, t: Transform) -> str:
        pen = SVGPathPen(self.glyphs)
        self.glyphs[self._name(ch)].draw(TransformPen(pen, t))
        return pen.getCommands()

    def line(self, text: str, x: float, y: float, size: float, fill: str,
             track: float = 0, anchor: str = "start", extra: str = "") -> str:
        """One line of text as a <path>, baseline at y."""
        w = self.width(text, size, track)
        x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        s = size / self.upm
        d = []
        for c in text:
            d.append(self._glyph(c, Transform().translate(x0, y).scale(s, -s)))
            x0 += self.adv(c, size) + track
        return f'<path d="{" ".join(d)}" fill="{fill}" {extra}/>'

    def arc(self, text: str, cx: float, cy: float, r: float, size: float,
            fill: str, track: float = 0, bottom: bool = False) -> str:
        """Text centred on the top of a circle (clockwise), or on the bottom
        reading left to right. r is the baseline radius."""
        s = size / self.upm
        total = self.width(text, size, track) / r
        a = -total / 2
        d = []
        for c in text:
            adv = self.adv(c, size)
            mid = a + (adv / 2) / r
            if bottom:
                px, py, rot = cx + r * math.sin(mid), cy + r * math.cos(mid), -mid
            else:
                px, py, rot = cx + r * math.sin(mid), cy - r * math.cos(mid), mid
            t = (Transform().translate(px, py).rotate(rot).scale(s, -s)
                 .translate(-self.hmtx[self._name(c)][0] / 2, 0))
            d.append(self._glyph(c, t))
            a += (adv + track) / r
        return f'<path d="{" ".join(d)}" fill="{fill}"/>'


XB = Face("Inter-ExtraBold.otf")
BOLD = Face("Inter-Bold.otf")
SEMI = Face("Inter-SemiBold.otf")
ITAL = Face("Inter-MediumItalic.otf")
BLACK = Face("Inter-Black.otf")


def svg(w: float, h: float, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')


def zigzag(x0: float, x1: float, y: float, teeth: int, depth: float) -> str:
    """Points of a torn tape edge from x0 to x1 (as 'x,y' pairs)."""
    pts = []
    step = (x1 - x0) / teeth
    for i in range(teeth + 1):
        pts.append(f"{x0 + i * step:.1f},{y + (depth if i % 2 else 0):.1f}")
    return " ".join(pts)


HEART = ("M0,12 C-4,8.5 -16,1.5 -16,-6 C-16,-12 -11.5,-15.5 -7,-15.5 "
         "C-3.5,-15.5 -1.2,-13 0,-10.5 C1.2,-13 3.5,-15.5 7,-15.5 "
         "C11.5,-15.5 16,-12 16,-6 C16,1.5 4,8.5 0,12 Z")


# --- BGI mark ----------------------------------------------------------------
def tape_roll(cx: float, cy: float, R: float, core: float, heart_scale: float,
              uid: str, silver: str = SILVER, light: str = SILVER_LIGHT,
              dark: str = SILVER_DARK, core_fill: str = AMBER) -> str:
    """A roll of civic tape seen end-on; the hole in the core is a heart."""
    return f'''
<mask id="hole-{uid}" maskUnits="userSpaceOnUse">
  <rect x="{cx - R - 2}" y="{cy - R - 2}" width="{2 * R + 4}" height="{2 * R + 4}" fill="#fff"/>
  <path d="{HEART}" transform="translate({cx} {cy + 1.5 * heart_scale}) scale({heart_scale})" fill="#000"/>
</mask>
<g mask="url(#hole-{uid})">
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="{silver}"/>
  <circle cx="{cx}" cy="{cy}" r="{R * 0.80}" fill="none" stroke="{light}" stroke-width="{R * 0.07:.2f}"
          stroke-dasharray="{R * 1.25:.1f} {R * 4:.1f}" stroke-dashoffset="{R * 2.85:.1f}" stroke-linecap="round"/>
  <circle cx="{cx}" cy="{cy}" r="{R * 0.62}" fill="none" stroke="{light}" stroke-width="{R * 0.04:.2f}"
          stroke-dasharray="{R * 0.6:.1f} {R * 4:.1f}" stroke-dashoffset="{R * 2.3:.1f}" stroke-linecap="round"/>
  <circle cx="{cx}" cy="{cy}" r="{R - R * 0.03}" fill="none" stroke="{dark}" stroke-width="{R * 0.06:.2f}" opacity=".55"/>
  <circle cx="{cx}" cy="{cy}" r="{core}" fill="{core_fill}"/>
  <circle cx="{cx}" cy="{cy}" r="{core}" fill="none" stroke="{dark}" stroke-width="{R * 0.05:.2f}" opacity=".6"/>
</g>'''


def roll_with_tail(uid: str) -> str:
    """The BGI roll with its tape peeling off the bottom and running out to
    the right, torn at the end. Drawn on the mark's 200×200 grid."""
    cx, cy, R = 82, 90, 52
    yt, yb, x1 = cy + R - 20, cy + R + 6, 170
    torn = " ".join(f"{x1 - (6 if i % 2 else 0)},{yt + i * (yb - yt) / 4:.1f}" for i in range(5))
    tail = (f'<polygon points="{cx},{yt} {torn} {cx},{yb}" fill="{SILVER}"/>'
            f'<polygon points="{cx},{yb - 5} {x1 - 4},{yb - 5} {x1 - 6},{yb} {cx},{yb}" fill="{SILVER_DARK}"/>'
            f'<line x1="{cx + 30}" y1="{yt + 4}" x2="{x1 - 14}" y2="{yt + 4}" stroke="{SILVER_LIGHT}" stroke-width="2.4" stroke-linecap="round"/>')
    return tail + tape_roll(cx, cy, R, 25, 0.95, uid)


def bgi_mark(variant: str) -> str:
    """variant: 'color' (navy disc, for light backgrounds) or 'reversed'
    (no disc, for the navy toolbar). 200×200, no wordmark."""
    ring = f'<circle cx="100" cy="100" r="90" fill="none" stroke="{AMBER}" stroke-width="6"/>'
    disc = f'<circle cx="100" cy="100" r="98" fill="{NAVY}"/>' if variant == "color" else ""
    return svg(200, 200, disc + ring + roll_with_tail(variant), "Bureau of Good Intentions mark")


def bgi_favicon() -> str:
    """Simplified glyph for 16–64 px: navy tile, silver roll, heart hole."""
    body = (f'<rect width="64" height="64" rx="13" fill="{NAVY}"/>'
            f'<mask id="h" maskUnits="userSpaceOnUse"><rect width="64" height="64" fill="#fff"/>'
            f'<path d="{HEART}" transform="translate(32 33.2) scale(.78)" fill="#000"/></mask>'
            f'<g mask="url(#h)"><circle cx="32" cy="32" r="26" fill="{SILVER_LIGHT}"/>'
            f'<circle cx="32" cy="32" r="16.5" fill="{AMBER}"/></g>')
    return svg(64, 64, body, "BGI")


def bgi_seal() -> str:
    """Full BGI seal with lettering, for print, About page and stickers."""
    c = 200
    body = (f'<circle cx="{c}" cy="{c}" r="198" fill="{NAVY}"/>'
            f'<circle cx="{c}" cy="{c}" r="190" fill="none" stroke="{AMBER}" stroke-width="4"/>'
            f'<circle cx="{c}" cy="{c}" r="138" fill="none" stroke="{AMBER}" stroke-width="4"/>'
            + XB.arc("BUREAU OF GOOD INTENTIONS", c, c, 154, 25, WHITE, track=2.2)
            + XB.arc("MEANING WELL SINCE FY 1974", c, c, 174, 19, SILVER_LIGHT, track=2.4, bottom=True)
            + "".join(f'<circle cx="{c + 164 * s}" cy="{c - 4}" r="6" fill="{AMBER}"/>' for s in (-1, 1))
            + f'<g transform="translate({c - 100 * 1.22} {c - 100 * 1.22}) scale(1.22)">'
            + roll_with_tail("seal") + '</g>')
    return svg(400, 400, body, "Seal of the Bureau of Good Intentions")


# --- DCDTI seal ---------------------------------------------------------------
def tape_strip(x: float, y: float, length: float, width: float, angle: float) -> str:
    """A strip of silver tape with torn ends, centred on (x, y)."""
    h = length / 2
    w = width / 2
    left = " ".join(f"{-h + (2.5 if i % 2 else 0):.1f},{-w + i * width / 6:.1f}" for i in range(7))
    right = " ".join(f"{h - (2.5 if i % 2 else 0):.1f},{w - i * width / 6:.1f}" for i in range(7))
    return (f'<g transform="translate({x} {y}) rotate({angle})">'
            f'<polygon points="{left} {right}" fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<line x1="{-h + 6}" y1="{-w * 0.35}" x2="{h - 6}" y2="{-w * 0.35}" stroke="{SILVER_LIGHT}" stroke-width="2"/>'
            f'</g>')


def deco_bridge(c: float, stroke: str = NAVY) -> str:
    """An art deco suspension bridge whose main cables are duct tape,
    with a deco sunburst rising behind it."""
    deck_t, deck_b, water = 230, 239, 272
    top = 126                                  # cable saddle height
    towers = (142, 258)

    def quad(p0, p1, p2, n):
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]))
        return pts

    anchor_r = 12                              # a tape roll anchors each cable end
    anchors = ((76, deck_t - anchor_r), (324, deck_t - anchor_r))
    over = 5                                   # cables cross over the tower wraps
    spans = [(anchors[0], (104, 196), (towers[0] + over, top + 1)),
             ((towers[0] - over, top + 1), (c, 318), (towers[1] + over, top + 1)),
             ((towers[1] - over, top + 1), (296, 196), anchors[1])]

    def torn_end(end, ctrl, w=8.5, teeth=4):
        """A ripped end on a tape cable, laid over the tower wrap."""
        dx, dy = end[0] - ctrl[0], end[1] - ctrl[1]
        k = math.hypot(dx, dy)
        dx, dy = dx / k, dy / k
        nx, ny = -dy, dx
        pts = [(end[0] - dx * 2 + nx * w / 2, end[1] - dy * 2 + ny * w / 2)]
        for i in range(teeth + 1):
            off = w / 2 - i * w / teeth
            ext = 3.2 if i % 2 else 0.6
            pts.append((end[0] + nx * off + dx * ext, end[1] + ny * off + dy * ext))
        pts.append((end[0] - dx * 2 - nx * w / 2, end[1] - dy * 2 - ny * w / 2))
        return (f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" '
                f'fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="1.4" stroke-linejoin="round"/>')

    tips = "".join(torn_end(p2, p1) for p0, p1, p2 in spans[:2]) + \
        "".join(torn_end(p0, p1) for p0, p1, p2 in spans[1:])
    cable_d = " ".join(f"M{a[0]},{a[1]} Q{m[0]},{m[1]} {b[0]},{b[1]}" for a, m, b in spans)
    hangers = []
    for sp in spans:
        for x, y in quad(*sp, 14)[1:-1]:
            if all(abs(x - tx) > 14 for tx in towers) and y < deck_t - 3 and 88 < x < 312:
                hangers.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{deck_t}"/>')

    rays = "".join(
        f'<line x1="{c}" y1="{deck_t}" x2="{c + 150 * math.cos(math.radians(a)):.1f}" '
        f'y2="{deck_t - 150 * math.sin(math.radians(a)):.1f}"/>'
        for a in range(18, 163, 12))
    sun = (f'<clipPath id="field"><circle cx="{c}" cy="{c}" r="139"/></clipPath>'
           f'<clipPath id="sky"><rect x="0" y="0" width="400" height="{deck_t}"/></clipPath>'
           f'<g clip-path="url(#field)"><g clip-path="url(#sky)"><g stroke="{AMBER}" stroke-width="9" opacity=".35">{rays}</g>'
           f'<circle cx="{c}" cy="{deck_t}" r="44" fill="{AMBER}" opacity=".55"/>'
           f'<circle cx="{c}" cy="{deck_t}" r="30" fill="{AMBER}" opacity=".7"/></g></g>')

    def tower(x):
        # Stepped (ziggurat) crown, fluted shaft, two portals.
        w = 26
        steps = [(top - 16, 8), (top - 8, 14), (top, 20), (top + 8, w)]
        crown = "".join(f'<rect x="{x - sw_ / 2}" y="{y}" width="{sw_}" height="{9 if i < 3 else water - y}" />'
                        for i, (y, sw_) in enumerate(steps))
        portals = (f'<path d="M{x - 7},{top + 64} v-22 l7,-8 l7,8 v22 z" fill="{PAPER}"/>'
                   f'<path d="M{x - 7},{deck_t - 4} v-30 l7,-8 l7,8 v30 z" fill="{PAPER}"/>')
        flutes = (f'<line x1="{x - 9}" y1="{top + 14}" x2="{x - 9}" y2="{water - 4}" stroke-width="1.4" opacity=".6"/>'
                  f'<line x1="{x + 9}" y1="{top + 14}" x2="{x + 9}" y2="{water - 4}" stroke-width="1.4" opacity=".6"/>')
        return crown + portals + flutes

    water_lines = "".join(
        f'<path d="M{x0},{y} q10,-6 20,0 t20,0 t20,0 t20,0 t20,0 t20,0" fill="none" stroke="{stroke}" '
        f'stroke-width="2.4" stroke-linecap="round" opacity="{o}"/>'
        for x0, y, o in ((80, 284, 1), (200, 284, 1), (140, 298, .55)))
    return f"""
{sun}
<g stroke="{stroke}" stroke-width="1.6" opacity=".8">{"".join(hangers)}</g>
<g stroke="{stroke}" stroke-width="3" stroke-linejoin="round" fill="{MARBLE}">{tower(towers[0])}{tower(towers[1])}</g>
<rect x="56" y="{deck_t}" width="288" height="{deck_b - deck_t}" fill="{NAVY}"/>
<line x1="56" y1="{deck_b + 4}" x2="344" y2="{deck_b + 4}" stroke="{stroke}" stroke-width="1.6" stroke-dasharray="6 4"/>
{tape_strip(towers[0], top - 2, 30, 13, 0)}{tape_strip(towers[1], top - 2, 30, 13, 0)}
<path d="{cable_d}" fill="none" stroke="{SILVER_DARK}" stroke-width="8.5"/>
<path d="{cable_d}" fill="none" stroke="{SILVER}" stroke-width="5.5"/>
<path d="{cable_d}" fill="none" stroke="{SILVER_LIGHT}" stroke-width="1.4" transform="translate(0 -1.2)"/>
{tips}
{"".join(
    f'<circle cx="{x}" cy="{y}" r="{anchor_r}" fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="2"/>'
    f'<circle cx="{x}" cy="{y}" r="5.5" fill="{AMBER}" stroke="{SILVER_DARK}" stroke-width="1.2"/>'
    f'<circle cx="{x}" cy="{y}" r="2.8" fill="{NAVY}"/>'
    for x, y in anchors)}
{water_lines}"""

def dcdti_seal() -> str:
    c = 200
    roll_dot = lambda x: (f'<circle cx="{x}" cy="{c - 5}" r="8" fill="{SILVER}"/>'
                          f'<circle cx="{x}" cy="{c - 5}" r="3.2" fill="{NAVY}"/>')
    body = (f'<circle cx="{c}" cy="{c}" r="198" fill="{NAVY}"/>'
            f'<circle cx="{c}" cy="{c}" r="191" fill="none" stroke="{SILVER}" stroke-width="3"/>'
            f'<circle cx="{c}" cy="{c}" r="142" fill="{PAPER}" stroke="{SILVER}" stroke-width="5"/>'
            + XB.arc("DEPARTMENT OF CIVIC DUCT TAPE", c, c, 157, 22.5, WHITE, track=1.4)
            + XB.arc("& INNOVATION · EST. FY 1974", c, c, 176, 19, SILVER_LIGHT, track=2.2, bottom=True)
            + roll_dot(c - 166) + roll_dot(c + 166)
            + deco_bridge(c)
            + BOLD.line("ONE ROLL AT A TIME", c, c + 121, 11.5, NAVY, track=1.6, anchor="middle"))
    return svg(400, 400, body, "Seal of the Department of Civic Duct Tape and Innovation")


def strip_inline_svg(s: str) -> str:
    """The inner markup of a generated SVG, for nesting."""
    return s[s.index("</title>") + 8: s.rindex("</svg>")]


def nest(src: str, x: float, y: float, size: float, native: float = 400) -> str:
    k = size / native
    return f'<g transform="translate({x} {y}) scale({k})">{strip_inline_svg(src)}</g>'


def stamp(text: str, x: float, y: float, angle: float, size: float, color: str = RED) -> str:
    w = XB.width(text, size, size * 0.12) + size * 1.2
    h = size * 1.9
    return (f'<g transform="translate({x} {y}) rotate({angle})" opacity=".88">'
            f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="{size * .25}" fill="none" stroke="{color}" stroke-width="{size * .14}"/>'
            f'<rect x="{-w / 2 + size * .22}" y="{-h / 2 + size * .22}" width="{w - size * .44}" height="{h - size * .44}" rx="{size * .15}" fill="none" stroke="{color}" stroke-width="{size * .05}"/>'
            + XB.line(text, 0, size * 0.36, size, color, track=size * 0.12, anchor="middle")
            + '</g>')


def welcome_banner(bgi: str, dcdti: str) -> str:
    """1200×300 welcome-dialog banner: the Bureau leads with its own seal;
    the Department signs off small, as the parent authority."""
    W, H = 1200, 300
    rules = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#E4DCC8" stroke-width="1"/>'
                    for y in range(28, H, 28))
    body = (f'<rect width="{W}" height="{H}" fill="{PAPER}"/>{rules}'
            f'<rect x="0" y="{H - 14}" width="{W}" height="14" fill="{NAVY}"/>'
            f'<rect x="0" y="{H - 20}" width="{W}" height="6" fill="{AMBER}"/>'
            + nest(bgi, 34, 24, 240)
            + BOLD.line("OFFICIAL CITIZEN SELF-SERVICE PORTAL", 310, 78, 18, SLATE, track=2.6)
            + XB.line("Bureau of Good Intentions", 306, 146, 58, NAVY, track=-0.6)
            + ITAL.line("Meaning Well Since Fiscal Year 1974.", 310, 190, 24, SLATE)
            + f'<line x1="310" y1="212" x2="820" y2="212" stroke="#D6CCB5" stroke-width="2"/>'
            + nest(dcdti, 310, 222, 46)
            + SEMI.line("A bureau of the", 366, 240, 13, SLATE)
            + BOLD.line("DEPARTMENT OF CIVIC DUCT TAPE & INNOVATION", 366, 260, 12.5, NAVY, track=1.6)
            + tape_strip(1150, 30, 190, 40, 38)
            + stamp("EST. 11 MONTHS BEFORE HQ", 1010, 238, -7, 17))
    return svg(W, H, body, "Bureau of Good Intentions, a bureau of the Department of Civic Duct Tape and Innovation")


def end_card(seal: str) -> str:
    """1280×720 end card for the promotion video."""
    W, H = 1280, 720
    body = (f'<rect width="{W}" height="{H}" fill="{NAVY}"/>'
            f'<rect x="0" y="{H - 18}" width="{W}" height="18" fill="{AMBER}"/>'
            + nest(seal, W / 2 - 170, 70, 340)
            + SEMI.line("Holding Modern Governance Together, One Roll at a Time.", W / 2, 506, 34, WHITE, anchor="middle")
            + BOLD.line("A PUBLIC SERVICE ANNOUNCEMENT OF THE BUREAU OF GOOD INTENTIONS", W / 2, 560, 16, SILVER, track=2.4, anchor="middle")
            + BOLD.line("THIS AGENCY IS FICTIONAL · OMB PUBLICATION 00-DUCT, REV. 47", W / 2, 640, 13, "#8FA0B5", track=2.0, anchor="middle"))
    return svg(W, H, body, "Department of Civic Duct Tape and Innovation end card")


# --- Product art style samples (9:10, 1350×1500) -------------------------------
def product_stage(content: str, title: str) -> str:
    W, H = 1350, 1500
    body = f'''
<defs>
  <radialGradient id="bg" cx="50%" cy="42%" r="70%">
    <stop offset="0" stop-color="#FBF8F1"/><stop offset="1" stop-color="#E6E0D2"/>
  </radialGradient>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{content}'''
    return svg(W, H, body, title)


def roll_3q(cx: float, cy: float, R: float, depth: float, uid: str) -> str:
    """A tape roll lying flat, seen from above at three-quarters."""
    ry = R * 0.42
    ri, riy = R * 0.52, R * 0.52 * 0.42
    return f'''
<g>
  <ellipse cx="{cx + 18}" cy="{cy + depth + 26}" rx="{R * 1.05}" ry="{ry * 1.1}" fill="#5B4F3A" opacity=".28" filter="url(#soft)"/>
  <path d="M{cx - R},{cy} v{depth} a{R},{ry} 0 0 0 {2 * R},0 v{-depth} z" fill="{SILVER_DARK}"/>
  <path d="M{cx - R * .55},{cy + ry * .84} v{depth}" stroke="#A3ACB6" stroke-width="10" opacity=".7"/>
  <path d="M{cx - R * .35},{cy + ry * .94} v{depth}" stroke="#A3ACB6" stroke-width="4" opacity=".6"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{R}" ry="{ry}" fill="{SILVER}"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{R * .82}" ry="{ry * .82}" fill="none" stroke="{SILVER_LIGHT}" stroke-width="4" opacity=".9"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{R * .68}" ry="{ry * .68}" fill="none" stroke="{SILVER_LIGHT}" stroke-width="2.5" opacity=".7"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{ri + 16}" ry="{riy + 7}" fill="{AMBER}"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{ri}" ry="{riy}" fill="#D8CDB4"/>
  <path d="M{cx - ri},{cy} a{ri},{riy} 0 0 1 {2 * ri},0 v{depth * .5} a{ri},{riy} 0 0 0 {-2 * ri},0 z" fill="{AMBER_DEEP}" opacity=".85"/>
</g>'''


def product_form_27b6() -> str:
    """Sample 1: Form 27B/6 requisition (single roll)."""
    lines = "".join(f'<rect x="120" y="{y}" width="{w}" height="14" rx="4" fill="#C9C2B2"/>'
                    for y, w in ((330, 560), (380, 610), (430, 520), (480, 590), (530, 470), (640, 600), (690, 540)))
    boxes = "".join(f'<rect x="{x}" y="770" width="70" height="56" fill="none" stroke="#B5AE9E" stroke-width="4"/>'
                    for x in (120, 205, 290, 375))
    form = f'''
<g transform="translate(270 300) rotate(-7)">
  <rect x="28" y="34" width="820" height="1040" rx="8" fill="#5B4F3A" opacity=".25" filter="url(#soft)"/>
  <rect x="18" y="16" width="820" height="1040" rx="6" fill="#F3D9DE"/>
  <rect x="9" y="8" width="820" height="1040" rx="6" fill="#DCE9F3"/>
  <rect x="0" y="0" width="820" height="1040" rx="6" fill="#FFFDF7" stroke="#DDD4C1" stroke-width="3"/>
  <rect x="0" y="0" width="820" height="150" rx="6" fill="{NAVY}"/>
  {BLACK.line("27B/6", 60, 112, 84, WHITE, track=2)}
  {BOLD.line("STANDARD FORM · REV. 47", 760, 74, 22, SILVER_LIGHT, track=2.2, anchor="end")}
  {BOLD.line("REQUISITION", 760, 110, 22, AMBER, track=2.2, anchor="end")}
  <rect x="0" y="150" width="820" height="12" fill="{AMBER}"/>
  {lines}{boxes}
  <path d="M480,940 c40,-38 70,10 110,-24 s60,12 96,-10" fill="none" stroke="#2C3E66" stroke-width="5" stroke-linecap="round"/>
  <line x1="460" y1="960" x2="740" y2="960" stroke="#B5AE9E" stroke-width="4"/>
  <g transform="translate(250 900) rotate(-14)" opacity=".82">
    <circle r="112" fill="none" stroke="{RED}" stroke-width="10"/>
    <circle r="92" fill="none" stroke="{RED}" stroke-width="4"/>
    {XB.arc("RECEIVED", 0, 0, 66, 30, RED, track=5)}
    {XB.arc("PENDING", 0, 0, 86, 26, RED, track=5, bottom=True)}
    {BLACK.line("FY27", 0, 16, 46, RED, anchor="middle")}
  </g>
</g>'''
    return product_stage(form + roll_3q(815, 700, 230, 120, "a"),
                         "Form 27B/6 requisition with one roll of civic tape")


def hardhat(cx: float, cy: float) -> str:
    return f'''
<g>
  <ellipse cx="{cx + 20}" cy="{cy + 290}" rx="470" ry="80" fill="#5B4F3A" opacity=".3" filter="url(#soft)"/>
  <path d="M{cx - 470},{cy + 230} q470,-120 940,0 q-10,60 -60,70 q-410,-70 -820,0 q-50,-10 -60,-70 z" fill="{AMBER_DEEP}"/>
  <path d="M{cx - 350},{cy + 200} c-10,-330 150,-470 350,-470 s360,140 350,470 q-350,-90 -700,0 z" fill="{AMBER}"/>
  <path d="M{cx - 40},{cy - 268} q40,-6 80,0 l14,440 q-54,-8 -108,0 z" fill="#FFC85C" opacity=".9"/>
  <path d="M{cx - 260},{cy - 40} c30,-130 110,-200 190,-214" fill="none" stroke="#FFE3A3" stroke-width="22" stroke-linecap="round" opacity=".55"/>
  <path d="M{cx + 120},{cy + 120} l40,-18 M{cx + 200},{cy + 60} l26,-30 M{cx - 210},{cy + 150} l32,-8" stroke="#B07812" stroke-width="5" stroke-linecap="round"/>
</g>'''


def product_hardhat(mark: str) -> str:
    """Sample 2: commemorative hardhat sticker (uses the BGI mark)."""
    cx, cy = 675, 760
    decal = (f'<g transform="translate({cx + 20} {cy - 40}) rotate(6)">'
             f'<circle r="190" fill="#FFFFFF" opacity=".95"/>'
             f'<g transform="translate(-180 -180) scale(1.8)">{strip_inline_svg(mark)}</g>'
             f'<path d="M-150,-80 a190,190 0 0 1 110,-100" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" opacity=".6"/>'
             f'</g>')
    return product_stage(hardhat(cx, cy) + decal, "Commemorative hardhat sticker with the BGI mark")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    mark_color = bgi_mark("color")
    seal = dcdti_seal()
    bgi_full = bgi_seal()
    files = {
        "bgi-mark-color.svg": mark_color,
        "bgi-mark-reversed.svg": bgi_mark("reversed"),
        "bgi-favicon.svg": bgi_favicon(),
        "bgi-seal-full.svg": bgi_full,
        "dcdti-seal.svg": seal,
        "bgi-welcome-banner.svg": welcome_banner(bgi_full, seal),
        "dcdti-end-card.svg": end_card(seal),
        "product-bgi-form-27b6-requisition.svg": product_form_27b6(),
        "product-bgi-hardhat-sticker.svg": product_hardhat(mark_color),
    }
    from products import PRODUCTS  # imports this module's helpers
    for base, draw in PRODUCTS.items():
        files[f"product-{base}.svg"] = draw()
    import scenes
    for name, draw in scenes.CAROUSEL.items():
        files[f"carousel-{name.split('.')[0]}.svg"] = draw()
    files["deluxe-blankBoxes.svg"] = scenes.deluxe_boxes()
    files["bgi-tapie.svg"] = scenes.tapie()
    for base, draw in scenes.RECYCLE.items():
        files[f"recycle-{base}.svg"] = draw()
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", (OUT / name).relative_to(HERE))


if __name__ == "__main__":
    main()
