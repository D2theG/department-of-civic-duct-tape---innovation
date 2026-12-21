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


def bgi_mark(variant: str) -> str:
    """variant: 'color' (navy disc, for light backgrounds) or 'reversed'
    (no disc, for the navy toolbar). 200×200, no wordmark."""
    cx, cy, R = 93, 90, 56
    tail_l, tail_r = cx + R - 27, cx + R
    tail = (f'<polygon points="{tail_l},{cy} {tail_r},{cy} '
            f'{zigzag(tail_r, tail_l, 168, 4, 6)}" fill="{SILVER_DARK}"/>'
            f'<polygon points="{tail_l},{cy} {tail_r - 6},{cy} '
            f'{tail_r - 6},164 {tail_l},164" fill="{SILVER}"/>')
    ring = f'<circle cx="100" cy="100" r="90" fill="none" stroke="{AMBER}" stroke-width="6"/>'
    disc = f'<circle cx="100" cy="100" r="98" fill="{NAVY}"/>' if variant == "color" else ""
    body = disc + ring + tail + tape_roll(cx, cy, R, 27, 1.0, variant)
    return svg(200, 200, body, "Bureau of Good Intentions mark")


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
            + f'<g transform="translate({c - 93 * 1.25} {c - 92 * 1.25}) scale(1.25)">'
            + f'<polygon points="122,90 149,90 {zigzag(149, 122, 168, 4, 6)}" fill="{SILVER_DARK}"/>'
            + f'<polygon points="122,90 143,90 143,164 122,164" fill="{SILVER}"/>'
            + tape_roll(93, 90, 56, 27, 1.0, "seal") + '</g>')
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


def bridge(c: float, stroke: str = NAVY) -> str:
    """A stone arch bridge whose missing centre span is a length of duct tape."""
    sw = 3
    deck_t, deck_b = 176, 190
    lx0, lx1 = 70, 162          # left span
    rx0, rx1 = 238, 330         # right span
    base = 272
    # Each half is a stone arch; the inner edge is broken off.
    jag_l = f"{lx1},{deck_t} {lx1 - 7},{deck_t + 12} {lx1 + 1},{deck_t + 24} {lx1 - 6},{deck_t + 40} {lx1 - 1},{deck_t + 58} {lx1 - 9},{base}"
    jag_r = f"{rx0 + 9},{base} {rx0 + 1},{deck_t + 58} {rx0 + 6},{deck_t + 40} {rx0 - 1},{deck_t + 24} {rx0 + 7},{deck_t + 12} {rx0},{deck_t}"
    left = (f'<path d="M{lx0},{deck_t} L{jag_l.replace(" ", " L")} L134,{base} V230 '
            f'A28,28 0 0 0 78,230 V{base} H{lx0} Z"/>')
    right = (f'<path d="M{rx1},{deck_t} V{base} H322 V230 A28,28 0 0 0 266,230 V{base} '
             f'L{jag_r.replace(" ", " L")} Z"/>')
    stones = "".join(
        f'<line x1="{cx + 28 * math.cos(t):.1f}" y1="{230 - 28 * math.sin(t):.1f}" x2="{cx + 40 * math.cos(t):.1f}" '
        f'y2="{230 - 40 * math.sin(t):.1f}" stroke-width="1.6" opacity=".55"/>'
        for cx in (106, 294) for t in (0.45, 1.0, 1.57, 2.14, 2.7))
    courses = (f'<line x1="{lx0}" y1="{deck_b}" x2="{lx1 - 3}" y2="{deck_b}" stroke-width="2"/>'
               f'<line x1="{rx0 + 3}" y1="{deck_b}" x2="{rx1}" y2="{deck_b}" stroke-width="2"/>')

    posts = "".join(f'<line x1="{x}" y1="{deck_t}" x2="{x}" y2="{deck_t - 12}" stroke-width="2.4"/>'
                    for x in (*range(80, 160, 14), *range(248, 330, 14)))
    rails = (f'<line x1="{lx0}" y1="{deck_t - 12}" x2="{lx1 - 4}" y2="{deck_t - 12}" stroke-width="2.4"/>'
             f'<line x1="{rx0 + 4}" y1="{deck_t - 12}" x2="{rx1}" y2="{deck_t - 12}" stroke-width="2.4"/>')
    water = "".join(
        f'<path d="M{x0},{y} q10,-6 20,0 t20,0 t20,0 t20,0 t20,0 t20,0" fill="none" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round" opacity="{o}"/>'
        for x0, y, o in ((80, 284, 1), (200, 284, 1), (140, 298, .55)))
    # The tape span: sags a little between the broken ends, torn at both ends.
    tape = (f'<path d="M{lx1 - 22},{deck_t + 2} Q{c},{deck_t + 22} {rx0 + 22},{deck_t + 2}" fill="none" '
            f'stroke="{SILVER_DARK}" stroke-width="19" stroke-linecap="butt"/>'
            f'<path d="M{lx1 - 22},{deck_t + 2} Q{c},{deck_t + 22} {rx0 + 22},{deck_t + 2}" fill="none" '
            f'stroke="{SILVER}" stroke-width="15" stroke-linecap="butt"/>'
            f'<path d="M{lx1 - 18},{deck_t - 1} Q{c},{deck_t + 18} {rx0 + 18},{deck_t - 1}" fill="none" '
            f'stroke="{SILVER_LIGHT}" stroke-width="2.4"/>')
    return f"""
<g stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" fill="{MARBLE}">
  {left}{right}
</g>
<g stroke="{stroke}">{stones}{courses}</g>
<g stroke="{stroke}" stroke-linecap="round">{posts}{rails}</g>
{water}
{tape}
{tape_strip(lx1 - 8, deck_t + 8, 40, 16, -62)}
{tape_strip(rx0 + 8, deck_t + 8, 40, 16, 62)}"""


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
            + bridge(c)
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


def welcome_banner(seal: str) -> str:
    """1200×300 welcome-dialog banner: DCDTI as issuing authority."""
    W, H = 1200, 300
    rules = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#E4DCC8" stroke-width="1"/>'
                    for y in range(28, H, 28))
    body = (f'<rect width="{W}" height="{H}" fill="{PAPER}"/>{rules}'
            f'<rect x="0" y="{H - 14}" width="{W}" height="14" fill="{NAVY}"/>'
            f'<rect x="0" y="{H - 20}" width="{W}" height="6" fill="{AMBER}"/>'
            + nest(seal, 34, 24, 240)
            + BOLD.line("DEPARTMENT OF CIVIC DUCT TAPE & INNOVATION", 310, 92, 19, SLATE, track=2.6)
            + XB.line("Bureau of Good Intentions", 306, 160, 58, NAVY, track=-0.6)
            + ITAL.line("Holding Modern Governance Together, One Roll at a Time.", 310, 212, 24, SLATE)
            + tape_strip(1150, 30, 190, 40, 38)
            + stamp("EST. 11 MONTHS BEFORE HQ", 1000, 238, -7, 19))
    return svg(W, H, body, "Department of Civic Duct Tape and Innovation: Bureau of Good Intentions")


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
    files = {
        "bgi-mark-color.svg": mark_color,
        "bgi-mark-reversed.svg": bgi_mark("reversed"),
        "bgi-favicon.svg": bgi_favicon(),
        "bgi-seal-full.svg": bgi_seal(),
        "dcdti-seal.svg": seal,
        "dcdti-banner.svg": welcome_banner(seal),
        "dcdti-end-card.svg": end_card(seal),
        "product-bgi-form-27b6-requisition.svg": product_form_27b6(),
        "product-bgi-hardhat-sticker.svg": product_hardhat(mark_color),
    }
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", (OUT / name).relative_to(HERE))


if __name__ == "__main__":
    main()
