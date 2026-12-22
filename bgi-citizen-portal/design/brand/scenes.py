"""About-page carousel, Deluxe membership and recycle-page art (flat style).

Imported by build_brand.py.

- Carousel: 7 scenes at 4:3 (1200×900 masters), exported as 400×300 over
  upstream's images/carousel/1.jpg … 7.jpg (5 is .png).
- Deluxe: images/deluxe/blankBoxes.png, 720×720, transparent. The Deluxe page
  draws the portal logo over it at fixed spots (deluxe-user.component.html):
  (260,130) h50, (230,330) h70, (70,355) h40, (120,450) h55, (500,410) h45,
  so each of those must land on a box front.
- Recycle page: 9:10 images under images/products/, named in
  application.recyclePage.
"""

from __future__ import annotations

import math

from build_brand import (AMBER, AMBER_DEEP, BLACK, BOLD, INK, ITAL, MARBLE, NAVY,
                         NAVY_DEEP, PAPER, RED, SEMI, SILVER, SILVER_DARK, SILVER_LIGHT,
                         SLATE, WHITE, XB, bgi_seal, dcdti_seal, nest, product_stage,
                         roll_3q, svg, tape_strip)
from products import (ASPHALT, ASPHALT_DARK, CARDBOARD, MANILA, WOOD, WOOD_DARK,
                      WOOD_LIGHT, shadow)

W, H = 1200, 900
SKY_TOP, SKY_BOT = "#BFD3E6", "#F3E6CC"


def scene(body: str, title: str, sky: tuple[str, str] = (SKY_TOP, SKY_BOT)) -> str:
    return svg(W, H, f'''
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/>
  </linearGradient>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{body}''', title)


def skyline(y: float, color: str = "#9FB4CA") -> str:
    blocks = ((0, 120, 160), (110, 90, 230), (190, 140, 140), (320, 80, 270), (390, 130, 190),
              (520, 100, 150), (610, 150, 240), (750, 90, 170), (830, 130, 280), (950, 110, 200),
              (1050, 160, 150))
    return "".join(f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{color}"/>' for x, w, h in blocks)


def cone(x: float, y: float, s: float = 1) -> str:
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-70" y="-10" width="140" height="20" rx="4" fill="#D9531E"/>'
            f'<path d="M-50,-10 L-12,-180 L12,-180 L50,-10 Z" fill="#F26B2A"/>'
            f'<path d="M-36,-70 L36,-70 L28,-105 L-28,-105 Z" fill="#FFFFFF"/></g>')


# 1 --------------------------------------------------------------------------
def c1_taped_sign() -> str:
    """A crosswalk sign held to its pole with duct tape."""
    return scene(f'''
{skyline(640)}
<rect y="640" width="{W}" height="260" fill="{ASPHALT}"/>
{"".join(f'<rect x="{x}" y="700" width="70" height="200" fill="#E9E4D8"/>' for x in range(80, 1200, 130))}
<rect y="640" width="{W}" height="30" fill="#8C939C"/>
<rect x="600" y="140" width="34" height="540" fill="{SILVER_DARK}"/>
<rect x="600" y="140" width="10" height="540" fill="{SILVER_LIGHT}"/>
<g transform="translate(617 300) rotate(-9)">
  <polygon points="0,-170 170,0 0,170 -170,0" fill="#F6D44A" stroke="{INK}" stroke-width="8"/>
  <g fill="{INK}"><circle cx="-14" cy="-70" r="18"/><path d="M-30,-44 h34 l20,60 l-16,6 l-14,-38 l-6,50 l24,60 l-18,8 l-26,-58 l-20,58 l-18,-8 l26,-70 l4,-34 l-20,24 l-14,-10 z"/></g>
  <rect x="-130" y="110" width="260" height="20" fill="{INK}"/>
  <rect x="-80" y="140" width="40" height="20" fill="{INK}"/><rect x="-10" y="140" width="40" height="20" fill="{INK}"/><rect x="60" y="140" width="40" height="20" fill="{INK}"/>
</g>
{tape_strip(617, 230, 150, 40, 8)}
{tape_strip(617, 330, 160, 40, -14)}
{tape_strip(617, 420, 120, 40, 22)}
{cone(960, 760, .9)}''', "Crosswalk sign taped to its pole")


# 2 --------------------------------------------------------------------------
def c2_pothole() -> str:
    """A pothole bridged with cardboard and tape, guarded by cones."""
    return scene(f'''
{skyline(420, "#AFC2D5")}
<path d="M0,420 L{W},420 L{W},{H} L0,{H} Z" fill="{ASPHALT}"/>
<path d="M560,420 L640,420 L700,{H} L500,{H} Z" fill="none"/>
{"".join(f'<path d="M{590 - i * 6},{430 + i * 110} h{20 + i * 12} l{4},{70} h-{28 + i * 12} z" fill="#E9E4D8"/>' for i in range(4))}
<ellipse cx="620" cy="700" rx="330" ry="110" fill="{ASPHALT_DARK}"/>
<path d="M330,690 L910,660 L930,730 L340,760 Z" fill="{CARDBOARD}"/>
<path d="M340,760 L930,730 L930,746 L340,778 Z" fill="#A88550"/>
{tape_strip(630, 712, 640, 56, -3)}
{tape_strip(450, 712, 220, 50, 80)}
{tape_strip(810, 700, 220, 50, -80)}
{cone(230, 760)}{cone(1020, 760)}
<g transform="translate(980 470)">
  <rect x="-8" y="0" width="16" height="200" fill="{WOOD}"/>
  <rect x="-130" y="-120" width="260" height="140" rx="10" fill="#FFFDF7" stroke="{NAVY}" stroke-width="6"/>
  <rect x="-130" y="-120" width="260" height="44" rx="8" fill="{NAVY}"/>
  {BOLD.line("PERMIT", 0, -88, 28, WHITE, track=4, anchor="middle")}
  {"".join(f'<rect x="-100" y="{y}" width="{w}" height="10" rx="4" fill="#C9C2B2"/>' for y, w in ((-60, 200), (-36, 170), (-12, 190)))}
</g>''', "Pothole bridged with cardboard and tape")


# 3 --------------------------------------------------------------------------
def c3_form_stacks() -> str:
    """Towering stacks of Form 27B/6 on a clerk's desk."""
    def stack(x, base, n, lean):
        out = []
        for i in range(n):
            y = base - i * 14
            dx = (i % 3 - 1) * 4 + lean * i
            col = ("#FFFDF7", "#DCE9F3", "#F3D9DE")[i % 3]
            out.append(f'<rect x="{x + dx}" y="{y}" width="230" height="14" fill="{col}" stroke="#C9C2B2" stroke-width="1.5"/>')
        return "".join(out)
    return scene(f'''
<rect width="{W}" height="{H}" fill="#E7DFCB"/>
<rect x="0" y="0" width="{W}" height="560" fill="#D8CFB9"/>
<rect x="940" y="70" width="220" height="220" fill="{NAVY}" opacity=".9"/>
{nest(dcdti_seal(), 970, 100, 160)}
<rect x="80" y="110" width="220" height="300" fill="#FFFDF7" stroke="#C9C2B2" stroke-width="4"/>
{BOLD.line("NOW SERVING", 190, 170, 22, SLATE, track=2, anchor="middle")}
{BLACK.line("27", 190, 330, 140, RED, anchor="middle")}
{tape_strip(95, 118, 90, 30, -35)}{tape_strip(285, 118, 90, 30, 35)}
<rect x="0" y="640" width="{W}" height="40" fill="{WOOD_LIGHT}"/>
<rect x="0" y="680" width="{W}" height="220" fill="{WOOD}"/>
{stack(380, 626, 30, 0.6)}{stack(650, 626, 38, -0.5)}{stack(920, 626, 20, 0.9)}
<rect x="650" y="94" width="230" height="40" fill="{NAVY}"/>
{BLACK.line("27B/6", 765, 126, 30, WHITE, track=3, anchor="middle")}
<g transform="translate(220 560) rotate(-12)" opacity=".9">
  <circle r="58" fill="none" stroke="{RED}" stroke-width="7"/>
  {XB.arc("RECEIVED", 0, 0, 36, 17, RED, track=3)}
  {BLACK.line("FY27", 0, 12, 28, RED, anchor="middle")}
</g>''', "Stacks of Form 27B/6 on a clerk's desk")


# 4 --------------------------------------------------------------------------
def c4_supply_closet() -> str:
    """Shelves of civic tape lying on their sides, the joints taped up."""
    shelves, joints = "", ""
    for row, y in enumerate((250, 480, 710)):
        shelves += f'<rect x="80" y="{y}" width="1040" height="22" fill="{WOOD_DARK}"/>'
        n = 5 if row != 1 else 4
        for i in range(n):
            x = 190 + i * 205 + (100 if row == 1 else 0)
            for k in range(2 if (i + row) % 2 else 3):        # short stacks of rolls
                shelves += roll_3q(x, y - 40 - k * 52, 78, 34, f"sc{row}{i}{k}")
        if row != 1:
            joints += tape_strip(96, y + 10, 70, 30, 52) + tape_strip(1104, y + 10, 70, 30, -52)
        else:
            joints += tape_strip(1104, y + 10, 70, 30, -52)
    return scene(f'''
<rect width="{W}" height="{H}" fill="#2B3A4E"/>
<rect x="60" y="40" width="1080" height="820" fill="#33455C"/>
<rect x="60" y="40" width="24" height="820" fill="{WOOD}"/><rect x="1116" y="40" width="24" height="820" fill="{WOOD}"/>
{shelves}
{joints}
<g transform="translate(600 820)">
  <rect x="-290" y="-40" width="580" height="80" rx="8" fill="{PAPER}"/>
  {BOLD.line("SUPPLY CLOSET · NO-YEAR MONEY", 0, 12, 24, NAVY, track=2.5, anchor="middle")}
</g>''', "Shelves of civic tape in the supply closet")


# 5 --------------------------------------------------------------------------
def c5_headquarters() -> str:
    """DCDTI headquarters: deco columns, one held up with tape."""
    cols = ""
    for i, x in enumerate(range(260, 960, 140)):
        cols += (f'<rect x="{x}" y="330" width="60" height="400" fill="{MARBLE}" stroke="{NAVY}" stroke-width="4"/>'
                 + "".join(f'<line x1="{x + dx}" y1="340" x2="{x + dx}" y2="720" stroke="{NAVY}" stroke-width="2" opacity=".4"/>' for dx in (15, 30, 45)))
        if i == 2:
            cols += (f'<polyline points="{x},520 {x + 20},508 {x + 34},530 {x + 60},516" fill="none" stroke="{NAVY}" stroke-width="4"/>'
                     + tape_strip(x + 30, 520, 120, 30, -28) + tape_strip(x + 30, 520, 120, 30, 28))
    return scene(f'''
<g stroke="{AMBER}" stroke-width="40" opacity=".25">{"".join(f'<line x1="600" y1="330" x2="{600 + 900 * math.cos(math.radians(a)):.0f}" y2="{330 - 900 * math.sin(math.radians(a)):.0f}"/>' for a in range(10, 171, 16))}</g>
<path d="M200,330 L600,170 L1000,330 Z" fill="{MARBLE}" stroke="{NAVY}" stroke-width="5"/>
{nest(dcdti_seal(), 545, 215, 110)}
<rect x="180" y="310" width="840" height="30" fill="{MARBLE}" stroke="{NAVY}" stroke-width="4"/>
{cols}
<rect x="180" y="730" width="840" height="30" fill="{MARBLE}" stroke="{NAVY}" stroke-width="4"/>
<rect x="140" y="760" width="920" height="30" fill="{MARBLE}" stroke="{NAVY}" stroke-width="4"/>
<rect x="100" y="790" width="1000" height="30" fill="{MARBLE}" stroke="{NAVY}" stroke-width="4"/>
<rect y="820" width="{W}" height="80" fill="#9AA79A"/>''', "DCDTI headquarters, one column taped", sky=("#F6D9A0", "#F7F2E6"))


# 6 --------------------------------------------------------------------------
def c6_service_counter() -> str:
    """The BGI citizen service counter."""
    return scene(f'''
<rect width="{W}" height="{H}" fill="#E9E1CE"/>
<rect x="0" y="0" width="{W}" height="120" fill="{NAVY}"/>
<rect x="0" y="120" width="{W}" height="10" fill="{AMBER}"/>
{nest(bgi_seal(), 40, 14, 92)}
{XB.line("Bureau of Good Intentions", 150, 76, 42, WHITE)}
{ITAL.line("Citizen Service Counter", 1160, 76, 28, SILVER_LIGHT, anchor="end")}
{"".join(f'<rect x="{x}" y="200" width="300" height="300" rx="8" fill="#DDE7EE" stroke="{SILVER_DARK}" stroke-width="6"/><rect x="{x + 110}" y="160" width="80" height="50" rx="6" fill="{NAVY}"/>{BOLD.line(str(n), x + 150, 196, 30, AMBER, anchor="middle")}' for x, n in ((90, 1), (450, 2), (810, 3)))}
<rect x="0" y="560" width="{W}" height="40" fill="{WOOD_LIGHT}"/>
<rect x="0" y="600" width="{W}" height="300" fill="{WOOD}"/>
<g transform="translate(600 420)">
  <rect x="-120" y="-40" width="240" height="80" rx="8" fill="#FFFDF7"/>
  {BOLD.line("WINDOW CLOSED", 0, 10, 26, RED, track=2, anchor="middle")}
  {tape_strip(-112, -38, 70, 24, -35)}{tape_strip(112, -38, 70, 24, 35)}
</g>
{roll_3q(250, 520, 90, 40, "s1")}
<g transform="translate(900 540) rotate(-6)">
  <rect x="-110" y="-40" width="220" height="70" fill="#FFFDF7" stroke="#DDD4C1" stroke-width="3"/>
  <rect x="-110" y="-40" width="220" height="18" fill="{NAVY}"/>
</g>''', "BGI citizen service counter")


# 7 --------------------------------------------------------------------------
def c7_bridge_dusk() -> str:
    """The duct-tape suspension bridge at dusk, from the DCDTI seal."""
    return scene(f'''
<circle cx="600" cy="560" r="190" fill="{AMBER}" opacity=".8"/>
<rect y="600" width="{W}" height="300" fill="#2E5378"/>
<path d="M0,470 Q160,440 300,520 Q330,600 300,700 L0,720 Z" fill="#4E6B4F"/>
<path d="M0,470 Q160,440 300,520 L292,540 Q160,470 0,494 Z" fill="#6F8F62"/>
<path d="M1200,470 Q1040,440 900,520 Q870,600 900,700 L1200,720 Z" fill="#4E6B4F"/>
<path d="M1200,470 Q1040,440 900,520 L908,540 Q1040,470 1200,494 Z" fill="#6F8F62"/>
{"".join(f'<path d="M{x},{y} q20,-10 40,0 t40,0 t40,0" fill="none" stroke="#9FB4CA" stroke-width="4" opacity=".6"/>' for x, y in ((150, 680), (420, 740), (760, 700), (980, 780), (300, 820)))}
<g transform="translate(600 440) scale(2.6) translate(-200 -200)">
  {_bridge_only()}
</g>''', "The duct-tape suspension bridge at dusk", sky=("#3A5F8A", "#F2C77A"))


def _bridge_only() -> str:
    s = dcdti_seal()
    start = s.index("<clipPath id=\"field\">")
    end = s.rindex("<path d=\"M")  # cut before the "ONE ROLL AT A TIME" lettering
    inner = s[start:end]
    return inner.replace('id="field"', 'id="field7"').replace("url(#field)", "url(#field7)").replace(
        '<circle cx="200" cy="200" r="139"/>', '<rect x="-400" y="0" width="1200" height="400"/>')


# Deluxe ----------------------------------------------------------------------
def deluxe_boxes() -> str:
    """Taped cardboard boxes; logos are drawn on the fronts by the page."""
    def bx(x0, y0, x1, y1, dx, dy, tape=True):
        top = f'<path d="M{x0},{y0} L{x0 + dx},{y0 + dy} L{x1 + dx},{y0 + dy} L{x1},{y0} Z" fill="#E3C690"/>'
        side = (f'<path d="M{x1},{y0} L{x1 + dx},{y0 + dy} L{x1 + dx},{y1 + dy} L{x1},{y1} Z" fill="#A88550"/>' if dx > 0 else
                f'<path d="M{x0},{y0} L{x0 + dx},{y0 + dy} L{x0 + dx},{y1 + dy} L{x0},{y1} Z" fill="#A88550"/>')
        front = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{CARDBOARD}"/>'
        cx = (x0 + x1) / 2
        t = ""
        if tape:
            t = (f'<path d="M{cx - 14},{y0} L{cx - 14 + dx},{y0 + dy} L{cx + 14 + dx},{y0 + dy} L{cx + 14},{y0} Z" fill="{SILVER}"/>'
                 f'<rect x="{cx - 14}" y="{y0}" width="28" height="{(y1 - y0) * .4}" fill="{SILVER}"/>'
                 f'<polygon points="{cx - 14},{y0 + (y1 - y0) * .4} {cx - 7},{y0 + (y1 - y0) * .4 + 6} {cx},{y0 + (y1 - y0) * .4} {cx + 7},{y0 + (y1 - y0) * .4 + 6} {cx + 14},{y0 + (y1 - y0) * .4}" fill="{SILVER}"/>')
        return top + side + front + t
    # Red tape around the front box, and a navy shipping label under each spot
    # where the page draws the (light, reversed) logo, so it stays legible.
    red = (f'<rect x="80" y="575" width="278" height="20" fill="{RED}"/>'
           f'<path d="M358,575 l0,20 l-12,-10 z" fill="#8E1C16"/>')
    labels = "".join(f'<rect x="{x - 6}" y="{y - 6}" width="{h + 12}" height="{h + 12}" rx="{h * .18:.0f}" fill="{NAVY}"/>'
                     for x, y, h in ((260, 130, 50), (230, 330, 70), (70, 355, 40), (120, 450, 55), (500, 410, 45)))
    body = (shadow(360, 640, 330, 40, .25)
            + bx(66, 345, 178, 525, -0, -32)
            + bx(500, 402, 658, 565, -0, -30)
            + bx(218, 300, 498, 588, -44, -34)
            + bx(248, 112, 432, 302, 30, -28)
            + bx(80, 445, 358, 625, 0, -30)
            + red + labels)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 720" width="720" height="720"><title>Taped delivery boxes</title><defs><filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter></defs>{body}</svg>\n'


# Recycle page ------------------------------------------------------------------
def recycle_cores() -> str:
    """Used Tape Core Return Program: a pile of empty cardboard cores."""
    cores = "".join(
        f'<g transform="translate({x} {y})"><ellipse rx="120" ry="120" fill="{AMBER}"/>'
        f'<ellipse rx="120" ry="120" fill="none" stroke="{AMBER_DEEP}" stroke-width="10"/>'
        f'<ellipse rx="88" ry="88" fill="#F7F2E6"/><ellipse rx="88" ry="88" fill="none" stroke="{AMBER_DEEP}" stroke-width="6"/></g>'
        for x, y in ((420, 1040), (680, 1060), (940, 1040), (550, 840), (810, 840), (680, 640)))
    return product_stage(shadow(680, 1200, 460, 50) + cores, "Empty tape cores for return")


def recycle_bin() -> str:
    """Used Tape Core Return Program: the official return bin."""
    def arrow(a):
        # One chasing arrow cut from silver tape: torn tail, cut arrowhead.
        arc = "M-40,-150 A155,155 0 0 1 100,-112"
        torn = " ".join(f"{-40 + (7 if i % 2 else 0)},{-174 + i * 12}" for i in range(5))
        return (f'<g transform="translate(675 850) scale(1.3) rotate({a})">'
                f'<path d="{arc}" fill="none" stroke="{SILVER_DARK}" stroke-width="54"/>'
                f'<path d="{arc}" fill="none" stroke="{SILVER}" stroke-width="46"/>'
                f'<path d="M-30,-160 A165,165 0 0 1 92,-128" fill="none" stroke="{SILVER_LIGHT}" stroke-width="5"/>'
                f'<polygon points="-50,-180 {torn} -50,-126" fill="{NAVY}"/>'
                f'<polygon points="84,-170 168,-92 64,-58" fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="5" stroke-linejoin="round"/>'
                f'</g>')
    arrows = "".join(arrow(a) for a in (0, 120, 240))
    return product_stage(f'''
{shadow(690, 1290, 420, 50)}
<path d="M360,520 L990,520 L930,1290 L420,1290 Z" fill="{NAVY}"/>
<rect x="320" y="440" width="710" height="100" rx="16" fill="{NAVY_DEEP}"/>
<rect x="540" y="470" width="270" height="40" rx="20" fill="#0D1B2E"/>
{arrows}
{BOLD.line("CORE RETURN", 675, 1180, 40, SILVER_LIGHT, track=6, anchor="middle")}''', "Tape core return bin")


# Chatbot avatar -----------------------------------------------------------------
def tapie() -> str:
    """Tapie, the civic assistant: a roll of tape standing on its own tape.
    Portrait, transparent, 190×328 (exported 2× at 380×656)."""
    ribbon = ("M146,150 C190,205 168,262 122,258 C84,254 86,212 116,218 "
              "C156,226 162,300 96,302 L40,302 C18,302 12,282 20,268")
    return svg(190, 328, f'''
<ellipse cx="95" cy="312" rx="70" ry="8" fill="#000" opacity=".12"/>
<path d="{ribbon}" fill="none" stroke="{SILVER_DARK}" stroke-width="24" stroke-linejoin="round" stroke-linecap="butt"/>
<path d="{ribbon}" fill="none" stroke="{SILVER}" stroke-width="19" stroke-linejoin="round" stroke-linecap="butt"/>
<path d="{ribbon}" fill="none" stroke="{SILVER_LIGHT}" stroke-width="3" transform="translate(-2 -4)" opacity=".8"/>
<polygon points="28.1,276.1 29.6,273.5 27.3,266.4 20.0,268.0 17.7,260.9 10.4,262.5 9.0,265.1" fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="2.5" stroke-linejoin="round"/>
<mask id="tapie-hole" maskUnits="userSpaceOnUse"><rect width="190" height="328" fill="#fff"/>
  <path d="M0,12 C-4,8.5 -16,1.5 -16,-6 C-16,-12 -11.5,-15.5 -7,-15.5 C-3.5,-15.5 -1.2,-13 0,-10.5 C1.2,-13 3.5,-15.5 7,-15.5 C11.5,-15.5 16,-12 16,-6 C16,1.5 4,8.5 0,12 Z" transform="translate(95 122) scale(.85)" fill="#000"/></mask>
<g mask="url(#tapie-hole)">
  <circle cx="95" cy="118" r="72" fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="4"/>
  <circle cx="95" cy="118" r="58" fill="none" stroke="{SILVER_LIGHT}" stroke-width="5" stroke-dasharray="50 400" stroke-dashoffset="200" stroke-linecap="round"/>
  <circle cx="95" cy="118" r="26" fill="{AMBER}" stroke="{SILVER_DARK}" stroke-width="3"/>
</g>
<g>
  <ellipse cx="68" cy="70" rx="13" ry="16" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2.5"/>
  <ellipse cx="122" cy="70" rx="13" ry="16" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2.5"/>
  <circle cx="65" cy="73" r="6.5" fill="{NAVY}"/><circle cx="119" cy="73" r="6.5" fill="{NAVY}"/>
  <circle cx="63" cy="70" r="2.2" fill="#FFFFFF"/><circle cx="117" cy="70" r="2.2" fill="#FFFFFF"/>
  <path d="M54,46 q12,-8 26,-2" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>
  <path d="M110,44 q14,-6 26,4" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>
  <path d="M74,160 q21,18 42,0" fill="none" stroke="{NAVY}" stroke-width="4.5" stroke-linecap="round"/>
  <circle cx="52" cy="150" r="7" fill="#E9A0A0" opacity=".6"/><circle cx="138" cy="150" r="7" fill="#E9A0A0" opacity=".6"/>
</g>''', "Tapie the Civic Assistant")


CAROUSEL = {"1.jpg": c1_taped_sign, "2.jpg": c2_pothole, "3.jpg": c3_form_stacks,
            "4.jpg": c4_supply_closet, "5.png": c5_headquarters, "6.jpg": c6_service_counter,
            "7.jpg": c7_bridge_dusk}
RECYCLE = {"bgi-recycle-tape-cores": recycle_cores, "bgi-recycle-core-bin": recycle_bin}
