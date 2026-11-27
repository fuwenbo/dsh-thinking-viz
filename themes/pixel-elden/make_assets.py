#!/usr/bin/env python3
"""Generate the original pixel art used by the `pixel-elden` theme.

Everything is drawn procedurally with Pillow at the engine's logical
resolution, so the committed PNGs can be reproduced with:

    python3 themes/pixel-elden/make_assets.py

Outputs (relative to this file):
    assets/bg.png     448x32   ruins, broken sky, distant castle, ashen ground
    assets/char.png   96x128   knight sprite sheet, 4 cols x 4 rows of 24x32
                              row 0 idle / 1 action / 2 success / 3 error
    assets/prop.png   16x16    site of grace (golden wisp on a stone base)
    assets/fire.png   16x16    old campfire ring with low embers
    assets/stele.png  16x16    weathered grave stele with a gold rune

Only original shapes and a limited 16-bit palette are used: no game
screenshots, portraits, logos or ripped sprites.
"""

import math
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
os.makedirs(ASSETS, exist_ok=True)

# ---------------------------------------------------------------- palette
OUT = (16, 12, 20, 255)
OUT_SOFT = (24, 18, 28, 255)

SKY = [
    (7, 6, 13),
    (9, 7, 16),
    (12, 9, 18),
    (16, 11, 21),
    (20, 15, 23),
    (26, 19, 25),
    (31, 23, 28),
]

GOLD_D = (138, 96, 42, 255)
GOLD = (201, 158, 78, 255)
GOLD_L = (240, 205, 130, 255)
GOLD_PALE = (255, 232, 176, 255)

RED = (208, 70, 60, 255)
RED_D = (120, 32, 32, 255)

STEEL_D = (38, 42, 54, 255)
STEEL_M = (64, 71, 88, 255)
STEEL_L = (104, 116, 138, 255)
STEEL_H = (148, 161, 184, 255)

CAPE_D = (52, 20, 28, 255)
CAPE_M = (86, 32, 42, 255)
CAPE_L = (122, 50, 56, 255)
CAPE_H = (158, 74, 70, 255)

LEATHER = (54, 40, 33, 255)
LEATHER_D = (35, 26, 25, 255)
BOOT = (30, 24, 28, 255)

BLADE_D = (108, 120, 142, 255)
BLADE = (168, 181, 202, 255)
BLADE_L = (224, 234, 248, 255)

STONE_D = (30, 26, 36, 255)
STONE_M = (52, 46, 58, 255)
STONE_L = (76, 68, 82, 255)

FAR_MOUNT = (24, 19, 32, 255)
FAR_MOUNT_L = (41, 33, 47, 255)
NEAR_MOUNT = (31, 25, 37, 255)
CASTLE = (26, 21, 33, 255)
CASTLE_L = (47, 40, 58, 255)
CASTLE_WARM = (104, 76, 44, 255)
CASTLE_MID = (34, 28, 43, 255)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return (
        round(a[0] + (b[0] - a[0]) * t),
        round(a[1] + (b[1] - a[1]) * t),
        round(a[2] + (b[2] - a[2]) * t),
        255,
    )


def sky_at(y):
    y = max(0, min(31, y))
    if y >= 22:
        return (23, 18, 22)
    idx = min(len(SKY) - 1, y // 4)
    nxt = SKY[min(len(SKY) - 1, idx + 1)]
    t = (y % 4) / 4.0
    return mix(SKY[idx], nxt, t * 0.55)


# ---------------------------------------------------------------- bg
def make_bg():
    im = Image.new("RGBA", (448, 32), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)

    # sky gradient, banded like 16-bit art
    for y in range(22):
        d.line([(0, y), (447, y)], fill=sky_at(y))

    # sparse dead stars
    for i in range(26):
        x = (i * 73 + 19) % 448
        y = (i * 31 + 5) % 15
        if 366 < x < 414 and y < 12:
            continue
        c = (74, 70, 98, 255) if i % 4 else (104, 100, 132, 255)
        d.point((x, y), fill=c)
        if i % 7 == 0:
            d.point((x + 1, y), fill=(52, 49, 70, 255))

    # ragged cloud banks crossing the rift
    for x0, x1, y, col in ((252, 348, 8, (25, 18, 27)), (300, 344, 11, (30, 22, 30)), (44, 196, 10, (22, 16, 24)), (360, 430, 13, (20, 15, 23))):
        for x in range(x0, x1):
            wob = int(round(math.sin(x / 17.0 + y) * 1.4))
            yy = y + wob
            if 0 <= yy < 22:
                d.point((x, yy), fill=col)
                if (x + y) % 5 == 0:
                    d.point((x, yy + 1), fill=mix(col[:3], (12, 9, 18), 0.5))

    # a wound of pale gold in the broken sky: a narrow rift above the spire
    for y in range(16):
        for x in range(372, 414):
            ax = max(0.0, 1.0 - abs(x - 388) / 9.0) ** 1.5
            ay = max(0.0, 1.0 - y / 16.0) ** 0.8
            a = 0.5 * ax * ay
            if 386 <= x <= 390:
                a += 0.3 * max(0.0, 1.0 - y / 11.0)
            a = round(a * 25) / 25
            if a > 0.02:
                d.point((x, y), fill=mix(sky_at(y), (176, 128, 62), a))
    # the beam core itself, going up out of the tower
    for y in range(12):
        fade = 1.0 - y / 12.0
        d.point((387, y), fill=mix(sky_at(y), (255, 234, 180), 0.72 + 0.26 * fade))
        d.point((388, y), fill=mix(sky_at(y), (246, 214, 150), 0.78 + 0.2 * fade))
        d.point((389, y), fill=mix(sky_at(y), (232, 192, 120), 0.55 + 0.25 * fade))
        d.point((386, y), fill=mix(sky_at(y), (196, 150, 86), 0.32 * fade))
    # short rays escaping the rift
    for y, reach, tone in ((2, 10, 0.16), (5, 14, 0.10), (8, 8, 0.07)):
        for k in range(3, reach):
            a = tone * (1.0 - k / reach)
            d.point((388 - k, y), fill=mix(sky_at(y), (226, 182, 112), a))
            d.point((389 + k, y), fill=mix(sky_at(y), (226, 182, 112), a * 0.7))

    # far mountain range
    far = [(0, 19), (10, 15), (20, 18), (32, 13), (44, 16), (58, 14),
           (72, 18), (86, 11), (98, 15), (112, 17), (126, 10), (138, 14),
           (152, 18), (166, 12), (178, 16), (192, 13), (206, 18), (220, 11),
           (234, 15), (248, 17), (262, 12), (276, 16), (290, 9), (304, 14),
           (318, 17), (330, 13), (344, 16), (358, 10), (372, 15), (386, 17),
           (400, 12), (414, 16), (428, 11), (442, 15), (448, 14)]
    d.polygon(far + [(448, 23), (0, 23)], fill=FAR_MOUNT)
    for i in range(1, len(far) - 1):
        x, y = far[i]
        if y <= 13:
            d.point((x + 1, y + 1), fill=FAR_MOUNT_L)
            d.point((x + 1, y + 2), fill=FAR_MOUNT_L)

    # nearer, softer range
    near = [(0, 21), (16, 19), (32, 22), (48, 18), (62, 21), (78, 20),
            (94, 23), (110, 19), (124, 22), (140, 20), (156, 23), (172, 19),
            (188, 21), (204, 23), (220, 20), (236, 22), (252, 19), (268, 21),
            (284, 23), (300, 20), (316, 22), (332, 19), (348, 22), (364, 20),
            (380, 22), (396, 20), (412, 22), (428, 19), (444, 21), (448, 21)]
    d.polygon(near + [(448, 24), (0, 24)], fill=NEAR_MOUNT)

    # distant castle silhouette (right third) — battlements, keep, spire
    d.rectangle([314, 15, 441, 21], fill=CASTLE)
    # the long curtain wall is broken: collapsed spans sink to the ground
    for x in range(314, 442):
        if (x * 5 + 7) % 23 < 3:
            d.line([(x, 14), (x, 21)], fill=(0, 0, 0, 0))
        elif (x * 3 + 1) % 11 == 0:
            d.point((x, 14), fill=CASTLE_L)
    # broken wall section
    d.rectangle([328, 17, 344, 21], fill=CASTLE)
    for x, y in ((330, 16), (336, 16), (341, 16)):
        d.point((x, y), fill=CASTLE)
    # gate arch
    d.rectangle([346, 18, 351, 21], fill=(10, 8, 14, 255))
    d.point((348, 17), fill=CASTLE_L)

    # main keep
    d.rectangle([352, 8, 374, 21], fill=CASTLE)
    for x in range(352, 375, 4):
        d.rectangle([x, 7, x + 1, 7], fill=CASTLE_L)
    d.rectangle([358, 5, 368, 7], fill=CASTLE)
    d.rectangle([361, 3, 365, 5], fill=CASTLE)
    # tall central spire
    d.rectangle([381, 5, 393, 21], fill=CASTLE)
    d.polygon([(383, 5), (386, 1), (390, 4), (391, 5)], fill=CASTLE)
    d.rectangle([377, 12, 397, 13], fill=CASTLE)
    # side tower
    d.rectangle([400, 10, 413, 21], fill=CASTLE)
    d.polygon([(400, 10), (406, 5), (412, 9), (413, 10)], fill=CASTLE)
    # outer wall to the right edge
    d.rectangle([414, 16, 441, 21], fill=CASTLE)
    for x in range(414, 442, 5):
        d.rectangle([x, 15, x + 1, 15], fill=CASTLE_L)

    # dim gold windows + rim light facing the rift
    for x, y in ((355, 11), (362, 11), (383, 9), (389, 9), (404, 13), (408, 17)):
        d.point((x, y), fill=(176, 126, 58, 255))
        d.point((x + 1, y), fill=(96, 66, 36, 255))
        if (x + y) % 3 == 0:
            d.point((x, y), fill=(232, 180, 100, 255))
    for x, y0, y1 in ((381, 6, 20), (352, 9, 20), (400, 11, 20), (314, 16, 20)):
        for y in range(y0, y1):
            d.point((x, y), fill=CASTLE_L)
    for x, y0, y1 in ((374, 9, 20), (393, 6, 20), (413, 11, 20)):
        for y in range(y0, y1):
            if (x + y) % 3:
                d.point((x, y), fill=mix(CASTLE_L, CASTLE_WARM, 0.55))
    # ashlar courses so the wall is not a flat mass
    for y in range(16, 21, 2):
        for x in range(315, 441, 2):
            if (x * 3 + y) % 7 < 2:
                d.point((x, y), fill=CASTLE_MID)
    for x in range(353, 374, 3):
        d.point((x, 21), fill=mix(CASTLE, CASTLE_WARM, 0.35))
    for x in range(401, 413, 3):
        d.point((x, 21), fill=mix(CASTLE, CASTLE_WARM, 0.28))
    # tiny far towers on the horizon
    for x, y in ((300, 12), (306, 14), (292, 15)):
        d.rectangle([x, y, x + 2, 21], fill=CASTLE)

    # mid-ground ruins on the left (kept low contrast: the text lives here)
    def stone(x0, y0, w, h, base=(38, 31, 42), light=(54, 45, 58)):
        d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=OUT_SOFT)
        if w > 2 and h > 2:
            d.rectangle([x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2], fill=base)
            d.line([(x0 + 1, y0 + 1), (x0 + w - 2, y0 + 1)], fill=light)

    # broken arch, left
    for x in (46, 84):
        for y in range(15, 26, 4):
            stone(x, y, 7, 4)
    for x, y, w in ((53, 14, 9), (64, 13, 10), (76, 14, 7)):
        stone(x, y, w, 3)
    d.point((61, 14), fill=mix((30, 25, 34), (16, 13, 19), 0.6))
    d.point((74, 13), fill=mix((30, 25, 34), (16, 13, 19), 0.5))
    # fallen column + rubble
    for x, y, w, h in ((96, 27, 20, 3), (120, 28, 11, 2), (136, 29, 6, 2),
                       (54, 28, 22, 2), (29, 29, 12, 2)):
        stone(x, y, w, h, (33, 27, 37), (45, 38, 49))
    for x, y in ((44, 27), (50, 28), (78, 27), (90, 28), (108, 27), (146, 30)):
        d.point((x, y), fill=(31, 26, 34, 255))

    # a few leaning grave markers
    for x, y, h in ((154, 24, 7), (161, 25, 6), (173, 26, 5)):
        d.rectangle([x, y, x + 2, y + h], fill=(28, 23, 31, 255))
        d.rectangle([x + 1, y - 1, x + 1, y - 1], fill=(35, 29, 37, 255))

    # ground: ashen slope with a cracked pilgrim road
    for y in range(22, 32):
        c = mix((40, 32, 38), (19, 15, 21), (y - 22) / 9.0)
        d.line([(0, y), (447, y)], fill=c)
    # darker left half so the real text keeps contrast
    for y in range(22, 32):
        base_ground = mix((40, 32, 38), (19, 15, 21), (y - 22) / 9.0)
        for x in range(0, 300):
            a = 0.2 * (1 - x / 320.0)
            if a > 0.01:
                d.point((x, y), fill=mix(base_ground, (8, 7, 11), a))
    # pale pilgrim road, dirt and broken flagstones
    for x in range(108, 448):
        for y in range(26, 32):
            edge = min(1.0, abs(y - 28) / 3.0)
            if (x * 7 + y * 13) % 11 == 0:
                continue
            base = mix((46, 37, 41), (31, 25, 30), edge)
            if x > 300:
                base = mix(base, (58, 46, 46), 0.4)
            d.point((x, y), fill=base)
    for x, y, w in ((306, 29, 9), (322, 28, 7), (338, 29, 11), (356, 28, 8),
                    (372, 29, 10), (390, 28, 7), (406, 29, 9), (422, 28, 6)):
        d.line([(x, y), (x + w, y)], fill=(52, 44, 48, 255))
        d.point((x + w // 2, y + 1), fill=(18, 15, 20, 255))
    for x, y, w in ((132, 28, 8), (152, 29, 6), (172, 28, 9), (196, 29, 7),
                    (220, 28, 6), (244, 29, 8), (266, 28, 7), (288, 29, 6)):
        d.line([(x, y), (x + w, y)], fill=(41, 34, 38, 255))
    # cracks + ash grains
    for x0, y0, n, dx, dy in ((310, 31, 5, 2, 0), (366, 30, 4, 2, 1),
                              (402, 31, 6, 2, 0), (206, 30, 5, 2, -1)):
        x, y = x0, y0
        for _ in range(n):
            d.point((x, y), fill=(11, 9, 14, 255))
            x += dx
            y += dy
    for i in range(150):
        x = (i * 97 + 31) % 448
        y = 23 + (i * 53 + 7) % 8
        if 300 > x and y < 27:
            continue
        d.point((x, y), fill=(43, 36, 40, 255) if i % 3 else (20, 16, 21, 255))
    # dry grass tufts on the near bank
    for x, y, h in ((330, 30, 2), (346, 31, 2), (372, 30, 1), (404, 31, 2),
                    (418, 30, 2), (430, 31, 1), (286, 31, 1)):
        d.point((x, y), fill=(57, 48, 42, 255))
        d.point((x + 1, y - 1), fill=(49, 41, 38, 255))
        if h > 1:
            d.point((x - 1, y - 1), fill=(43, 36, 33, 255))
    # warm spill from the grace and the old fire, dithered so it never bands
    for x in range(344, 440):
        for y in range(28, 32):
            a = max(0.0, 0.22 - abs(x - 396) / 260.0) * (1 - (y - 28) / 4.0)
            if a > 0.02 and (x * 5 + y * 3) % 4 < 2:
                d.point((x, y), fill=mix((40, 32, 34), (146, 100, 44), a))
    for x in range(338, 372):
        for y in range(29, 32):
            if (x + y * 3) % 3:
                d.point((x, y), fill=mix((40, 32, 34), (150, 74, 38), 0.16))
    # reflection directly under the grace
    for y in range(28, 32):
        d.point((395, y), fill=(150, 108, 52, 255) if y % 2 else (110, 80, 42, 255))
        d.point((396, y), fill=(112, 82, 44, 255))
    # far haze band on the horizon
    for x in range(0, 448):
        if (x * 7 + 3) % 5 == 0:
            d.point((x, 21), fill=(54, 44, 52, 255))
        if (x * 3 + 1) % 7 == 0:
            d.point((x, 22), fill=(40, 33, 40, 255))

    # near cliff edge in the bottom-right corner
    d.polygon([(434, 31), (438, 28), (443, 25), (448, 27), (448, 31)], fill=(9, 8, 12, 255))
    for x, y in ((436, 30), (440, 27), (444, 26)):
        d.point((x, y), fill=(24, 20, 27, 255))
    # bottom edge darkening
    for x in range(0, 448):
        d.point((x, 31), fill=mix((16, 13, 18), (30, 24, 30), 0.45) if x % 3 else (13, 11, 16, 255))

    im.save(os.path.join(ASSETS, "bg.png"))
    return im


# ---------------------------------------------------------------- char
CW, CH = 24, 32


class Cell:
    def __init__(self):
        self.im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def px(self, x, y, c):
        if 0 <= x < CW and 0 <= y < CH:
            self.im.putpixel((int(x), int(y)), c)

    def rect(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        if x1 < x0 or y1 < y0:
            return
        self.d.rectangle([x0, y0, x1, y1], fill=c)

    def fat_line(self, x0, y0, x1, y1, width, color):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        steps = max(dx, dy, 1)
        half = width // 2
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            y = round(y0 + (y1 - y0) * i / steps)
            self.rect(x - half, y - half, x - half + width - 1, y - half + width - 1, color)

    def line(self, x0, y0, x1, y1, color):
        self.fat_line(x0, y0, x1, y1, 1, color)

    def row(self, y, x0, x1, color):
        self.rect(x0, y, x1, y, color)


def draw_cape(c, dx, uy, sway):
    # dark ragged cloak behind the left shoulder, lit only along its edge
    rows = [
        (12, 9, 10), (13, 8, 10), (14, 7, 10), (15, 6, 10), (16, 6, 10),
        (17, 5, 10), (18, 5, 10), (19, 4, 10), (20, 4, 10), (21, 4, 9),
        (22, 4, 9), (23, 4, 8), (24, 5, 8), (25, 5, 8),
    ]
    for y, x0, x1 in rows:
        off = -sway if y >= 15 else 0
        c.row(y + uy, x0 + dx + off, x1 + dx + off, OUT)
    for y, x0, x1 in rows:
        off = -sway if y >= 15 else 0
        if x1 - x0 >= 2:
            c.row(y + uy, x0 + dx + off + 1, x1 + dx + off - 1, CAPE_D)
    for y, x0, x1 in rows:
        if y < 16:
            continue
        off = -sway if y >= 15 else 0
        if sway >= 2 and y in (18, 21, 24):
            continue
        c.px(x0 + dx + off, y + uy, CAPE_M)
    for y in range(17, 24):
        c.px(7 + dx - sway, y + uy, CAPE_M)
    c.px(5 + dx - sway, 25 + uy, CAPE_H)
    c.px(8 + dx - sway, 22 + uy, CAPE_H)
    c.px(6 + dx - sway, 24 + uy, CAPE_L)


def draw_leg(c, x, top, front, stride=0, kneel=False):
    if kneel:
        c.rect(x, top + 3, x + 4, top + 7, OUT)
        c.rect(x + 1, top + 4, x + 4, top + 6, STEEL_D)
        c.row(top + 4, x + 2, x + 4, STEEL_M)
        c.rect(x, top + 7, x + 5, top + 8, OUT)
        c.rect(x + 1, top + 7, x + 5, top + 7, BOOT)
        c.row(top + 7, x + 2, x + 4, (74, 62, 50, 255))
        return
    x += stride
    c.rect(x, top, x + 3, top + 9, OUT)
    c.rect(x + 1, top + 1, x + 2, top + 8, STEEL_D)
    c.rect(x + 1, top + 2, x + 1, top + 5, STEEL_M)
    c.px(x + 1, top + 3, STEEL_L)
    c.px(x + 2, top + 6, STEEL_D)
    # boot with a lit top edge
    c.rect(x - (1 if front else 0), top + 8, x + 3, top + 10, OUT)
    c.rect(x if front else x + 1, top + 8, x + 3, top + 9, BOOT)
    c.row(top + 8, x if front else x + 1, x + 2, (66, 56, 48, 255))


def draw_torso(c, dx, uy):
    rows = [(12, 9, 18), (13, 10, 17), (14, 10, 17), (15, 10, 17),
            (16, 10, 17), (17, 11, 16), (18, 11, 16)]
    for y, x0, x1 in rows:
        c.row(y + uy, x0 + dx, x1 + dx, OUT)
    c.row(13 + uy, 11 + dx, 16 + dx, STEEL_D)
    c.row(14 + uy, 11 + dx, 16 + dx, STEEL_D)
    c.row(15 + uy, 11 + dx, 16 + dx, STEEL_D)
    # breastplate: lit on the left, warm gold seam on the right
    c.rect(11 + dx, 13 + uy, 15 + dx, 16 + uy, STEEL_M)
    c.rect(11 + dx, 13 + uy, 12 + dx, 15 + uy, STEEL_L)
    c.row(13 + uy, 13 + dx, 15 + dx, STEEL_H)
    c.rect(16 + dx, 13 + uy, 16 + dx, 15 + uy, GOLD_D)
    c.px(13 + dx, 15 + uy, GOLD_L)
    # waist, belt, tabard
    c.row(17 + uy, 11 + dx, 16 + dx, STEEL_D)
    c.row(18 + uy, 10 + dx, 17 + dx, OUT)
    c.row(18 + uy, 11 + dx, 16 + dx, LEATHER_D)
    c.rect(13 + dx, 18 + uy, 14 + dx, 18 + uy, GOLD)
    c.rect(11 + dx, 19 + uy, 16 + dx, 20 + uy, CAPE_M)
    c.row(19 + uy, 12 + dx, 12 + dx, CAPE_L)
    c.row(21 + uy, 11 + dx, 16 + dx, GOLD_D)
    c.row(21 + uy, 12 + dx, 15 + dx, GOLD)
    for x, y in ((11, 22), (13, 22), (16, 22)):
        c.px(x + dx, y + uy, CAPE_D)


def draw_pauldrons(c, dx, uy):
    # left pauldron
    c.rect(7 + dx, 12 + uy, 10 + dx, 14 + uy, OUT)
    c.rect(8 + dx, 12 + uy, 9 + dx, 13 + uy, STEEL_M)
    c.row(12 + uy, 8 + dx, 9 + dx, STEEL_L)
    c.row(14 + uy, 7 + dx, 10 + dx, STEEL_D)
    # right pauldron, gold rim toward the grace
    c.rect(17 + dx, 12 + uy, 20 + dx, 14 + uy, OUT)
    c.rect(18 + dx, 12 + uy, 19 + dx, 13 + uy, STEEL_M)
    c.row(12 + uy, 18 + dx, 19 + dx, STEEL_L)
    c.row(13 + uy, 20 + dx, 20 + dx, STEEL_D)
    c.row(14 + uy, 17 + dx, 20 + dx, GOLD_D)
    c.px(20 + dx, 14 + uy, GOLD)


def draw_helmet(c, dx, uy, crest=True, eye=GOLD):
    rows = [(3, 12, 15), (4, 11, 16), (5, 10, 17), (6, 10, 17),
            (7, 10, 17), (8, 10, 17), (9, 10, 17), (10, 11, 16)]
    for y, x0, x1 in rows:
        c.row(y + uy, x0 + dx, x1 + dx, OUT)
    c.row(4 + uy, 12 + dx, 15 + dx, STEEL_D)
    c.rect(11 + dx, 5 + uy, 16 + dx, 9 + uy, STEEL_M)
    c.rect(11 + dx, 5 + uy, 12 + dx, 7 + uy, STEEL_L)
    c.row(5 + uy, 12 + dx, 15 + dx, STEEL_H)
    c.rect(16 + dx, 6 + uy, 16 + dx, 9 + uy, STEEL_D)
    # visor slit, an ember of an eye, gold nasal guard
    c.row(7 + uy, 13 + dx, 17 + dx, OUT)
    c.px(16 + dx, 7 + uy, eye)
    c.px(13 + dx, 6 + uy, GOLD_D)
    c.px(13 + dx, 7 + uy, GOLD)
    c.row(8 + uy, 11 + dx, 12 + dx, STEEL_L)
    c.row(9 + uy, 11 + dx, 12 + dx, STEEL_D)
    if crest:
        c.px(14 + dx, 2 + uy, GOLD_D)
        c.px(15 + dx, 2 + uy, GOLD)
        c.px(15 + dx, 1 + uy, GOLD_L)
    # gorget
    c.rect(12 + dx, 10 + uy, 15 + dx, 11 + uy, OUT)
    c.row(11 + uy, 12 + dx, 15 + dx, STEEL_D)
    c.px(14 + dx, 11 + uy, GOLD_D)


def draw_arm(c, dx, uy, hand, back=False):
    sx, sy = (18 + dx, 14 + uy) if not back else (8 + dx, 14 + uy)
    hx, hy = hand
    c.fat_line(sx, sy, hx, hy, 4, OUT)
    c.fat_line(sx, sy, hx, hy, 2, STEEL_D if back else STEEL_M)
    c.px((sx + hx) // 2, (sy + hy) // 2, STEEL_L)
    c.px(hx, hy, LEATHER)
    c.px(hx, hy + 1, LEATHER_D)


def draw_sword(c, hand, tip, glow=0.0):
    hx, hy = hand
    tx, ty = tip
    vx, vy = tx - hx, ty - hy
    length = math.hypot(vx, vy) or 1.0
    px, py = -vy / length, vx / length
    steps = max(abs(tx - hx), abs(ty - hy), 1)

    def edge(i, off):
        t = i / steps
        return (round(hx + vx * t + px * off), round(hy + vy * t + py * off))

    # dark outline, then a 2px blade with a lit upper edge
    for i in range(steps + 1):
        for off in (-2, -1, 0, 1):
            c.px(*edge(i, off), OUT)
    for i in range(steps + 1):
        c.px(*edge(i, 0), BLADE)
        c.px(*edge(i, -1), BLADE_L)
        if i % 5 == 3:
            c.px(*edge(i, 1), BLADE_D)
    c.px(*edge(steps, 0), BLADE_L)
    # crossguard: a solid gold bar across the blade root
    g0 = (round(hx - px * 2.4), round(hy - py * 2.4))
    g1 = (round(hx + px * 2.4), round(hy + py * 2.4))
    c.fat_line(g0[0], g0[1], g1[0], g1[1], 3, OUT)
    c.line(g0[0] + round(px), g0[1] + round(py), g1[0] - round(px), g1[1] - round(py), GOLD)
    # grip and pommel, opposite the blade
    for i in range(1, 3):
        c.px(round(hx - vx / length * i), round(hy - vy / length * i), LEATHER_D)
    c.px(round(hx - vx / length * 3.2), round(hy - vy / length * 3.2), GOLD_D)
    # grace motes on the completed swing
    if glow > 0:
        for i, (ox, oy) in enumerate(((-2, 0), (2, -1), (-1, -3), (3, 2), (0, 3))):
            if i / 5.0 < glow:
                c.px(tx + ox, ty + oy, GOLD_L if i % 2 else GOLD)


def knight_pose(cfg):
    c = Cell()
    dx = cfg.get("dx", 0)
    uy = cfg.get("uy", 0)
    draw_cape(c, dx, uy, cfg.get("cape", 0))
    if cfg.get("kneel"):
        draw_leg(c, 10 + dx, 23 + uy, True, 0, kneel=True)
        draw_leg(c, 14 + dx, 22 + uy, True, 0, kneel=True)
    else:
        draw_leg(c, 9 + dx, 20 + uy, False, cfg.get("back_stride", 0))
        draw_leg(c, 14 + dx, 20 + uy, True, cfg.get("front_stride", 0))
    draw_torso(c, dx, uy)
    draw_pauldrons(c, dx, uy)
    draw_helmet(c, dx, uy, cfg.get("crest", True), cfg.get("eye", GOLD))
    if cfg.get("left_arm"):
        draw_arm(c, dx, uy, cfg["left_arm"], back=True)
    hand = cfg.get("hand", (18 + dx, 18 + uy))
    draw_arm(c, dx, uy, hand)
    draw_sword(c, hand, cfg.get("tip", (21 + dx, 29 + uy)), cfg.get("glow", 0))
    if cfg.get("red"):
        for x, y, col in ((13, 14, RED), (14, 15, RED_D), (17, 12, RED),
                          (18, 11, RED_D), (16, 7, RED), (11, 16, RED_D)):
            c.px(x + dx, y + uy, col)
    if cfg.get("gold_spark"):
        tx, ty = cfg.get("tip", (21, 29))
        for x, y in ((tx - 3, ty + 2), (tx + 2, ty + 1), (tx - 1, ty + 4),
                     (tx + 3, ty + 5), (tx - 2, ty + 7)):
            c.px(x, y, GOLD_L)
            c.px(x, y + 1, GOLD_D)
    return c.im


IDLE = [
    dict(cape=0, hand=(18, 18), tip=(21, 28)),
    dict(cape=1, uy=-1, hand=(18, 17), tip=(21, 27)),
    dict(cape=0, hand=(18, 18), tip=(21, 29), eye=GOLD_L),
    dict(cape=2, uy=0, hand=(18, 18), tip=(20, 29)),
]
ACTION = [
    dict(cape=1, hand=(18, 15), tip=(22, 2)),
    dict(uy=-1, cape=2, hand=(18, 13), tip=(21, 0)),
    dict(dx=1, cape=2, hand=(19, 17), tip=(23, 29), front_stride=2, back_stride=-1),
    dict(cape=0, hand=(18, 18), tip=(21, 28)),
]
SUCCESS = [
    dict(cape=1, hand=(19, 14), tip=(20, 2), glow=0.4),
    dict(cape=2, uy=-1, hand=(19, 13), tip=(20, 1), glow=0.7, gold_spark=True),
    dict(cape=3, uy=-1, hand=(19, 13), tip=(21, 1), glow=1.0, gold_spark=True),
    dict(cape=2, hand=(19, 14), tip=(21, 3), glow=0.6, gold_spark=True),
]
ERROR = [
    dict(dx=-1, uy=1, cape=3, hand=(16, 19), tip=(12, 28), red=True),
    dict(dx=-2, uy=2, cape=4, hand=(15, 20), tip=(11, 29), red=True),
    dict(dx=-2, uy=3, cape=4, hand=(15, 22), tip=(13, 30), kneel=True, red=True),
    dict(dx=-1, uy=2, cape=3, hand=(16, 20), tip=(13, 29), red=True),
]


def make_char():
    sheet = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    rows = (IDLE, ACTION, SUCCESS, ERROR)
    for row, poses in enumerate(rows):
        for col, cfg in enumerate(poses):
            sheet.paste(knight_pose(cfg), (col * CW, row * CH))
    sheet.save(os.path.join(ASSETS, "char.png"))
    return sheet


# ---------------------------------------------------------------- props
def prop_grace():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # small weathered base
    d.rectangle([3, 12, 12, 15], fill=OUT)
    d.rectangle([4, 12, 11, 14], fill=STONE_D)
    d.line([(4, 12), (11, 12)], fill=STONE_M)
    d.point((5, 14), fill=STONE_L)
    d.point((16 - 4, 15), fill=STONE_D)
    d.point((11, 13), fill=STONE_L)
    # rising golden wisp, a curved flame rather than a tree
    pts = [(8, 11), (7, 10), (7, 9), (6, 8), (6, 7), (7, 6), (8, 5),
           (8, 4), (7, 3), (8, 2), (9, 1)]
    for i, (x, y) in enumerate(pts):
        d.point((x, y), fill=(138, 96, 42, 255))
        if i >= 2:
            d.point((x + 1, y), fill=(201, 158, 78, 255))
        if 3 <= i <= 8:
            d.point((x + 1, y), fill=(240, 205, 130, 255))
        if i in (4, 5, 6):
            d.point((x + 2, y), fill=(255, 232, 176, 255))
    # halo sparks
    for x, y, c in ((5, 5, GOLD_D), (11, 6, GOLD_D), (10, 9, GOLD), (4, 10, GOLD_D),
                    (12, 11, GOLD_D), (6, 2, GOLD), (10, 2, GOLD_D), (2, 8, (94, 66, 34, 255)),
                    (13, 8, (94, 66, 34, 255))):
        d.point((x, y), fill=c)
    # reflection on the stone
    d.point((8, 12), fill=(122, 84, 40, 255))
    return im


def prop_fire():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # ring of stones
    for x, y in ((2, 13), (4, 12), (6, 14), (9, 14), (11, 13), (13, 12), (3, 15), (12, 15)):
        d.rectangle([x, y, x + 1, y + 1], fill=OUT)
        d.point((x, y), fill=(72, 62, 74, 255))
        d.point((x + 1, y + 1), fill=(44, 37, 48, 255))
    # crossed logs
    d.line([(3, 12), (11, 14)], fill=OUT)
    d.line([(3, 12), (11, 14)], fill=(86, 58, 40, 255))
    d.line([(12, 11), (4, 14)], fill=OUT)
    d.line([(12, 11), (4, 14)], fill=(66, 45, 34, 255))
    d.point((9, 12), fill=(94, 62, 36, 255))
    d.point((6, 13), fill=(94, 62, 36, 255))
    # low embers
    d.point((7, 12), fill=(180, 90, 42, 255))
    d.point((8, 12), fill=(224, 138, 58, 255))
    d.point((5, 11), fill=(122, 66, 34, 255))
    # small flame: dark rim, orange body, gold core
    d.point((7, 10), fill=(120, 58, 30, 255))
    d.point((8, 10), fill=(204, 106, 44, 255))
    d.point((9, 10), fill=(120, 58, 30, 255))
    d.point((8, 9), fill=(240, 150, 62, 255))
    d.point((7, 9), fill=(196, 96, 42, 255))
    d.point((8, 8), fill=(250, 194, 104, 255))
    d.point((8, 7), fill=(224, 150, 66, 255))
    d.point((9, 11), fill=(150, 70, 34, 255))
    # warm ring on the stones
    for x, y in ((4, 12), (11, 13), (13, 12), (6, 14)):
        d.point((x, y), fill=(92, 56, 32, 255))
    return im


def prop_stele():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # broken slab
    d.polygon([(4, 2), (11, 2), (12, 5), (12, 14), (3, 14), (3, 5)], fill=OUT)
    d.polygon([(5, 3), (10, 3), (10, 5), (11, 6), (11, 13), (4, 13), (4, 5)], fill=STONE_D)
    d.rectangle([5, 4, 9, 12], fill=STONE_M)
    d.line([(5, 4), (9, 4)], fill=STONE_L)
    d.point((5, 5), fill=STONE_L)
    d.line([(6, 5), (6, 12)], fill=(64, 57, 70, 255))
    # gold rune, roughly a small grace sigil
    for x, y in ((7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8), (6, 9), (9, 9)):
        d.point((x, y), fill=(138, 96, 42, 255))
    d.point((7, 6), fill=(240, 205, 130, 255))
    d.point((8, 8), fill=(201, 158, 78, 255))
    # fallen base stones
    d.rectangle([2, 13, 5, 15], fill=OUT)
    d.rectangle([3, 13, 4, 14], fill=STONE_D)
    d.point((12, 14), fill=OUT)
    return im


def make_props():
    prop_grace().save(os.path.join(ASSETS, "prop.png"))
    prop_fire().save(os.path.join(ASSETS, "fire.png"))
    prop_stele().save(os.path.join(ASSETS, "stele.png"))


if __name__ == "__main__":
    make_bg()
    make_char()
    make_props()
    for name in ("bg", "char", "prop", "fire", "stele"):
        path = os.path.join(ASSETS, name + ".png")
        with Image.open(path) as im:
            print(name, im.size, os.path.getsize(path), "bytes")
