#!/usr/bin/env python3
"""Draw entry.png for the 3 December 2026 news-image bounty: one dense
broadsheet page that sums up the day in seventeen dated stories — a masthead,
a schematic world map with eight numbered pins, one lead story with a small
scene, six illustrated cards, six compact rows and a ticker. Pillow and the
DejaVu fonts on this machine do all the drawing; nothing here touches the
network, the clock or any random source, so running it twice writes the same
bytes. Run: python3 generate.py  (writes entry.png next to this file)."""

from PIL import Image
from PIL import ImageDraw, ImageFont
from math import pi, cos, sin

S = 1024
C = {
    "paper": (247, 243, 234), "navy": (20, 33, 61), "red": (179, 38, 30),
    "gold": (201, 162, 39), "sky": (219, 231, 243), "sea": (203, 222, 238),
    "land": (122, 148, 110), "white": (255, 255, 255), "ink": (30, 30, 30),
    "grey": (110, 110, 110), "green": (46, 110, 62),
}
DEJA = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def F(bold, size):
    return ImageFont.truetype(DEJA + ("-Bold.ttf" if bold else ".ttf"), size)


def split_lines(d, text, fnt, width):
    out, line = [], ""
    for w in text.split(" "):
        cand = (line + " " + w).strip()
        if d.textlength(cand, font=fnt) <= width:
            line = cand
        else:
            out.append(line)
            line = w
    if line:
        out.append(line)
    return out


def para(d, x, y, text, fnt, fill, width, gap=1.25):
    for ln in split_lines(d, text, fnt, width):
        d.text((x, y), ln, font=fnt, fill=fill)
        y += round(fnt.size * gap)
    return y


def star5(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        a = -pi / 2 + k * pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * cos(a), cy + rr * sin(a)))
    d.polygon(pts, fill=fill)


def rect(d, x, y, w, h, fill=None, line=None, lw=2):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=line, width=lw)


def badge(d, x, y, n, r, fnt):
    d.ellipse([x - r, y - r, x + r, y + r], fill=C["red"])
    tw = d.textlength(str(n), font=fnt)
    d.text((x - tw / 2, y - fnt.size / 2 + 1), str(n), font=fnt, fill=C["white"])


page = Image.new("RGB", (S, S), C["paper"])
d = ImageDraw.Draw(page)

# ---------------------------------------------------------------- masthead
rect(d, 0, 0, S, 104, fill=C["navy"])
d.text((36, 16), "THE WORLD IN ONE IMAGE", font=F(True, 44), fill=C["white"])
d.text((36, 64), "THURSDAY  3  DECEMBER  2026", font=F(True, 30), fill=C["gold"])
rect(d, S - 218, 20, 182, 64, line=C["gold"], lw=3)
d.text((S - 200, 30), "WORLD", font=F(True, 26), fill=C["white"])
d.text((S - 200, 58), "NEWS", font=F(True, 26), fill=C["white"])

# ------------------------------------------------------------- map strip
MAP_X, MAP_Y, MAP_W, MAP_H = 36, 116, 952, 96
rect(d, MAP_X, MAP_Y, MAP_W, MAP_H, fill=C["sea"], line=C["navy"])


def plot(lon, lat):
    # Equirectangular over the strip; latitude 75 down to -55.
    return (MAP_X + 8 + (lon + 170) / 360.0 * (MAP_W - 16),
            MAP_Y + 6 + (75 - lat) / 130.0 * (MAP_H - 12))


# One compact string per continent: "lon,lat lon,lat ...".
LAND = [
    "-168,66 -140,70 -125,72 -110,73 -95,80 -80,73 -70,62 -55,52 -60,45 -75,35 -80,25 -90,20 -97,16 -105,20 -115,28 -125,40 -125,49 -140,60 -158,58",
    "-80,10 -75,5 -60,0 -50,-5 -35,-8 -40,-20 -48,-28 -58,-38 -65,-45 -70,-52 -73,-40 -72,-20 -80,-5",
    "-10,36 -9,43 -2,48 0,51 5,53 8,57 10,59 18,56 21,55 28,59 30,60 24,65 18,70 12,71 5,60 -5,58 -10,50",
    "-17,15 -10,30 0,35 10,37 20,32 30,31 35,28 40,15 48,11 51,12 43,0 40,-10 35,-20 32,-28 25,-34 18,-35 15,-27 12,-18 9,-2 9,4 -8,5",
    "30,36 35,42 40,45 48,47 55,50 60,55 70,60 80,68 90,72 100,75 110,73 120,72 130,72 140,72 150,70 158,60 162,55 158,50 142,45 135,43 130,38 127,35 122,30 120,25 110,20 108,12 105,8 100,8 95,15 90,22 85,20 80,15 75,8 72,20 68,24 60,25 55,27 50,29 48,30 43,35 40,36 35,36",
    "113,-22 122,-14 132,-12 142,-11 146,-19 150,-22 153,-27 150,-37 140,-38 130,-32 124,-33 115,-35",
]
for poly in LAND:
    pts = [tuple(float(v) for v in p.split(",")) for p in poly.split(" ")]
    d.polygon([plot(lo, la) for lo, la in pts], fill=C["land"])

# (story number, longitude, latitude) — nudged apart where they crowd.
PINS = [(1, -96, 41), (2, 30, 50), (3, 2, 52), (4, -77, 39),
        (5, 116, 40), (6, -64, 44), (7, 14, 41), (8, 84, 28)]
for num, lon, lat in PINS:
    cx, cy = plot(lon, lat)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=C["red"],
              outline=C["white"], width=2)
    tw = d.textlength(str(num), font=F(True, 13))
    d.text((cx - tw / 2, cy - 7), str(num), font=F(True, 13), fill=C["white"])
d.text((MAP_X + 8, MAP_Y + MAP_H - 20), "WHERE IT HAPPENED  ·  SCHEMATIC MAP",
       font=F(True, 13), fill=C["navy"])

# ------------------------------------------------------------- lead story
LX, LY, LW, LH = 36, 224, 952, 168
rect(d, LX, LY, LW, LH, fill=C["white"], line=C["navy"])
# Scene: a Berkshire Hathaway tower in Omaha under a rising gold chart.
ix, iy, iw, ih = LX + 14, LY + 14, 260, LH - 28
rect(d, ix, iy, iw, ih, fill=(240, 232, 214))
rect(d, ix + 30, iy + 34, 80, ih - 64, fill=C["navy"])
rect(d, ix + 24, iy + 26, 92, 8, fill=C["navy"])
for wy in range(44, ih - 38, 16):
    for wx in (42, 62, 82):
        rect(d, ix + wx, iy + wy, 10, 8, fill=C["gold"])
chart = [(ix + 118, iy + 96), (ix + 148, iy + 84), (ix + 172, iy + 90),
         (ix + 198, iy + 62), (ix + 224, iy + 66), (ix + 246, iy + 34)]
d.line(chart, fill=C["red"], width=4)
d.polygon([(ix + 246, iy + 34), (ix + 232, iy + 38), (ix + 244, iy + 48)],
          fill=C["red"])
star5(d, ix + 246, iy + 30, 9, C["gold"])
rect(d, ix, iy + ih - 30, iw, 30, fill=C["navy"])
d.text((ix + 10, iy + ih - 26), "OMAHA, NEBRASKA", font=F(True, 15),
       fill=C["white"])
# Lead text.
tx = LX + 296
d.text((tx, LY + 12), "1  ·  BUSINESS  ·  OBITUARY  ·  3 DEC", font=F(True, 19),
       fill=C["red"])
y = para(d, tx, LY + 38, "WARREN BUFFETT DIES AT 96", F(True, 36), C["navy"],
         LW - 310, 1.05)
para(d, tx, y + 4,
     "The Berkshire Hathaway chairman and the world's most famous investor "
     "dies at 96, ending six decades at the head of the conglomerate he "
     "built from a textile mill.",
     F(False, 20), C["ink"], LW - 310, 1.28)

# ------------------------------------------------------------- icon helpers
def ic_ship(d, x, y, s, col):
    d.polygon([(x, y + s * 0.62), (x + s, y + s * 0.62),
               (x + s * 0.86, y + s * 0.92), (x + s * 0.14, y + s * 0.92)],
              fill=col)
    for k, cc in enumerate([(179, 38, 30), (47, 93, 138), (201, 162, 39)]):
        rect(d, x + s * (0.14 + k * 0.26), y + s * 0.30, s * 0.22, s * 0.32,
             fill=cc)


def ic_drone(d, x, y, s, col):
    d.ellipse([x + s * 0.34, y + s * 0.38, x + s * 0.66, y + s * 0.62], fill=col)
    d.line([x + s * 0.05, y + s * 0.30, x + s * 0.95, y + s * 0.30], fill=col,
           width=3)
    d.line([x + s * 0.05, y + s * 0.70, x + s * 0.95, y + s * 0.70], fill=col,
           width=3)


def ic_branch(d, x, y, s, col):
    d.line([x + s * 0.15, y + s * 0.9, x + s * 0.85, y + s * 0.1], fill=col,
           width=4)
    for t in (0.25, 0.5, 0.75):
        lx = x + s * 0.15 + s * 0.7 * t
        ly = y + s * 0.9 - s * 0.8 * t
        d.ellipse([lx - s * 0.22, ly - s * 0.08, lx, ly + s * 0.08], fill=col)
        d.ellipse([lx, ly - s * 0.08, lx + s * 0.22, ly + s * 0.08], fill=col)


def ic_dome(d, x, y, s, col):
    rect(d, x + s * 0.08, y + s * 0.62, s * 0.84, s * 0.30, fill=col)
    d.pieslice([x + s * 0.22, y + s * 0.12, x + s * 0.78, y + s * 0.68],
               180, 360, fill=col)
    rect(d, x + s * 0.46, y + s * 0.02, s * 0.08, s * 0.14, fill=col)


def ic_ballot(d, x, y, s, col):
    rect(d, x + s * 0.12, y + s * 0.30, s * 0.76, s * 0.62, fill=col)
    rect(d, x + s * 0.30, y + s * 0.16, s * 0.40, s * 0.18, fill=col)
    rect(d, x + s * 0.44, y + s * 0.06, s * 0.12, s * 0.12, fill=C["white"])
    d.text((x + s * 0.38, y + s * 0.48), "✓", font=F(True, int(s * 0.4)),
           fill=C["white"])


def ic_megaphone(d, x, y, s, col):
    d.polygon([(x + s * 0.10, y + s * 0.35), (x + s * 0.55, y + s * 0.20),
               (x + s * 0.55, y + s * 0.80), (x + s * 0.10, y + s * 0.65)],
              fill=col)
    d.polygon([(x + s * 0.55, y + s * 0.20), (x + s * 0.95, y + s * 0.05),
               (x + s * 0.95, y + s * 0.95), (x + s * 0.55, y + s * 0.80)],
              fill=col)
    rect(d, x + s * 0.16, y + s * 0.65, s * 0.18, s * 0.27, fill=col)


def ic_flag(d, x, y, s, col):
    rect(d, x + s * 0.12, y + s * 0.08, s * 0.08, s * 0.84, fill=col)
    d.polygon([(x + s * 0.20, y + s * 0.10), (x + s * 0.88, y + s * 0.10),
               (x + s * 0.88, y + s * 0.48), (x + s * 0.20, y + s * 0.48)],
              fill=C["white"], outline=col)
    d.line([x + s * 0.28, y + s * 0.29, x + s * 0.80, y + s * 0.29],
           fill=C["green"], width=3)


def ic_soldiers(d, x, y, s, col):
    for kx, ky in ((0.28, 0.34), (0.72, 0.34), (0.50, 0.62)):
        d.ellipse([x + s * (kx - 0.14), y + s * (ky - 0.14),
                   x + s * (kx + 0.14), y + s * (ky + 0.14)], fill=col)
        rect(d, x + s * (kx - 0.16), y + s * ky, s * 0.32, s * 0.22, fill=col)


def ic_radar(d, x, y, s, col):
    cx, cy = x + s * 0.5, y + s * 0.5
    for r in (0.44, 0.30, 0.16):
        d.ellipse([cx - s * r, cy - s * r, cx + s * r, cy + s * r],
                  outline=col, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=C["red"])


def ic_school(d, x, y, s, col):
    rect(d, x + s * 0.10, y + s * 0.42, s * 0.80, s * 0.50, fill=col)
    d.polygon([(x + s * 0.04, y + s * 0.42), (x + s * 0.50, y + s * 0.14),
               (x + s * 0.96, y + s * 0.42)], fill=col)
    rect(d, x + s * 0.42, y + s * 0.60, s * 0.16, s * 0.32, fill=C["white"])
    star5(d, x + s * 0.82, y + s * 0.18, s * 0.16, C["red"])


def ic_chip(d, x, y, s, col):
    rect(d, x + s * 0.24, y + s * 0.24, s * 0.52, s * 0.52, fill=col)
    rect(d, x + s * 0.40, y + s * 0.40, s * 0.20, s * 0.20, fill=C["white"])
    for k in range(3):
        t = 0.32 + k * 0.18
        d.line([x + s * t, y + s * 0.08, x + s * t, y + s * 0.24], fill=col,
               width=3)
        d.line([x + s * t, y + s * 0.76, x + s * t, y + s * 0.92], fill=col,
               width=3)
        d.line([x + s * 0.08, y + s * t, x + s * 0.24, y + s * t], fill=col,
               width=3)
        d.line([x + s * 0.76, y + s * t, x + s * 0.92, y + s * t], fill=col,
               width=3)


ICONS = {"ship": ic_ship, "drone": ic_drone, "branch": ic_branch,
         "dome": ic_dome, "ballot": ic_ballot, "megaphone": ic_megaphone,
         "flag": ic_flag, "soldiers": ic_soldiers, "radar": ic_radar,
         "school": ic_school, "chip": ic_chip}

# ------------------------------------------------------------- grid A: 6 cards
# (number, tag, headline, deck, icon)
CARDS = [
    (2, "UKRAINE · 3 DEC", "Russian strikes kill 25 in Kyiv",
     "Missiles and drones hit Kyiv, killing 25 and damaging the German embassy.",
     "drone"),
    (3, "NATO · BRUSSELS", "Rubio warns war could spread",
     "The US Secretary of State tells NATO the Ukraine war risks spreading beyond its borders.",
     "megaphone"),
    (4, "US CONGRESS · 3 DEC", "Epstein bill passes Senate",
     "The Senate passes the Epstein Files Transparency Act II unanimously.",
     "ballot"),
    (5, "CHINA · 3 DEC", "Kim and Xi pledge closer ties",
     "Kim Jong Un's first state visit to China ends with a pledge of closer ties with Beijing.",
     "branch"),
    (6, "WASHINGTON · 3 DEC", "Nvidia chief faces Congress",
     "Jensen Huang testifies on how Nvidia chips reached China despite export curbs.",
     "chip"),
    (7, "VATICAN · 3 DEC", "Pope condemns church attacks",
     "Pope Leo XIV condemns attacks on two churches and a monastery in the West Bank.",
     "dome"),
]
CARD_W, CARD_H = 309, 146
for i, (n, tag, title, body, kind) in enumerate(CARDS):
    px = 36 + (i % 3) * (CARD_W + 12)
    py = 404 + (i // 3) * (CARD_H + 10)
    rect(d, px, py, CARD_W, CARD_H, fill=C["white"], line=C["navy"])
    badge(d, px + 22, py + 22, n, 12, F(True, 15))
    d.text((px + 42, py + 12), tag, font=F(True, 14), fill=C["red"])
    ax, ay, s = px + 12, py + 46, 52
    rect(d, ax, ay, s, s, fill=C["sky"])
    ICONS[kind](d, ax + 4, ay + 4, s - 8, C["navy"] if kind != "branch" else C["green"])
    tx = px + 76
    y = para(d, tx, py + 42, title, F(True, 19), C["navy"], CARD_W - 88, 1.1)
    para(d, tx, y + 2, body, F(False, 14), C["ink"], CARD_W - 88, 1.15)

# ------------------------------------------------------------- grid B: 6 rows
# (number, tag, headline, deck)
ROWS = [
    (8, "NEPAL · 3 DEC", "Flood toll nearly doubles to 5,366",
     "Nepal revises its August flood death toll sharply upward."),
    (9, "SAUDI ARABIA · 3 DEC", "Houthi debris injures 4 in Riyadh",
     "Debris from a Houthi missile injures four in Riyadh."),
    (10, "CONGO · 3 DEC", "Ebola vaccine trial begins",
     "Doctors test a vaccine against a strain that has killed 6,000+."),
    (11, "GAMBIA · 3 DEC", "Gambia votes with marbles",
     "Voters cast marbles, not ballots, in Saturday's vote."),
    (12, "NORWAY · 3 DEC", "Nobel Peace Prize chair ousted",
     "Norway's governing party ousts the Nobel chair in a shake-up."),
    (13, "INDONESIA · 3 DEC", "Papua unrest kills at least 17",
     "At least 17 die in unrest in Indonesia's Papua region."),
]
ROW_W, ROW_H = 464, 76
for i, (n, tag, title, body) in enumerate(ROWS):
    px = 36 + (i % 2) * (ROW_W + 24)
    py = 706 + (i // 2) * (ROW_H + 8)
    rect(d, px, py, ROW_W, ROW_H, fill=C["white"], line=C["navy"])
    badge(d, px + 21, py + 21, n, 11, F(True, 13))
    d.text((px + 40, py + 11), tag, font=F(True, 13), fill=C["red"])
    d.text((px + 40, py + 30), title, font=F(True, 18), fill=C["navy"])
    d.text((px + 40, py + 53), body, font=F(False, 14), fill=C["ink"])

# ------------------------------------------------------------- ticker strip
rect(d, 36, 950, 952, 52, fill=C["navy"])
d.text((52, 962), "ALSO 3 DEC", font=F(True, 18), fill=C["gold"])
ticker = "  ·  ".join(["UAE quits Sudan group", "Iran vows to break blockade",
                       "PNG rejects Bougainville bid", "41 elephants die"])
d.text((196, 965), ticker, font=F(False, 14), fill=C["white"])

# ------------------------------------------------------------- footer
d.text((36, 1006),
       "Summarised from reports published Thursday 3 December 2026  ·  17 stories",
       font=F(False, 13), fill=C["grey"])

page.save("entry.png", format="PNG", optimize=True)
print("saved entry.png")
