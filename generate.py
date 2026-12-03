#!/usr/bin/env python3
"""Generate entry.png: a dense one-page newspaper summary of the world's news
of Thursday 3 December 2026. Flat vector-style panels, a schematic world map
with numbered pins, and a date tag on every story. Drawn with Pillow and the
DejaVu fonts shipped on this machine. Fully deterministic: no timestamps, no
randomness, no network. Run: python3 generate.py  (writes entry.png)."""

from PIL import Image, ImageDraw, ImageFont
import math

W = H = 1024
PAPER = (247, 243, 234)
NAVY = (20, 33, 61)
RED = (179, 38, 30)
GOLD = (201, 162, 39)
SKY = (219, 231, 243)
SEA = (203, 222, 238)
LAND = (122, 148, 110)
WHITE = (255, 255, 255)
INK = (30, 30, 30)
GREY = (110, 110, 110)
GREEN = (46, 110, 62)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, leading=1.25):
    lines = wrap(draw, text, fnt, max_w)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


img = Image.new("RGB", (W, H), PAPER)
draw = ImageDraw.Draw(img)

# ---------------------------------------------------------------- masthead
draw.rectangle([0, 0, W, 104], fill=NAVY)
draw.text((36, 16), "THE WORLD IN ONE IMAGE", font=font(FONTB, 44), fill=WHITE)
draw.text((36, 64), "THURSDAY  3  DECEMBER  2026", font=font(FONTB, 30), fill=GOLD)
draw.rectangle([W - 218, 20, W - 36, 84], outline=GOLD, width=3)
draw.text((W - 200, 30), "WORLD", font=font(FONTB, 26), fill=WHITE)
draw.text((W - 200, 58), "NEWS", font=font(FONTB, 26), fill=WHITE)

# ------------------------------------------------------------- map strip
MX, MY, MW, MH = 36, 116, 952, 96
draw.rectangle([MX, MY, MX + MW, MY + MH], fill=SEA, outline=NAVY, width=2)


def project(lon, lat):
    # equirectangular over the strip; lat 75..-55
    x = MX + 8 + (lon + 170) / 360.0 * (MW - 16)
    y = MY + 6 + (75 - lat) / 130.0 * (MH - 12)
    return (x, y)


CONTINENTS = {
    "namerica": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-80, 73), (-70, 62), (-55, 52), (-60, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-158, 58)],
    "samerica": [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-72, -20), (-80, -5)],
    "europe": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56), (21, 55), (28, 59), (30, 60), (24, 65), (18, 70), (12, 71), (5, 60), (-5, 58), (-10, 50)],
    "africa": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15), (48, 11), (51, 12), (43, 0), (40, -10), (35, -20), (32, -28), (25, -34), (18, -35), (15, -27), (12, -18), (9, -2), (9, 4), (-8, 5)],
    "asia": [(30, 36), (35, 42), (40, 45), (48, 47), (55, 50), (60, 55), (70, 60), (80, 68), (90, 72), (100, 75), (110, 73), (120, 72), (130, 72), (140, 72), (150, 70), (158, 60), (162, 55), (158, 50), (142, 45), (135, 43), (130, 38), (127, 35), (122, 30), (120, 25), (110, 20), (108, 12), (105, 8), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15), (75, 8), (72, 20), (68, 24), (60, 25), (55, 27), (50, 29), (48, 30), (43, 35), (40, 36), (35, 36)],
    "oceania": [(113, -22), (122, -14), (132, -12), (142, -11), (146, -19), (150, -22), (153, -27), (150, -37), (140, -38), (130, -32), (124, -33), (115, -35)],
}
for poly in CONTINENTS.values():
    draw.polygon([project(lon, lat) for lon, lat in poly], fill=LAND)

PINS = [  # (story number, lon, lat) — positions nudged apart on purpose
    (1, -96, 41), (2, 30, 50), (3, 2, 52), (4, -77, 39),
    (5, 116, 40), (6, -64, 44), (7, 14, 41), (8, 84, 28),
]
for num, lon, lat in PINS:
    cx, cy = project(lon, lat)
    draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED, outline=WHITE, width=2)
    tw = draw.textlength(str(num), font=font(FONTB, 13))
    draw.text((cx - tw / 2, cy - 7), str(num), font=font(FONTB, 13), fill=WHITE)
draw.text((MX + 8, MY + MH - 20), "WHERE IT HAPPENED  ·  SCHEMATIC MAP",
          font=font(FONTB, 13), fill=NAVY)

# ------------------------------------------------------------- lead story
LX, LY, LW, LH = 36, 224, 952, 168
draw.rectangle([LX, LY, LX + LW, LY + LH], fill=WHITE, outline=NAVY, width=2)
# illustration: Berkshire Hathaway tower in Omaha under a rising gold chart
ix, iy, iw, ih = LX + 14, LY + 14, 260, LH - 28
draw.rectangle([ix, iy, ix + iw, iy + ih], fill=(240, 232, 214))  # paper sky
# tower
draw.rectangle([ix + 30, iy + 34, ix + 110, iy + ih - 30], fill=NAVY)
for wy in range(44, ih - 38, 16):
    for wx in (42, 62, 82):
        draw.rectangle([ix + wx, iy + wy, ix + wx + 10, iy + wy + 8], fill=GOLD)
draw.rectangle([ix + 24, iy + 26, ix + 116, iy + 34], fill=NAVY)
# rising chart
pts = [(ix + 118, iy + 96), (ix + 148, iy + 84), (ix + 172, iy + 90),
       (ix + 198, iy + 62), (ix + 224, iy + 66), (ix + 246, iy + 34)]
draw.line(pts, fill=RED, width=4)
draw.polygon([(ix + 246, iy + 34), (ix + 232, iy + 38), (ix + 244, iy + 48)], fill=RED)
star(draw, ix + 246, iy + 30, 9, GOLD)
draw.rectangle([ix, iy + ih - 30, ix + iw, iy + ih], fill=NAVY)
draw.text((ix + 10, iy + ih - 26), "OMAHA, NEBRASKA", font=font(FONTB, 15), fill=WHITE)
# lead text
tx = LX + 296
draw.text((tx, LY + 12), "1  ·  BUSINESS  ·  OBITUARY  ·  3 DEC", font=font(FONTB, 19), fill=RED)
y = text_block(draw, tx, LY + 38, "WARREN BUFFETT DIES AT 96", font(FONTB, 36), NAVY, LW - 310, 1.05)
text_block(draw, tx, y + 4,
           "The Berkshire Hathaway chairman and the world's most famous investor "
           "dies at 96, ending six decades at the head of the conglomerate he "
           "built from a textile mill.",
           font(FONT, 20), INK, LW - 310, 1.28)

# ------------------------------------------------------------- icon helpers
def icon_ship(d, x, y, s, col):
    d.polygon([(x, y + s * 0.62), (x + s, y + s * 0.62), (x + s * 0.86, y + s * 0.92), (x + s * 0.14, y + s * 0.92)], fill=col)
    for k, c in enumerate([(179, 38, 30), (47, 93, 138), (201, 162, 39)]):
        d.rectangle([x + s * (0.14 + k * 0.26), y + s * 0.30, x + s * (0.36 + k * 0.26), y + s * 0.62], fill=c)


def icon_drone(d, x, y, s, col):
    d.ellipse([x + s * 0.34, y + s * 0.38, x + s * 0.66, y + s * 0.62], fill=col)
    d.line([x + s * 0.05, y + s * 0.30, x + s * 0.95, y + s * 0.30], fill=col, width=3)
    d.line([x + s * 0.05, y + s * 0.70, x + s * 0.95, y + s * 0.70], fill=col, width=3)


def icon_branch(d, x, y, s, col):
    d.line([x + s * 0.15, y + s * 0.9, x + s * 0.85, y + s * 0.1], fill=col, width=4)
    for t in [0.25, 0.5, 0.75]:
        lx = x + s * 0.15 + s * 0.7 * t
        ly = y + s * 0.9 - s * 0.8 * t
        d.ellipse([lx - s * 0.22, ly - s * 0.08, lx, ly + s * 0.08], fill=col)
        d.ellipse([lx, ly - s * 0.08, lx + s * 0.22, ly + s * 0.08], fill=col)


def icon_dome(d, x, y, s, col):
    d.rectangle([x + s * 0.08, y + s * 0.62, x + s * 0.92, y + s * 0.92], fill=col)
    d.pieslice([x + s * 0.22, y + s * 0.12, x + s * 0.78, y + s * 0.68], 180, 360, fill=col)
    d.rectangle([x + s * 0.46, y + s * 0.02, x + s * 0.54, y + s * 0.16], fill=col)


def icon_ballot(d, x, y, s, col):
    d.rectangle([x + s * 0.12, y + s * 0.30, x + s * 0.88, y + s * 0.92], fill=col)
    d.rectangle([x + s * 0.30, y + s * 0.16, x + s * 0.70, y + s * 0.34], fill=col)
    d.rectangle([x + s * 0.44, y + s * 0.06, x + s * 0.56, y + s * 0.18], fill=(255, 255, 255))
    d.text((x + s * 0.38, y + s * 0.48), "✓", font=font(FONTB, int(s * 0.4)), fill=WHITE)


def icon_megaphone(d, x, y, s, col):
    d.polygon([(x + s * 0.10, y + s * 0.35), (x + s * 0.55, y + s * 0.20), (x + s * 0.55, y + s * 0.80), (x + s * 0.10, y + s * 0.65)], fill=col)
    d.polygon([(x + s * 0.55, y + s * 0.20), (x + s * 0.95, y + s * 0.05), (x + s * 0.95, y + s * 0.95), (x + s * 0.55, y + s * 0.80)], fill=col)
    d.rectangle([x + s * 0.16, y + s * 0.65, x + s * 0.34, y + s * 0.92], fill=col)


def icon_flag(d, x, y, s, col):
    d.rectangle([x + s * 0.12, y + s * 0.08, x + s * 0.20, y + s * 0.92], fill=col)
    d.polygon([(x + s * 0.20, y + s * 0.10), (x + s * 0.88, y + s * 0.10), (x + s * 0.88, y + s * 0.48), (x + s * 0.20, y + s * 0.48)], fill=WHITE, outline=col)
    d.line([x + s * 0.28, y + s * 0.29, x + s * 0.80, y + s * 0.29], fill=GREEN, width=3)


def icon_soldiers(d, x, y, s, col):
    for kx, ky in [(0.28, 0.34), (0.72, 0.34), (0.50, 0.62)]:
        d.ellipse([x + s * (kx - 0.14), y + s * (ky - 0.14), x + s * (kx + 0.14), y + s * (ky + 0.14)], fill=col)
        d.rectangle([x + s * (kx - 0.16), y + s * ky, x + s * (kx + 0.16), y + s * (ky + 0.22)], fill=col)


def icon_radar(d, x, y, s, col):
    cx, cy = x + s * 0.5, y + s * 0.5
    for r in (0.44, 0.30, 0.16):
        d.ellipse([cx - s * r, cy - s * r, cx + s * r, cy + s * r], outline=col, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)


def icon_school(d, x, y, s, col):
    d.rectangle([x + s * 0.10, y + s * 0.42, x + s * 0.90, y + s * 0.92], fill=col)
    d.polygon([(x + s * 0.04, y + s * 0.42), (x + s * 0.50, y + s * 0.14), (x + s * 0.96, y + s * 0.42)], fill=col)
    d.rectangle([x + s * 0.42, y + s * 0.60, x + s * 0.58, y + s * 0.92], fill=WHITE)
    star(d, x + s * 0.82, y + s * 0.18, s * 0.16, RED)


def icon_chip(d, x, y, s, col):
    d.rectangle([x + s * 0.24, y + s * 0.24, x + s * 0.76, y + s * 0.76], fill=col)
    d.rectangle([x + s * 0.40, y + s * 0.40, x + s * 0.60, y + s * 0.60], fill=WHITE)
    for k in range(3):
        t = 0.32 + k * 0.18
        d.line([x + s * t, y + s * 0.08, x + s * t, y + s * 0.24], fill=col, width=3)
        d.line([x + s * t, y + s * 0.76, x + s * t, y + s * 0.92], fill=col, width=3)
        d.line([x + s * 0.08, y + s * t, x + s * 0.24, y + s * t], fill=col, width=3)
        d.line([x + s * 0.76, y + s * t, x + s * 0.92, y + s * t], fill=col, width=3)


# ------------------------------------------------------------- grid A: 6 cards
cards = [
    dict(n=2, tag="UKRAINE · 3 DEC", title="Russian strikes kill 25 in Kyiv",
         body="Missiles and drones hit Kyiv, killing 25 and damaging the German embassy.",
         icon="drone"),
    dict(n=3, tag="NATO · BRUSSELS", title="Rubio warns war could spread",
         body="The US Secretary of State tells NATO the Ukraine war risks spreading beyond its borders.",
         icon="megaphone"),
    dict(n=4, tag="US CONGRESS · 3 DEC", title="Epstein bill passes Senate",
         body="The Senate passes the Epstein Files Transparency Act II unanimously.",
         icon="ballot"),
    dict(n=5, tag="CHINA · 3 DEC", title="Kim and Xi pledge closer ties",
         body="Kim Jong Un's first state visit to China ends with a pledge of closer ties with Beijing.",
         icon="branch"),
    dict(n=6, tag="WASHINGTON · 3 DEC", title="Nvidia chief faces Congress",
         body="Jensen Huang testifies on how Nvidia chips reached China despite export curbs.",
         icon="chip"),
    dict(n=7, tag="VATICAN · 3 DEC", title="Pope condemns church attacks",
         body="Pope Leo XIV condemns attacks on two churches and a monastery in the West Bank.",
         icon="dome"),
]
CW, CH = 309, 146
for i, c in enumerate(cards):
    px = 36 + (i % 3) * (CW + 12)
    py = 404 + (i // 3) * (CH + 10)
    draw.rectangle([px, py, px + CW, py + CH], fill=WHITE, outline=NAVY, width=2)
    # number badge
    draw.ellipse([px + 10, py + 10, px + 34, py + 34], fill=RED)
    tw = draw.textlength(str(c["n"]), font=font(FONTB, 15))
    draw.text((px + 22 - tw / 2, py + 13), str(c["n"]), font=font(FONTB, 15), fill=WHITE)
    draw.text((px + 42, py + 12), c["tag"], font=font(FONTB, 14), fill=RED)
    # icon
    ax, ay, s = px + 12, py + 46, 52
    draw.rectangle([ax, ay, ax + s, ay + s], fill=SKY)
    if c["icon"] == "soldiers":
        icon_soldiers(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "drone":
        icon_drone(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "branch":
        icon_branch(draw, ax + 4, ay + 4, s - 8, GREEN)
    elif c["icon"] == "flag":
        icon_flag(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "school":
        icon_school(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "ballot":
        icon_ballot(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "megaphone":
        icon_megaphone(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "dome":
        icon_dome(draw, ax + 4, ay + 4, s - 8, NAVY)
    elif c["icon"] == "chip":
        icon_chip(draw, ax + 4, ay + 4, s - 8, NAVY)
    else:
        icon_radar(draw, ax + 4, ay + 4, s - 8, NAVY)
    tx = px + 76
    y = text_block(draw, tx, py + 42, c["title"], font(FONTB, 19), NAVY, CW - 88, 1.1)
    text_block(draw, tx, y + 2, c["body"], font(FONT, 14), INK, CW - 88, 1.15)

# ------------------------------------------------------------- grid B: 6 rows
rows = [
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
RW, RH = 464, 76
for i, (n, tag, title, body) in enumerate(rows):
    px = 36 + (i % 2) * (RW + 24)
    py = 706 + (i // 2) * (RH + 8)
    draw.rectangle([px, py, px + RW, py + RH], fill=WHITE, outline=NAVY, width=2)
    draw.ellipse([px + 10, py + 10, px + 32, py + 32], fill=RED)
    tw = draw.textlength(str(n), font=font(FONTB, 13))
    draw.text((px + 21 - tw / 2, py + 13), str(n), font=font(FONTB, 13), fill=WHITE)
    draw.text((px + 40, py + 11), tag, font=font(FONTB, 13), fill=RED)
    draw.text((px + 40, py + 30), title, font=font(FONTB, 18), fill=NAVY)
    draw.text((px + 40, py + 53), body, font=font(FONT, 14), fill=INK)

# ------------------------------------------------------------- ticker strip
draw.rectangle([36, 950, 988, 1002], fill=NAVY)
draw.text((52, 962), "ALSO 3 DEC", font=font(FONTB, 18), fill=GOLD)
draw.text((196, 965), "UAE quits Sudan group  ·  Iran vows to break blockade  ·  PNG rejects Bougainville bid  ·  41 elephants die",
          font=font(FONT, 14), fill=WHITE)

# ------------------------------------------------------------- footer
draw.text((36, 1006), "Summarised from reports published Thursday 3 December 2026  ·  17 stories",
          font=font(FONT, 13), fill=GREY)

img.save("entry.png", format="PNG", optimize=True)
print("saved entry.png")
