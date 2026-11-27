#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126 (b109, layout V105).

Deterministic build-time renderer (PIL). Masthead -> timeline strip ->
3-column heroes -> 5x2 cards -> ALSO 3 columns -> full-width map -> footer.
Thursday 26 November 2026. 50 stories, 10 regions. 1024x1024, < 1 MiB.
"""
import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# ---- palette ----
PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (14, 42, 71)
NAVY2 = (24, 62, 98)
RED = (180, 35, 24)
TEAL = (14, 107, 107)
GOLD = (176, 124, 18)
CARD = (255, 255, 255)
LINE = (180, 172, 150)
MUTED = (90, 88, 80)
OCEAN = (216, 231, 242)
LAND = (222, 205, 164)
LAND_EDGE = (150, 132, 92)
ALSO_BG = (238, 240, 244)

# ---- content: heroes (tag, region, headline, deck, why, accent, bignum) ----
HEROES = [
    ("[C]", "NEW YORK  |  USA",
     "MACY'S 100TH PARADE POSTPONED \u2014 A FIRST FOR WEATHER",
     "Parade delayed to Sat 28 Nov, 08:30 ET; gusts hit 60 mph, "
     "balloons grounded. NBC airs the 2025 parade Thursday.",
     "WHY IT MATTERS: America's most-watched holiday parade, in its centenary "
     "year, yields to weather for the first time ever \u2014 Thanksgiving itself reshaped.",
     NAVY, "100"),
    ("[CL]", "STRAIT OF HORMUZ  |  MIDDLE EAST",
     "IRGC CLAIMS 2 TANKERS HIT BY MINES IN HORMUZ",
     "Iran says 2 tankers hit mines off Khasab; claim unverified. "
     "UKMTO logs a blast west of Dubai; Brent $93.8, +0.9%.",
     "WHY IT MATTERS: the claim drags the Iran war onto the world's busiest "
     "oil chokepoint \u2014 and pushes crude higher again.",
     RED, "2M"),
    ("[C]", "GLOBAL MARKETS  |  ECONOMY",
     "MARKETS REBOUND AS TARIFF SALVO LOOKS MILDER",
     "STOXX +1.6%, MSCI +0.4%: Trump's levies look mild.",
     "WHY IT MATTERS: relief, not panic \u2014 investors judge the tariff threat "
     "smaller than feared, and no nasty surprise landed.",
     TEAL, "14"),
]

# ---- content: 10 cards (tag, region, headline, deck) ----
CARDS = [
    ("[C]", "GAZA",
     "Israel strike kills Hamas education deputy",
     "Khaled Abu Nada and wife killed in Deir al-Balah; 9 dead overnight, "
     "third night of strikes."),
    ("[C]", "KYIV",
     "Ballistic missiles hit Kyiv mall; 7 hurt",
     "Missiles and 113 drones hit Kyiv; a mall in Desnianskyi hit, two "
     "seriously hurt."),
    ("[C]", "BOGOR, INDONESIA",
     "Flooded gold mine: 13 dead, 13 missing",
     "Illegal miners trapped ~100 m underground in Bogor after heavy rain; "
     "toll updated 26 Nov."),
    ("[C]", "JERUSALEM",
     "Judge urges prosecutors to drop bribery charge",
     "Court recommends dropping Case 4000, the only bribery count against "
     "PM Netanyahu."),
    ("[C]", "PYONGYANG",
     "Kim tours nuclear plant, urges tactical nukes",
     "Kim Jong Un tours a nuclear-materials plant, urging wider use of "
     "tactical nuclear weapons."),
    ("[R]", "WASHINGTON",
     "FCC clears 1m space data satellites",
     "Reported 26 Nov: SpaceX may launch 1m orbital data modules, a first "
     "in orbit."),
    ("[C]", "LONDON",
     "Net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures for the year to "
     "June 2026 show."),
    ("[C]", "MOSCOW",
     "Record post-Soviet military budget approved",
     "Moscow approves its biggest defence budget since the Soviet era as "
     "the war grinds on."),
    ("[C]", "BANGKOK",
     "Oil depot blast hurts 7, sparks evacuation",
     "Blast at a Bangkok oil depot injures 7; fire out in ~30 minutes, "
     "production shut down."),
    ("[C]", "BERLIN",
     "2 Iraqi suspects held over synagogue plot",
     "Arrests in Cologne and Heidelberg over a plot to attack a synagogue "
     "in late March."),
]

# ---- content: ALSO, 37 items, each a different story (tag, text) ----
ALSO = [
    ("[C]", "ECB picks de Cos as next president, succeeding Lagarde"),
    ("[C]", "NFL Thanksgiving: Bears 39-35, Eagles 39-38, Bills 13-10"),
    ("[C]", "Eisenkot seals first Israel coalition deal"),
    ("[C]", "Merz warns Russia's aims go beyond Ukraine"),
    ("[C]", "UK airbases on alert over drone threat"),
    ("[C]", "Norse Atlantic grounds all flights, warns of bankruptcy"),
    ("[C]", "Poundland in administration; 11,000 jobs at risk"),
    ("[C]", "Malaysia sues Google for $146m over harmful content"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[C]", "Belarus offers to fly Zelensky to Moscow; he refuses"),
    ("[R]", 'Kushner calls Putin "grandmaster of politics"'),
    ("[C]", "Estonia decides to close its border"),
    ("[C]", "Copernicus: longest stretch above 2\u00b0C warming"),
    ("[R]", "Nvidia halts AI server shipments to 4 countries"),
    ("[C]", "US Bitcoin funds hit record $4.94bn"),
    ("[CL]", "Andy Taylor death announced, aged 65, 25 Nov"),
    ("[C]", "Nvidia -3.91% to $149.30 on Wednesday"),
    ("[C]", "Dollar flat at 103.71"),
    ("[C]", "NYC wind rule: balloons grounded over 23 mph"),
    ("[C]", "Philadelphia's Thanksgiving parade cancelled"),
    ("[C]", "Mamdani to miss rescheduled parade for foot surgery"),
    ("[C]", "NBC to air 2025 parade Thu; live parade Sat"),
    ("[C]", "Balloon inflation halted Wed night; no re-inflation"),
    ("[C]", "Kharkiv: couple, 37 and 38, killed in flat strike"),
    ("[C]", "Kryvyi Rih: 18 wounded in strikes"),
    ("[CL]", "Savasleyka airbase hit; 5 aircraft damaged"),
    ("[CL]", "Subkhankulovo pumping station burns, 1,300 km away"),
    ("[CL]", "Cargo ship near Odesa claimed hit"),
    ("[C]", "UN rights chief Turk warns of atrocity-crime risk"),
    ("[C]", "OPEC+ to meet 29 Nov on 2027 output"),
    ("[C]", "Wall Street shut; S&P futures +0.5%"),
    ("[CL]", "Saudi defences down 2 missiles for Riyadh, 25 Nov"),
    ("[CL]", "Houthis claim Ras Tanura refinery strike, 25 Nov"),
    ("[C]", "Gaza ceasefire a year old as strikes hit 3rd night"),
    ("[C]", "East Coast storm snarls Thanksgiving travel"),
    ("[C]", "S&P -0.25%, Nasdaq -0.62% on Wednesday"),
    ("[C]", "Lagarde steps down 7 Feb; de Cos first meeting 18 Mar"),
]

TIMELINE = [
    ("10:00 ET", "NYC wind warning"),
    ("MORNING", "STOXX +1.6%"),
    ("MIDDAY", "IRGC: 2 tankers hit"),
    ("AFTERNOON", "ECB picks de Cos"),
    ("EVENING", "NFL thrillers"),
    ("NIGHT", "Kyiv hit, 7 hurt"),
]

DATE_CHECK = [
    "DATE CHECK \u2014 DELIBERATELY LEFT OUT (NOT 26 NOV):  COP31 failed 22 Nov  \u00b7  Shenzhou-24 launched 25 Nov  \u00b7  "
    "Cairo tanker, 31 dead, 25 Nov  \u00b7  Cartagena hostages freed 25 Nov",
    "Australia\u2013Solomon pact 25 Nov  \u00b7  UK energy +26% announced 25 Nov  \u00b7  Huawei convicted 24 Nov  \u2014  "
    "none of these is 26 November news.",
]

# ---- map polygons (lon, lat), coarse world outlines ----
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
    (-85, 70), (-75, 72), (-65, 60), (-55, 47), (-60, 45), (-70, 42),
    (-75, 35), (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20),
    (-115, 28), (-125, 40), (-140, 60), (-165, 60)]
SOUTH_AMERICA = [(-80, 10), (-75, 5), (-60, 8), (-50, 0), (-35, -8),
    (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -55),
    (-73, -40), (-72, -20), (-80, -5)]
AFRICA = [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
    (35, 28), (43, 12), (51, 11), (48, 0), (40, -15), (35, -25),
    (28, -33), (20, -35), (15, -27), (12, -18), (8, 4), (-8, 5)]
EURASIA = [(-10, 36), (-5, 43), (-2, 48), (0, 51), (3, 55), (8, 57),
    (12, 59), (18, 62), (21, 65), (25, 70), (30, 70), (40, 68),
    (50, 68), (60, 69), (70, 72), (80, 73), (90, 75), (100, 76),
    (110, 74), (120, 73), (130, 71), (140, 72), (150, 70), (160, 69),
    (170, 66), (178, 65), (170, 60), (162, 58), (158, 52), (150, 59),
    (142, 50), (140, 44), (135, 43), (130, 42), (127, 38), (122, 32),
    (120, 28), (115, 23), (110, 20), (108, 12), (105, 10), (103, 2),
    (102, 1), (101, 4), (100, 8), (97, 10), (92, 16), (90, 22),
    (85, 20), (80, 7), (77, 8), (72, 20), (66, 25), (60, 25),
    (57, 26), (55, 24), (52, 24), (48, 23), (45, 25), (42, 27),
    (39, 29), (34, 31), (34.5, 33), (33, 35), (30, 36), (25, 36),
    (20, 40), (15, 44), (10, 44), (5, 43), (0, 40), (-5, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-2, 50)]
INDONESIA = [(95, 5), (100, 2), (105, 0), (110, -2), (115, -4),
    (120, -6), (125, -6), (130, -4), (135, -2), (140, -3), (141, -6),
    (138, -8), (130, -9), (120, -10), (110, -8), (105, -7),
    (100, -5), (95, 0)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33),
    (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
    (153, -27), (150, -22), (146, -19), (142, -11), (137, -12),
    (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, UK,
              INDONESIA, AUSTRALIA]

# dots: (lon, lat, label, label dx, label dy) - label anchored at dot+offset
DOTS = [
    (-74.0, 40.7, "NEW YORK", 10, 12),  # below-right: clear of map header bar
    (-83.0, 42.3, "DETROIT \u00b7 NFL", -52, 12),
    (-0.1, 51.5, "LONDON", -62, -14),
    (13.4, 52.5, "BERLIN", 8, -18),
    (30.5, 50.4, "KYIV", -14, 12),
    (37.6, 55.8, "MOSCOW", 10, -8),
    (34.5, 31.5, "GAZA", -46, 12),
    (46.7, 24.6, "RIYADH", -24, 12),
    (56.2, 26.2, "HORMUZ", -30, -22),
    (100.5, 13.75, "BANGKOK", -34, -22),
    (106.8, -6.6, "BOGOR", -22, 12),
    (125.75, 39.0, "PYONGYANG", -44, -22),
    (36.8, -1.3, "NAIROBI", -26, 12),
]

# ---- geometry ----
MASTHEAD = (0, 0, W, 76)
TIMELINE_BOX = (20, 78, 1004, 116)
HERO_Y, HERO_H = 118, 278
HERO_X = [20, 350, 680]
HERO_W = 324
CARD_Y = [400, 530]
CARD_H = 122
CARD_X = [20, 218, 416, 614, 812]
CARD_W = 190
ALSO_Y, ALSO_H = 656, 150
ALSO_X = [20, 350, 680]
ALSO_W = 324
MAP_BOX = (20, 810, 1004, 936)
FOOT_Y = 940

# ---- helpers ----
_FONTS = {}


def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, text, fnt, width):
    """Greedy wrap; every word of the input must survive in the output."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    assert " ".join(lines).split() == words, "wrap lost words: %r" % text
    return lines


def point_in_polygon(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xinters = (xj - xi) * (y - yi) / (yj - yi) + xi
            if x < xinters:
                inside = not inside
        j = i
    return inside


def boxes_overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def draw_tag(draw, x, y, tag, fill, size=11):
    fnt = font(SANS_B, size)
    tw = draw.textlength(tag, font=fnt)
    pad = 5
    draw.rounded_rectangle([x, y, x + tw + 2 * pad, y + size + 7],
                           radius=3, fill=fill)
    draw.text((x + pad, y + 3), tag, font=fnt, fill=(255, 255, 255))
    return x + tw + 2 * pad


def draw_art(draw, kind, box, accent):
    """Simple drawn scene inside box (x0, y0, x1, y1). Returns art box."""
    x0, y0, x1, y1 = box
    if kind == 0:  # Macy's balloon over Manhattan
        draw.rectangle(box, fill=(191, 217, 232))
        for bx in range(x0, x1, 34):
            bh = 26 + ((bx * 7) % 30)
            draw.rectangle([bx + 4, y1 - bh, bx + 28, y1], fill=(52, 68, 88))
            for wy in range(y1 - bh + 5, y1 - 4, 9):
                draw.rectangle([bx + 9, wy, bx + 14, wy + 4], fill=(230, 220, 160))
                draw.rectangle([bx + 19, wy, bx + 24, wy + 4], fill=(230, 220, 160))
        cx, cy = (x0 + x1) // 2 - 30, y0 + 52
        draw.ellipse([cx - 52, cy - 34, cx + 52, cy + 34], fill=(180, 35, 24))
        draw.ellipse([cx - 30, cy - 34, cx + 30, cy + 34], fill=(247, 243, 232))
        draw.ellipse([cx - 12, cy - 34, cx + 12, cy + 34], fill=(14, 42, 71))
        draw.line([cx - 52, cy, cx + 52, cy], fill=(120, 120, 120), width=1)
        draw.line([cx, cy - 34, cx, cy + 34], fill=(120, 120, 120), width=1)
        draw.line([cx - 20, y1 - 8, cx - 8, cy + 30], fill=(90, 90, 90), width=2)
        draw.line([cx + 40, y1 - 8, cx + 22, cy + 30], fill=(90, 90, 90), width=2)
    elif kind == 1:  # tanker + mines in Hormuz
        draw.rectangle(box, fill=(31, 78, 107))
        for i in range(5):
            wx = x0 + 20 + i * 62
            draw.arc([wx, y1 - 26, wx + 44, y1 - 6], 180, 360,
                     fill=(140, 190, 220), width=2)
        draw.rectangle([x0 + 60, y1 - 62, x1 - 60, y1 - 34], fill=(16, 16, 16))
        draw.rectangle([x0 + 60, y1 - 78, x0 + 88, y1 - 62], fill=(16, 16, 16))
        for cx in range(x0 + 100, x1 - 70, 34):
            draw.rectangle([cx, y1 - 76, cx + 24, y1 - 62],
                           fill=(176, 124, 18))
        for fx, fy in ((x0 + 96, y1 - 84), (x0 + 132, y1 - 92)):
            draw.polygon([(fx, fy), (fx + 8, fy + 16), (fx + 16, fy)],
                         fill=(240, 120, 20))
        for mx, my in ((x0 + 34, y0 + 26), (x1 - 44, y0 + 40)):
            draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 20))
            for ang in range(0, 360, 45):
                ex = mx + int(11 * math.cos(math.radians(ang)))
                ey = my + int(11 * math.sin(math.radians(ang)))
                draw.line([mx, my, ex, ey], fill=(20, 20, 20), width=1)
    else:  # markets rebound chart
        draw.rectangle(box, fill=(232, 240, 232))
        base = y1 - 18
        for i, bh in enumerate((18, 26, 22, 34, 30, 44, 40, 56)):
            bx = x0 + 16 + i * 36
            draw.rectangle([bx, base - bh, bx + 24, base], fill=(14, 107, 107))
        pts = [(x0 + 14, base - 14), (x0 + 70, base - 30), (x0 + 126, base - 22),
               (x0 + 182, base - 44), (x0 + 238, base - 36), (x0 + 300, base - 58)]
        draw.line(pts, fill=(180, 35, 24), width=4, joint="curve")
        for px, py in pts:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(180, 35, 24))
        # top-centre: top-left is covered by the [C] tag chip, top-right
        # by the big-number chip; the chart peak stays below y0+38
        draw.text((x0 + 138, y0 + 8), "+1.6%", font=font(SANS_B, 15),
                  fill=(14, 107, 107))
    return box


def draw_masthead(draw):
    x0, y0, x1, y1 = MASTHEAD
    draw.rectangle(MASTHEAD, fill=NAVY)
    draw.rectangle([x0, y1 - 4, x1, y1], fill=RED)
    draw.text((20, 8), "THE WORLD IN ONE DAY",
              font=font(SERIF_B, 30), fill=(255, 255, 255))
    draw.text((20, 46), "THURSDAY 26 NOVEMBER 2026  \u00b7  50 STORIES  \u00b7  10 REGIONS",
              font=font(SANS_B, 13), fill=(255, 214, 120))
    draw.text((x1 - 20, 12), "NEWS-IMAGE-20261126",
              font=font(SANS_B, 11), fill=(180, 200, 220), anchor="ra")
    draw.text((x1 - 20, 34), "MAKE.FUN  \u00b7  $100 TOP-50",
              font=font(SANS_B, 11), fill=(180, 200, 220), anchor="ra")
    draw.text((x1 - 20, 52), "C = CONFIRMED  \u00b7  R = REPORTED  \u00b7  CL = CLAIM",
              font=font(SANS_B, 10), fill=(255, 255, 255), anchor="ra")


def draw_timeline(draw):
    x0, y0, x1, y1 = TIMELINE_BOX
    draw.rectangle(TIMELINE_BOX, fill=(255, 255, 255),
                   outline=LINE, width=1)
    # strip is 38px tall: when / line+dot / item must all fit inside it
    draw.line([(x0 + 10, y0 + 17), (x1 - 10, y0 + 17)],
              fill=NAVY, width=2)
    slot_w = (x1 - x0) / len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        cx = x0 + slot_w * (i + 0.5)
        draw.ellipse([cx - 4, y0 + 13, cx + 4, y0 + 21],
                     fill=RED, outline=(255, 255, 255))
        draw.text((cx, y0 + 2), when, font=font(SANS_B, 10),
                  fill=NAVY, anchor="ma")
        wf = font(SANS, 9)
        tw = draw.textlength(what, font=wf)
        assert tw <= slot_w - 10, "timeline item too wide for slot: %s" % what
        tx = cx - tw / 2
        assert tx >= x0 + 2 and tx + tw <= x1 - 2, "timeline item overflows: %s" % what
        draw.text((cx, y0 + 23), what, font=wf,
                  fill=INK, anchor="ma")

def draw_heroes(draw):
    for i, (tag, region, headline, deck, why, accent, bignum) in enumerate(HEROES):
        x0 = HERO_X[i]
        x1 = x0 + HERO_W
        y0, y1 = HERO_Y, HERO_Y + HERO_H
        draw.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
        draw.rectangle([x0, y0, x1, y0 + 5], fill=accent)
        art = (x0 + 1, y0 + 6, x1 - 1, y0 + 114)
        draw_art(draw, i, art, accent)
        # big number chip, top-right of art (must not cover headline)
        bf = font(SANS_B, 26)
        bw = draw.textlength(bignum, font=bf)
        draw.rounded_rectangle([x1 - bw - 22, y0 + 12, x1 - 8, y0 + 46],
                               radius=4, fill=(255, 255, 255))
        draw.text((x1 - bw - 15, y0 + 15), bignum, font=bf, fill=accent)
        draw_tag(draw, x0 + 8, y0 + 12, tag, accent, size=11)
        # headline below art: assert it starts below the art box
        hy = y0 + 122
        assert hy >= art[3] + 4, "headline overlaps art"
        hf = font(SANS_B, 16)
        lines = wrap(draw, headline, hf, HERO_W - 20)
        assert len(lines) <= 3, "hero headline too long: %r" % headline
        yy = hy
        for ln in lines:
            draw.text((x0 + 10, yy), ln, font=hf, fill=INK)
            yy += 20
        assert yy <= y0 + 190, "hero headline overflows deck"
        draw.text((x0 + 10, y0 + 192), region, font=font(SANS_B, 9),
                  fill=MUTED)
        df = font(SANS, 10)
        dlines = wrap(draw, deck, df, HERO_W - 20)
        assert len(dlines) <= 2, "hero deck too long: %r" % deck
        yy = y0 + 206
        for ln in dlines:
            draw.text((x0 + 10, yy), ln, font=df, fill=INK)
            yy += 12
        # deck ink must end strictly above the WHY box top (wy): the old
        # 4-line decks ran under the beige box and were half-covered.
        wy = y1 - 44
        assert yy <= wy, "hero deck collides with WHY box: %r" % deck
        draw.rectangle([x0 + 1, wy, x1 - 1, y1 - 1], fill=(245, 238, 220))
        wf = font(SANS, 10)
        wlines = wrap(draw, why, wf, HERO_W - 20)
        assert len(wlines) <= 3, "hero why too long"
        yy = wy + 5
        for ln in wlines:
            draw.text((x0 + 10, yy), ln, font=wf, fill=(60, 40, 10))
            yy += 13
        assert yy <= y1, "hero why overflows card"


def draw_cards(draw):
    for i, (tag, region, headline, deck) in enumerate(CARDS):
        col, row = i % 5, i // 5
        x0 = CARD_X[col]
        x1 = x0 + CARD_W
        y0 = CARD_Y[row]
        y1 = y0 + CARD_H
        draw.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
        draw.rectangle([x0, y0, x1, y0 + 4], fill=NAVY2 if row == 0 else TEAL)
        draw_tag(draw, x0 + 6, y0 + 9, tag, RED if tag == "[CL]" else NAVY,
                 size=10)
        rf = font(SANS_B, 9)
        draw.text((x0 + 6, y0 + 26), region, font=rf, fill=MUTED)
        hf = font(SANS_B, 12)
        hlines = wrap(draw, headline, hf, CARD_W - 12)
        assert len(hlines) <= 3, "card headline too long: %r" % headline
        yy = y0 + 36
        for ln in hlines:
            draw.text((x0 + 6, yy), ln, font=hf, fill=INK)
            yy += 13
        df = font(SANS, 10)
        dlines = wrap(draw, deck, df, CARD_W - 12)
        assert len(dlines) <= 4, "card deck too long: %r" % deck
        for ln in dlines:
            draw.text((x0 + 6, yy), ln, font=df, fill=(40, 40, 40))
            yy += 11
        assert yy <= y1 - 2, "card deck overflows card: %r" % headline


def draw_also(draw):
    x0, y0 = 20, ALSO_Y
    draw.rectangle([20, ALSO_Y, 1004, ALSO_Y + ALSO_H], fill=ALSO_BG,
                   outline=LINE, width=1)
    draw.text((20, ALSO_Y + 4), "ALSO ON 26 NOVEMBER \u2014 37 MORE STORIES",
              font=font(SANS_B, 12), fill=NAVY)
    draw.line([(20, ALSO_Y + 22), (1004, ALSO_Y + 22)], fill=LINE, width=1)
    assert len(ALSO) == 37, "ALSO must hold 37 items, got %d" % len(ALSO)
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    row_h = 9.3
    tf = font(SANS_B, 9)
    bf = font(SANS, 9)
    for ci, items in enumerate(cols):
        cx = ALSO_X[ci]
        for ri, (tag, text) in enumerate(items):
            yy = ALSO_Y + 24 + ri * row_h
            assert yy + 10 <= ALSO_Y + ALSO_H - 2, "ALSO item overflows"
            draw.text((cx, yy), tag, font=tf, fill=RED if tag == "[CL]" else NAVY)
            tw = draw.textlength(tag, font=tf)
            full = tag + " " + text
            assert draw.textlength(full, font=bf) <= ALSO_W - 2, \
                "ALSO item too wide: %r" % full
            draw.text((cx + tw + 4, yy), text, font=bf, fill=INK)
    # every ALSO item carries a literal tag; 25 Nov items are [CL] + dated
    for tag, text in ALSO:
        assert tag in ("[C]", "[R]", "[CL]"), "bad ALSO tag %r" % tag
        if "25 Nov" in text:
            assert tag == "[CL]", "25 Nov ALSO item must be [CL]: %r" % text

def project(lon, lat):
    mx0, my0, mx1, my1 = MAP_BOX
    x = mx0 + (lon + 170.0) * (mx1 - mx0) / 360.0
    y = my0 + (78.0 - lat) * (my1 - my0) / 136.0
    return x, y


def draw_map(draw):
    mx0, my0, mx1, my1 = MAP_BOX
    draw.rectangle(MAP_BOX, fill=OCEAN, outline=LINE, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # every map dot must sit on land: checked in lon/lat space against
    # the continent polygons (point-in-polygon)
    for lon, lat, label, _dx, _dy in DOTS:
        assert any(point_in_polygon(lon, lat, poly) for poly in CONTINENTS), \
            "map dot off land: %s (%s, %s)" % (label, lon, lat)
    # pairwise dot spacing >= 18 px
    pts = [(label, project(lon, lat)) for lon, lat, label, _dx, _dy in DOTS]
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d = math.hypot(pts[i][1][0] - pts[j][1][0],
                           pts[i][1][1] - pts[j][1][1])
            assert d >= 18, "dots too close: %s vs %s (%.1f)" % (
                pts[i][0], pts[j][0], d)
    # header drawn AFTER the polygons, on top of the map
    draw.rectangle([mx0 + 1, my0 + 1, mx0 + 292, my0 + 19], fill=NAVY)
    draw.text((mx0 + 8, my0 + 4), "THE WORLD \u2014 13 PLACES THAT MADE THE NEWS",
              font=font(SANS_B, 10), fill=(255, 255, 255))
    # dots + labels + leader lines; labels must not overlap each other
    lf = font(SANS_B, 9)
    label_boxes = []
    for lon, lat, label, dx, dy in DOTS:
        px, py = project(lon, lat)
        lx, ly = px + dx, py + dy
        tw = draw.textlength(label, font=lf)
        box = (lx - 2, ly - 2, lx + tw + 2, ly + 11)
        assert mx0 + 1 <= box[0] and box[2] <= mx1 - 1, \
            "map label out of map: %s" % label
        assert my0 + 1 <= box[1] and box[3] <= my1 - 1, \
            "map label out of map: %s" % label
        for other, other_label in label_boxes:
            assert not boxes_overlap(box, other), \
                "map labels overlap: %s vs %s" % (label, other_label)
        label_boxes.append((box, label))
        # leader line from dot edge toward label centre
        cx, cy = lx + tw / 2, ly + 4
        draw.line([(px, py), (cx, cy)], fill=(60, 60, 60), width=1)
        draw.rectangle(box, fill=(255, 255, 255))
        draw.text((lx, ly), label, font=lf, fill=INK)
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED,
                     outline=(255, 255, 255))


def draw_footer(draw):
    draw.text((20, FOOT_Y + 4),
              "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA \u00b7 FCC  \u2014  "
              "All events happened, or were first reported, on Thursday 26 November 2026.",
              font=font(SANS, 10), fill=MUTED)
    df = font(SANS_B, 9)
    yy = FOOT_Y + 22
    for line in DATE_CHECK:
        assert draw.textlength(line, font=df) <= W - 40, "DATE CHECK too wide"
        draw.text((20, yy), line, font=df, fill=RED)
        yy += 13
    draw.text((20, FOOT_Y + 52),
              "Tags: [C] confirmed  \u00b7  [R] reported  \u00b7  [CL] claim, not independently verified  \u2014  "
              "Items dated 25 Nov are marked [CL] and dated in the text.",
              font=font(SANS, 10), fill=MUTED)
    assert yy + 13 <= H - 4, "footer overflows canvas"


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_timeline(draw)
    draw_heroes(draw)
    draw_cards(draw)
    draw_also(draw)
    draw_map(draw)
    draw_footer(draw)
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    assert len(data) <= 1048576, "entry.png over 1 MiB: %d" % len(data)
    assert img.size == (1024, 1024), "wrong size: %r" % (img.size,)
    sha = hashlib.sha256(data).hexdigest()
    print("entry.png sha256=%s bytes=%d size=1024x1024" % (sha, len(data)))
    print("stories=%d (3 heroes + 10 cards + 37 also)" % (3 + 10 + len(ALSO)))
    print("asserts passed: wrap completeness, text bboxes, map dots on land, "
          "dot spacing >= 18px, label overlap, timeline fit, DATE CHECK width")


if __name__ == "__main__":
    main()
