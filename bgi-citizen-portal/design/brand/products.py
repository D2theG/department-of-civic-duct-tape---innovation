"""Catalogue illustrations for the BGI Citizen Portal (flat style, 9:10).

Imported by build_brand.py; each function returns a 1350×1500 SVG master
named after the product's image base name in bgi-portal.yml.
"""

from __future__ import annotations

import math

from build_brand import (AMBER, AMBER_DEEP, BLACK, BOLD, INK, NAVY, PAPER, RED,
                         SILVER, SILVER_DARK, SILVER_LIGHT, SLATE, WHITE, XB,
                         dcdti_seal, nest, product_stage, roll_3q,
                         tape_strip)

WOOD = "#B9864F"
WOOD_DARK = "#8C5E31"
WOOD_LIGHT = "#D3A36B"
MANILA = "#E8CF95"
ASPHALT = "#4B5058"
ASPHALT_DARK = "#373B42"
CARDBOARD = "#C9A26B"
FILAMENT = "#1D5FA8"
FILAMENT_DARK = "#154A85"
CARAMEL = "#A8642A"


def shadow(cx: float, cy: float, rx: float, ry: float, o: float = .28) -> str:
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#5B4F3A" opacity="{o}" filter="url(#soft)"/>'


def box(x: float, y: float, w: float, h: float, d: float, front: str, side: str, top: str,
        stroke: str = "none") -> str:
    """A box in simple oblique projection; (x, y) is the front face's top-left."""
    dx, dy = d * 0.6, -d * 0.45
    return (f'<path d="M{x},{y} l{dx},{dy} h{w} l{-dx},{-dy} z" fill="{top}" stroke="{stroke}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M{x + w},{y} l{dx},{dy} v{h} l{-dx},{-dy} z" fill="{side}" stroke="{stroke}" stroke-width="3" stroke-linejoin="round"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{front}" stroke="{stroke}" stroke-width="3"/>')


# 2 --------------------------------------------------------------------------
def tape_dispenser_3d() -> str:
    """A visibly 3D-printed desk dispenser (layer lines, one filament colour)."""
    body = ("M300,1080 L300,760 Q300,500 590,488 L760,488 Q1000,500 1020,760 "
            "L1040,930 L1110,930 L1110,1080 Z")
    layers = "".join(f'<line x1="280" y1="{y}" x2="1130" y2="{y}" stroke="{FILAMENT_DARK}" stroke-width="2.2" opacity=".55"/>'
                     for y in range(496, 1080, 11))
    teeth = " ".join(f"{1110 - i * 14},{918 - (14 if i % 2 else 0)}" for i in range(7))
    return product_stage(f'''
{shadow(720, 1090, 470, 50)}
<clipPath id="body"><path d="{body}"/></clipPath>
<path d="{body}" fill="{FILAMENT}"/>
<g clip-path="url(#body)">{layers}
  <path d="M300,1080 L300,760 Q300,500 590,488" fill="none" stroke="#3E7EC4" stroke-width="26" opacity=".6"/>
</g>
<path d="{body}" fill="none" stroke="{FILAMENT_DARK}" stroke-width="5"/>
<circle cx="640" cy="770" r="225" fill="{FILAMENT_DARK}"/>
<circle cx="640" cy="770" r="205" fill="{SILVER}"/>
<circle cx="640" cy="770" r="165" fill="none" stroke="{SILVER_LIGHT}" stroke-width="10" stroke-dasharray="180 900" stroke-dashoffset="520"/>
<circle cx="640" cy="770" r="96" fill="{AMBER}"/>
<circle cx="640" cy="770" r="70" fill="{FILAMENT}"/>
<circle cx="640" cy="770" r="70" fill="none" stroke="{FILAMENT_DARK}" stroke-width="5"/>
<path d="M752,945 L1090,905 L1090,930 L775,968 Z" fill="{SILVER_DARK}"/>
<path d="M745,940 L1090,900" stroke="{SILVER_LIGHT}" stroke-width="5"/>
<polygon points="1112,930 {teeth} 1026,930" fill="{SILVER_LIGHT}" stroke="{SILVER_DARK}" stroke-width="3"/>
<rect x="300" y="1060" width="810" height="20" fill="{FILAMENT_DARK}" opacity=".6"/>''',
        "3D-printed civic tape dispenser")


# 3 --------------------------------------------------------------------------
def pothole_bridging_permit() -> str:
    """Laminated permit placard over a cardboard-and-tape pothole patch."""
    return product_stage(f'''
{shadow(675, 1180, 560, 70, .22)}
<path d="M110,1000 L1240,1000 L1290,1240 L60,1240 Z" fill="{ASPHALT}"/>
<path d="M60,1240 L1290,1240 L1290,1272 L60,1272 Z" fill="{ASPHALT_DARK}"/>
<g fill="#6B717A">{"".join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in ((200,1050),(340,1200),(980,1060),(1150,1180),(520,1220),(860,1210),(1210,1040),(260,1150)))}</g>
<rect x="180" y="1100" width="190" height="16" fill="{AMBER}" transform="skewX(-12)"/>
<ellipse cx="700" cy="1120" rx="330" ry="86" fill="{ASPHALT_DARK}"/>
<path d="M410,1100 L980,1090 L1000,1150 L420,1160 Z" fill="{CARDBOARD}"/>
<path d="M420,1160 L1000,1150 L1000,1164 L420,1172 Z" fill="#A88550"/>
<line x1="560" y1="1098" x2="560" y2="1160" stroke="#A88550" stroke-width="4"/>
{tape_strip(700, 1126, 640, 46, -2)}
{tape_strip(700, 1126, 300, 46, 76)}
{tape_strip(700, 1126, 300, 46, -76)}
<rect x="655" y="560" width="34" height="560" fill="{WOOD}"/>
<rect x="655" y="560" width="12" height="560" fill="{WOOD_LIGHT}"/>
<g transform="translate(672 520) rotate(-3)">
  <rect x="-300" y="-220" width="600" height="420" rx="26" fill="#FFFFFF" opacity=".55"/>
  <rect x="-284" y="-204" width="568" height="388" rx="14" fill="#FFFDF7"/>
  <rect x="-284" y="-204" width="568" height="96" rx="14" fill="{NAVY}"/>
  <rect x="-284" y="-124" width="568" height="16" fill="{NAVY}"/>
  {BLACK.line("PERMIT", -250, -136, 54, WHITE, track=4)}
  {BOLD.line("TIER 1", 250, -142, 30, AMBER, track=3, anchor="end")}
  <rect x="-284" y="-108" width="568" height="10" fill="{AMBER}"/>
  {"".join(f'<rect x="-240" y="{y}" width="{w}" height="14" rx="4" fill="#C9C2B2"/>' for y, w in ((-60, 300), (-22, 340), (16, 260), (54, 320)))}
  <g transform="translate(170 40)">{nest(dcdti_seal(), -70, -70, 140)}</g>
  <path d="M-300,-220 L-120,-220 L-300,40 Z" fill="#FFFFFF" opacity=".35"/>
</g>''', "Provisional pothole bridging permit over a taped cardboard patch")


# 5 --------------------------------------------------------------------------
def ez_nope_bypass_stamp() -> str:
    """A premium rubber stamp and its red EZ-NOPE impression cutting red tape."""
    return product_stage(f'''
{shadow(690, 1210, 520, 60, .2)}
<g transform="translate(675 1020) rotate(-4)">
  <rect x="-470" y="-200" width="940" height="380" rx="8" fill="#FFFDF7" stroke="#DDD4C1" stroke-width="3"/>
  {"".join(f'<rect x="-420" y="{y}" width="{w}" height="12" rx="4" fill="#D6CFBF"/>' for y, w in ((-150, 520), (-112, 600), (110, 420), (140, 560)))}
  <g transform="translate(40 -10) rotate(-8)" opacity=".9">
    <rect x="-300" y="-70" width="600" height="140" rx="14" fill="none" stroke="{RED}" stroke-width="12"/>
    {BLACK.line("EZ-NOPE", 0, 34, 96, RED, track=8, anchor="middle")}
  </g>
</g>
<path d="M120,1110 C300,1060 420,1120 560,1070 L600,1090 C460,1150 300,1090 140,1150 Z" fill="{RED}"/>
<path d="M760,1050 C900,1000 1050,1080 1240,1020 L1250,1060 C1060,1120 920,1050 780,1090 Z" fill="{RED}"/>
<polygon points="560,1070 600,1090 586,1060 612,1076" fill="#8E1C16"/>
<polygon points="760,1050 780,1090 752,1078 770,1066" fill="#8E1C16"/>
{shadow(700, 880, 260, 40, .3)}
<rect x="470" y="740" width="460" height="120" rx="10" fill="{WOOD_DARK}"/>
<rect x="470" y="740" width="460" height="34" rx="8" fill="{WOOD_LIGHT}"/>
<rect x="490" y="860" width="420" height="34" rx="4" fill="{RED}"/>
<rect x="490" y="860" width="420" height="10" fill="#8E1C16"/>
<rect x="560" y="690" width="280" height="56" rx="10" fill="{AMBER}"/>
<rect x="560" y="690" width="280" height="16" rx="8" fill="#FFD98A"/>
<path d="M640,690 L620,470 L780,470 L760,690 Z" fill="{WOOD}"/>
<path d="M640,690 L620,470 L660,470 L672,690 Z" fill="{WOOD_LIGHT}"/>
<ellipse cx="700" cy="420" rx="150" ry="120" fill="{WOOD}"/>
<ellipse cx="660" cy="380" rx="60" ry="40" fill="{WOOD_LIGHT}" opacity=".8"/>
<rect x="612" y="462" width="176" height="22" rx="8" fill="{AMBER_DEEP}"/>''', "Premium rubber stamp and an EZ-NOPE impression cutting red tape")


# 6 --------------------------------------------------------------------------
def zip_tie_addendum() -> str:
    """A bundle of black zip ties with an official addendum tag."""
    ties = []
    for i in range(11):
        a = (i - 5) * 0.6                # a tight bundle, ends a little uneven
        dx = (i - 5) * 26
        dy = (17, -12, 25, 0, -20, 9, -6, 22, -15, 4, 14)[i]
        ties.append(f'<g transform="translate({675 + dx} {790 + dy}) rotate({a})">'
                    f'<rect x="-13" y="-440" width="26" height="880" rx="10" fill="#1F2328"/>'
                    f'<rect x="-13" y="-440" width="7" height="880" rx="4" fill="#3A4048"/>'
                    f'<rect x="-24" y="-478" width="48" height="50" rx="10" fill="#15181C"/></g>')
    teeth = "".join(f'<line x1="-40" y1="{y}" x2="40" y2="{y}" stroke="#3A4048" stroke-width="3"/>' for y in range(-36, 40, 12))
    return product_stage(f'''
{shadow(690, 1290, 320, 50)}
{"".join(ties)}
<g transform="translate(675 790)">
  <rect x="-170" y="-46" width="340" height="92" rx="20" fill="#15181C"/>
  <rect x="-170" y="-46" width="340" height="22" rx="10" fill="#3A4048"/>
  <rect x="120" y="-62" width="80" height="124" rx="14" fill="#15181C"/>
  <g transform="translate(160 0)">{teeth}</g>
</g>
<path d="M830,800 C900,850 920,900 960,940" fill="none" stroke="#9B8B6A" stroke-width="5"/>
<g transform="translate(1000 1060) rotate(14)">
  <path d="M-120,-140 L60,-140 L120,-80 L120,140 L-120,140 Z" fill="{MANILA}" stroke="#C4A867" stroke-width="4"/>
  <circle cx="70" cy="-90" r="16" fill="#FFFFFF" stroke="#C4A867" stroke-width="6"/>
  <rect x="-120" y="-60" width="240" height="44" fill="{NAVY}"/>
  {BOLD.line("ADDENDUM", 0, -28, 26, WHITE, track=3, anchor="middle")}
  {"".join(f'<rect x="-94" y="{y}" width="{w}" height="10" rx="4" fill="#BBA36D"/>' for y, w in ((10, 180), (40, 150), (70, 170), (100, 110)))}
</g>''', "Bundle of black zip ties with an addendum tag")


# 7 --------------------------------------------------------------------------
def kiosk_license() -> str:
    """A framed license on a lemonade stand that lends out tape."""
    stripes = "".join(f'<path d="M{200 + i * 95},420 L{200 + (i + 1) * 95},420 L{195 + (i + 1) * 95},540 L{195 + i * 95},540 Z" '
                      f'fill="{AMBER if i % 2 == 0 else WHITE}"/>' for i in range(10))
    scallops = "".join(f'<path d="M{195 + i * 95},540 a47.5,40 0 0 0 95,0 z" fill="{AMBER if i % 2 == 0 else WHITE}"/>' for i in range(10))
    rolls = "".join(
        f'<circle cx="{x}" cy="770" r="62" fill="{SILVER}"/><circle cx="{x}" cy="770" r="30" fill="{AMBER}"/>'
        f'<circle cx="{x}" cy="770" r="18" fill="{WOOD_DARK}"/>' for x in (300, 440, 960, 1100))
    return product_stage(f'''
{shadow(690, 1260, 560, 60, .22)}
<rect x="220" y="540" width="28" height="680" fill="{WOOD_DARK}"/>
<rect x="1102" y="540" width="28" height="680" fill="{WOOD_DARK}"/>
{stripes}{scallops}
<rect x="190" y="400" width="970" height="24" rx="6" fill="{WOOD_DARK}"/>
<rect x="180" y="680" width="990" height="30" fill="{WOOD_LIGHT}"/>
<rect x="210" y="840" width="930" height="18" fill="{WOOD_DARK}"/>
{rolls}
<rect x="200" y="860" width="950" height="380" fill="{WOOD}"/>
{"".join(f'<line x1="200" y1="{y}" x2="1150" y2="{y}" stroke="{WOOD_DARK}" stroke-width="4"/>' for y in (955, 1050, 1145))}
<g transform="translate(675 1050)">
  <rect x="-210" y="-160" width="420" height="300" fill="{WOOD_DARK}"/>
  <rect x="-190" y="-140" width="380" height="260" fill="#FFFDF7"/>
  <rect x="-190" y="-140" width="380" height="56" fill="{NAVY}"/>
  {BOLD.line("LICENSE", 0, -101, 30, WHITE, track=5, anchor="middle")}
  {"".join(f'<rect x="-160" y="{y}" width="{w}" height="10" rx="4" fill="#C9C2B2"/>' for y, w in ((-60, 200), (-34, 230), (-8, 180), (60, 120)))}
  <circle cx="110" cy="40" r="50" fill="{AMBER}"/><circle cx="110" cy="40" r="36" fill="none" stroke="#FFFFFF" stroke-width="4"/>
  <path d="M90,84 l-14,50 l22,-14 l12,18 l4,-54 z" fill="{RED}"/>
</g>
<path d="M620,560 L600,680 L700,680 L680,560 Z" fill="#FFF4C2" opacity=".85"/>
<path d="M600,620 L700,620 L700,680 L600,680 Z" fill="#F6D44A" opacity=".9"/>
<path d="M700,590 q40,0 40,40 q0,30 -40,30" fill="none" stroke="#FFF4C2" stroke-width="10"/>
<circle cx="820" cy="650" r="30" fill="#F6D44A"/><path d="M820,620 v60 M790,650 h60" stroke="#FFF4C2" stroke-width="4"/>''',
        "Lemonade stand with a framed kiosk license and tape rolls to lend")


# 8 --------------------------------------------------------------------------
def field_manual_vol4() -> str:
    """A thick government pocket manual with the DCDTI seal, clips and bands."""
    return product_stage(f'''
{shadow(700, 1180, 450, 60)}
<path d="M880,360 L1010,265 L1010,1060 L880,1160 Z" fill="#F4EEDF"/>
{"".join(f'<line x1="880" y1="{y}" x2="1010" y2="{y - 96}" stroke="#DED4BF" stroke-width="3"/>' for y in range(400, 1160, 26))}
<path d="M380,360 L510,265 L1010,265 L880,360 Z" fill="#2A4C78"/>
<rect x="380" y="360" width="500" height="800" rx="6" fill="{NAVY}"/>
<rect x="380" y="360" width="60" height="800" fill="#142942"/>
<rect x="470" y="420" width="360" height="8" fill="{AMBER}"/>
<rect x="470" y="1080" width="360" height="8" fill="{AMBER}"/>
{nest(dcdti_seal(), 520, 500, 260)}
{BLACK.line("IV", 650, 960, 120, AMBER, anchor="middle")}
{BOLD.line("FIELD MANUAL", 650, 1030, 30, SILVER_LIGHT, track=5, anchor="middle")}
<g transform="translate(300 1180) rotate(-20)">
  <path d="M-70,40 L0,-50 L70,40 Z" fill="#1F2328"/>
  <path d="M-40,-10 L-50,-110 L50,-110 L40,-10" fill="none" stroke="{SILVER}" stroke-width="9" stroke-linejoin="round"/>
</g>
<g transform="translate(1110 1230) rotate(30)">
  <path d="M-55,30 L0,-40 L55,30 Z" fill="#1F2328"/>
  <path d="M-30,-6 L-40,-90 L40,-90 L30,-6" fill="none" stroke="{SILVER}" stroke-width="8" stroke-linejoin="round"/>
</g>
<ellipse cx="1080" cy="1340" rx="110" ry="40" fill="none" stroke="{RED}" stroke-width="9" transform="rotate(-10 1080 1340)"/>
<ellipse cx="320" cy="1350" rx="90" ry="30" fill="none" stroke="{AMBER_DEEP}" stroke-width="8" transform="rotate(8 320 1350)"/>
<ellipse cx="1060" cy="1320" rx="80" ry="28" fill="none" stroke="{AMBER_DEEP}" stroke-width="8" transform="rotate(20 1060 1320)"/>''',
        "DCDTI Field Manual Vol. IV with binder clips and rubber bands")


# 9 --------------------------------------------------------------------------
def fy2014_surplus_crate() -> str:
    """A wooden surplus crate of tape with ceremonial scissors and a stencil."""
    planks = "".join(f'<line x1="250" y1="{y}" x2="1020" y2="{y}" stroke="{WOOD_DARK}" stroke-width="5"/>' for y in (790, 960, 1130))
    rolls = "".join(roll_3q(x, y, 120, 50, f"c{i}") for i, (x, y) in enumerate(((430, 590), (690, 560), (930, 600), (560, 660), (830, 680))))
    return product_stage(f'''
{shadow(700, 1300, 520, 60)}
<path d="M250,620 L420,500 L1190,500 L1020,620 Z" fill="#6E4A27"/>
{rolls}
<path d="M1020,620 L1190,500 L1190,1180 L1020,1300 Z" fill="{WOOD_DARK}"/>
<rect x="250" y="620" width="770" height="680" fill="{WOOD}"/>
{planks}
<rect x="250" y="620" width="770" height="40" fill="{WOOD_LIGHT}"/>
<rect x="250" y="620" width="56" height="680" fill="{WOOD_LIGHT}" opacity=".6"/>
<rect x="964" y="620" width="56" height="680" fill="{WOOD_LIGHT}" opacity=".6"/>
<g opacity=".45">{BLACK.line("FY2014", 635, 1060, 150, "#3B2614", track=6, anchor="middle")}</g>
<g opacity=".4">{BOLD.line("SURPLUS · SILVER", 635, 1180, 40, "#3B2614", track=8, anchor="middle")}</g>
<g transform="translate(1000 1150) rotate(-28)">
  <path d="M0,0 L-420,-34 L-420,-14 Z" fill="{SILVER_LIGHT}" stroke="{SILVER_DARK}" stroke-width="3"/>
  <path d="M0,0 L-410,40 L-410,22 Z" fill="{SILVER}" stroke="{SILVER_DARK}" stroke-width="3"/>
  <circle cx="60" cy="-46" r="48" fill="none" stroke="{AMBER}" stroke-width="22"/>
  <circle cx="70" cy="58" r="48" fill="none" stroke="{AMBER}" stroke-width="22"/>
  <circle cx="0" cy="0" r="10" fill="{AMBER_DEEP}"/>
</g>
<g transform="translate(330 640)">
  <path d="M0,0 C-60,-70 -120,-10 -60,20 Z" fill="{RED}"/>
  <path d="M0,0 C60,-70 120,-10 60,20 Z" fill="{RED}"/>
  <path d="M-6,8 L-40,110 L-10,96 L0,8 M6,8 L40,110 L10,96 L0,8" fill="{RED}"/>
  <circle r="16" fill="#8E1C16"/>
</g>''', "FY2014 surplus crate of silver tape with ceremonial scissors")


# 10 -------------------------------------------------------------------------
def patch_kit_99haz() -> str:
    """A hazard-striped patch kit box, recalled, with a faint caramel drip."""
    x, y, w, h, d = 330, 560, 640, 640, 260
    stripes = "".join(f'<path d="M{x + i * 80},{y + 470} l60,0 l-90,110 l-60,0 z" fill="#1F2328"/>' for i in range(10))
    return product_stage(f'''
{shadow(720, 1230, 480, 60)}
<ellipse cx="560" cy="1260" rx="140" ry="22" fill="{CARAMEL}" opacity=".55"/>
{box(x, y, w, h, d, AMBER, AMBER_DEEP, "#FFD27A")}
<clipPath id="front"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>
<g clip-path="url(#front)">
  <rect x="{x}" y="{y + 470}" width="{w}" height="110" fill="{AMBER}"/>{stripes}
</g>
<rect x="{x}" y="{y + 60}" width="{w}" height="130" fill="{INK}"/>
{BLACK.line("99-HAZ", x + w / 2, y + 160, 100, AMBER, track=6, anchor="middle")}
{BOLD.line("SELF-HEATING PATCH KIT", x + w / 2, y + 260, 30, INK, track=4, anchor="middle")}
<g transform="translate({x + 170} {y + 370})">
  <polygon points="0,-70 76,60 -76,60" fill="none" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>
  <rect x="-7" y="-26" width="14" height="50" rx="5" fill="{INK}"/><circle cy="42" r="8" fill="{INK}"/>
</g>
<path d="M520,{y + h} C520,{y + h + 30} 530,{y + h + 52} 540,{y + h + 66} C552,{y + h + 84} 540,{y + h + 96} 530,{y + h + 90} C516,{y + h + 82} 522,{y + h + 60} 510,{y + h + 30} Z" fill="{CARAMEL}" opacity=".85"/>
<g transform="translate({x + 440} {y + 380}) rotate(-10) scale(.85)">
  <rect x="-200" y="-56" width="400" height="112" rx="14" fill="{WHITE}" stroke="{RED}" stroke-width="10"/>
  {BLACK.line("RECALLED", 0, 26, 64, RED, track=6, anchor="middle")}
</g>''', "Recalled 99-HAZ self-heating pothole patch kit")


PRODUCTS = {
    "bgi-tape-dispenser-3d": tape_dispenser_3d,
    "bgi-pothole-bridging-permit": pothole_bridging_permit,
    "bgi-ez-nope-bypass-stamp": ez_nope_bypass_stamp,
    "bgi-zip-tie-addendum": zip_tie_addendum,
    "bgi-kiosk-license": kiosk_license,
    "bgi-field-manual-vol4": field_manual_vol4,
    "bgi-fy2014-surplus-crate": fy2014_surplus_crate,
    "bgi-99haz-patch-kit": patch_kit_99haz,
}
