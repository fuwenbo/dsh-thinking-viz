#!/usr/bin/env python3
"""Procedural pixel art for the pixel-wizard theme.

Everything here is original, drawn from primitives with Pillow:

  assets/bg.png    448x32   Wizarding Academy library at night
  assets/char.png   96x128  4x4 apprentice sheet (24x32 cells)
  assets/prop.png    16x16  book stack + potion + candle
  assets/desk.png    78x8   foreground reading desk with an open book

Run from the worktree root:

    python3 themes/pixel-wizard/make_assets.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

W, H = 448, 32

# ---------------------------------------------------------------------------
# palette (muted night blues + candle gold; 1px dark outline everywhere)
# ---------------------------------------------------------------------------
OUT = (19, 14, 32, 255)
OUT_SOFT = (27, 21, 44, 255)

WALL = (29, 22, 52, 255)
WALL_HI = (46, 37, 78, 255)
WALL_LO = (20, 15, 38, 255)

STONE = (52, 42, 82, 255)
STONE_HI = (76, 63, 112, 255)
STONE_LO = (34, 27, 58, 255)

WOOD = (57, 40, 56, 255)
WOOD_HI = (88, 63, 88, 255)
WOOD_LO = (34, 23, 36, 255)

SKY0 = (9, 18, 40, 255)
SKY1 = (14, 30, 64, 255)
SKY2 = (21, 44, 86, 255)

GOLD = (216, 166, 78, 255)
GOLD_HI = (246, 211, 124, 255)
GOLD_LO = (138, 100, 50, 255)

PARCH = (214, 197, 156, 255)
PARCH_HI = (238, 224, 184, 255)
PARCH_LO = (168, 144, 105, 255)

CYAN = (143, 232, 224, 255)
CYAN_LO = (74, 158, 154, 255)

ROBE = (53, 44, 97, 255)
ROBE_HI = (80, 66, 136, 255)
ROBE_LO = (35, 28, 68, 255)
ROBE_MID = (62, 51, 112, 255)
HAT = (44, 36, 86, 255)
HAT_HI = (68, 56, 122, 255)
HAT_LO = (30, 24, 60, 255)

SKIN = (231, 180, 135, 255)
SKIN_LO = (194, 134, 95, 255)
SKIN_HI = (245, 203, 160, 255)

HAIR = (112, 70, 40, 255)
HAIR_HI = (158, 102, 58, 255)
HAIR_LO = (72, 42, 24, 255)

PLUM = (126, 62, 80, 255)
PLUM_HI = (163, 87, 100, 255)

EYE = (56, 42, 74, 255)
IRIS = (116, 220, 210, 255)
MOUTH = (150, 84, 76, 255)

BOOK_COLORS = [
    (126, 58, 74), (56, 96, 104), (146, 108, 58), (88, 72, 136),
    (70, 102, 86), (100, 54, 88), (158, 138, 96), (64, 84, 120),
]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def lighten(c, n):
    return tuple(min(255, v + n) for v in c[:3]) + (255,)


def darken(c, n):
    return tuple(max(0, v - n) for v in c[:3]) + (255,)


def save(img, name):
    img.save(ASSETS / name)
    return (ASSETS / name).stat().st_size


# ---------------------------------------------------------------------------
# background
# ---------------------------------------------------------------------------
def brick_wall(d, x0, x1, y0, y1, base, seed=5):
    rnd = random.Random(seed)
    for row, y in enumerate(range(y0, y1, 4)):
        off = 0 if row % 2 == 0 else 6
        x = x0 - off
        while x < x1:
            bx0, bx1 = max(x0, x), min(x1 - 1, x + 11)
            by1 = min(y1 - 1, y + 2)
            if bx0 <= bx1:
                col = mix(base, STONE_HI, rnd.uniform(0.0, 0.20))
                d.rectangle([bx0, y, bx1, by1], fill=col)
                d.line([(bx0, by1), (bx1, by1)], fill=mix(base, OUT, 0.40))
                d.line([(bx0, y), (bx1, y)], fill=mix(col, STONE_HI, 0.22))
            x += 12


def draw_book(d, x, base, w, h, col):
    top = base - h + 1
    d.rectangle([x, top, x + w - 1, base], fill=OUT)
    d.rectangle([x, top, x + w - 2, base - 1], fill=col + (255,))
    d.line([(x, top), (x, base - 1)], fill=lighten(col, 30))
    d.line([(x, top), (x + w - 2, top)], fill=lighten(col, 48))
    d.line([(x, base - 1), (x + w - 2, base - 1)], fill=darken(col, 34))
    if h >= 5:
        d.point((x + w - 2, top + 1), fill=GOLD_LO)
        d.point((x + w - 2, base - 2), fill=GOLD_LO)
    if w >= 3 and h >= 4:
        d.line([(x + 1, top + 1), (x + w - 2, top + 1)], fill=GOLD_LO)


def draw_bookshelf(d):
    rnd = random.Random(41)
    # carcass and recessed back
    d.rectangle([0, 1, 246, 29], fill=OUT_SOFT)
    d.rectangle([2, 4, 244, 29], fill=(14, 10, 24, 255))
    # corner posts / stiles
    for x0, x1 in ((1, 4), (120, 124), (180, 184), (242, 245)):
        d.rectangle([x0, 3, x1, 29], fill=WOOD)
        d.line([(x0, 3), (x0, 29)], fill=WOOD_HI)
        d.line([(x1, 3), (x1, 29)], fill=WOOD_LO)
    # cornice
    d.rectangle([0, 1, 246, 3], fill=WOOD)
    d.line([(0, 1), (246, 1)], fill=WOOD_HI)
    d.line([(0, 3), (246, 3)], fill=WOOD_LO)
    for x in range(4, 243, 8):
        d.point((x, 2), fill=GOLD_LO)
    # shelf boards
    for sy in (10, 17, 24):
        d.rectangle([3, sy, 243, sy + 1], fill=WOOD)
        d.line([(3, sy), (243, sy)], fill=WOOD_HI)
        d.line([(3, sy + 1), (243, sy + 1)], fill=WOOD_LO)
    # brass diamond ornament
    d.polygon([(122, 0), (125, 2), (122, 4), (119, 2)], fill=GOLD_LO)
    d.point((122, 2), fill=GOLD_HI)

    cavities = [(5, 118, 4, 9), (125, 177, 4, 9), (185, 240, 4, 9),
                (5, 118, 11, 16), (125, 177, 11, 16), (185, 240, 11, 16),
                (5, 118, 18, 23), (125, 177, 18, 23), (185, 240, 18, 23),
                (5, 118, 25, 28), (125, 177, 25, 28), (185, 240, 25, 28)]
    for cx0, cx1, cy0, cy1 in cavities:
        base = cy1
        x = cx0
        while x < cx1 - 4:
            group = rnd.randint(1, 3)
            for _ in range(group):
                w = rnd.choice([2, 2, 3, 3, 4])
                if x + w > cx1 - 1:
                    break
                h = rnd.randint(3, max(3, cy1 - cy0 + 1))
                draw_book(d, x, base, w, h, rnd.choice(BOOK_COLORS))
                x += w + 1
            x += rnd.choice([2, 3, 4])
    # horizontal stacks for variety
    for sx, sy in ((18, 22), (146, 15), (198, 8), (226, 22)):
        d.rectangle([sx, sy, sx + 7, sy + 1], fill=OUT)
        d.rectangle([sx + 1, sy, sx + 6, sy], fill=(94, 62, 76, 255))
        d.rectangle([sx + 1, sy + 1, sx + 6, sy + 1], fill=PARCH_LO)
        d.rectangle([sx + 2, sy - 2, sx + 6, sy - 1], fill=OUT)
        d.rectangle([sx + 2, sy - 2, sx + 5, sy - 2], fill=(62, 94, 104, 255))
        d.point((sx + 5, sy - 1), fill=PARCH_LO)
    # globe on the lower shelf
    gx, gy = 200, 21
    d.rectangle([gx - 1, gy + 2, gx + 3, gy + 3], fill=OUT)
    d.rectangle([gx, gy + 2, gx + 2, gy + 2], fill=GOLD_LO)
    d.ellipse([gx - 1, gy - 2, gx + 3, gy + 2], fill=OUT)
    d.ellipse([gx, gy - 1, gx + 2, gy + 1], fill=(46, 82, 96, 255))
    d.point((gx + 1, gy - 1), fill=CYAN_LO)
    d.point((gx, gy + 1), fill=(72, 118, 120, 255))
    d.arc([gx - 1, gy - 2, gx + 3, gy + 2], 0, 360, fill=GOLD_LO)
    # perched owl statue on the top shelf
    ox, oy = 226, 9
    d.rectangle([ox - 1, oy - 4, ox + 4, oy], fill=OUT)
    d.rectangle([ox, oy - 3, ox + 3, oy - 1], fill=(82, 70, 96, 255))
    d.point((ox - 1, oy - 5), fill=OUT)
    d.point((ox + 4, oy - 5), fill=OUT)
    d.point((ox, oy - 4), fill=(82, 70, 96, 255))
    d.point((ox + 3, oy - 4), fill=(82, 70, 96, 255))
    d.point((ox + 1, oy - 3), fill=GOLD_HI)
    d.point((ox + 3, oy - 3), fill=GOLD_HI)
    d.point((ox + 2, oy - 2), fill=GOLD_LO)
    d.point((ox + 1, oy), fill=(56, 46, 70, 255))


def draw_pillar(d):
    d.rectangle([246, 1, 258, 29], fill=STONE_LO)
    for y in range(4, 28, 4):
        d.line([(246, y), (258, y)], fill=mix(STONE_LO, OUT, 0.5))
    d.line([(247, 2), (247, 28)], fill=mix(STONE, STONE_HI, 0.35))
    d.line([(256, 2), (256, 28)], fill=OUT_SOFT)
    d.rectangle([243, 1, 260, 4], fill=STONE)
    d.line([(243, 1), (260, 1)], fill=STONE_HI)
    d.line([(243, 4), (260, 4)], fill=OUT_SOFT)
    d.rectangle([243, 26, 260, 29], fill=STONE)
    d.line([(243, 26), (260, 26)], fill=STONE_HI)
    d.line([(243, 29), (260, 29)], fill=OUT_SOFT)
    d.point((245, 2), fill=GOLD_LO)


def draw_tapestry(d):
    """Aged banner: kept deliberately muted so the text zone and the window win."""
    frame = (98, 76, 44, 255)
    field = (24, 18, 40, 255)
    field_hi = (33, 25, 53, 255)
    d.rectangle([262, 2, 316, 3], fill=WOOD_LO)
    d.line([(262, 2), (316, 2)], fill=WOOD)
    d.rectangle([261, 1, 263, 3], fill=frame)
    d.rectangle([315, 1, 317, 3], fill=frame)
    d.rectangle([264, 4, 314, 24], fill=field)
    d.rectangle([266, 6, 312, 22], fill=field_hi)
    d.line([(266, 6), (312, 6)], fill=(44, 34, 66, 255))
    d.rectangle([264, 4, 314, 4], fill=frame)
    d.rectangle([264, 24, 314, 24], fill=frame)
    d.rectangle([264, 4, 264, 24], fill=frame)
    d.rectangle([314, 4, 314, 24], fill=frame)
    # crescent moon emblem (tarnished brass, low contrast on purpose)
    cx, cy, r = 285, 12, 5
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                d.point((x, y), fill=(140, 108, 62, 255))
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - (cx + 2)) ** 2 + (y - (cy - 1)) ** 2 <= (r - 1) ** 2:
                d.point((x, y), fill=field_hi)
    # four-point star
    sx, sy = 300, 11
    d.point((sx, sy - 2), fill=(176, 138, 80, 255))
    d.point((sx, sy + 2), fill=(176, 138, 80, 255))
    d.point((sx - 2, sy), fill=(176, 138, 80, 255))
    d.point((sx + 2, sy), fill=(176, 138, 80, 255))
    d.rectangle([sx - 1, sy - 1, sx + 1, sy + 1], fill=(140, 108, 62, 255))
    for x, y in ((273, 8), (277, 17), (294, 19), (306, 7), (309, 16), (270, 20)):
        d.rectangle([x, y, x + 1, y], fill=(58, 46, 78, 255))
    for x in range(266, 313, 2):
        d.point((x, 25), fill=(72, 56, 34, 255))
        d.point((x, 26), fill=(72, 56, 34, 255))
    d.line([(266, 27), (313, 27)], fill=(22, 16, 34, 255))


def draw_portrait(d):
    x0, y0, x1, y1 = 326, 5, 342, 18
    d.rectangle([x0, y0, x1, y1], fill=OUT)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=(146, 110, 56, 255))
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=(26, 22, 46, 255))
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=(20, 24, 44, 255))
    # sleepy old wizard with a nightcap
    d.polygon([(331, 13), (337, 13), (338, 8), (335, 6), (333, 8)], fill=PARCH)
    d.rectangle([331, 10, 335, 13], fill=SKIN)
    d.line([(331, 11), (335, 11)], fill=OUT)
    d.point((331, 12), fill=(196, 196, 196, 255))
    d.point((335, 12), fill=(196, 196, 196, 255))
    d.rectangle([331, 13, 335, 14], fill=PARCH)
    d.rectangle([332, 14, 334, 15], fill=PARCH_HI)
    d.rectangle([329, 15, 337, 15], fill=(52, 44, 84, 255))
    # nightcap
    d.polygon([(332, 9), (336, 9), (337, 6), (335, 5), (333, 6)], fill=(126, 62, 80, 255))
    d.point((336, 5), fill=GOLD_HI)
    d.line([(332, 8), (336, 8)], fill=GOLD_LO)
    d.rectangle([330, 16, 336, 16], fill=GOLD_LO)
    # plaque
    d.rectangle([332, 19, 336, 19], fill=GOLD_LO)


def draw_window(im, d):
    """Two-light gothic window: a big pointed arch, twin lancets, stone pier."""
    cx = 383
    outer = {1: 3, 2: 7, 3: 11, 4: 15, 5: 19, 6: 23, 7: 26, 8: 29, 9: 31}
    for y in range(10, 30):
        outer[y] = 33

    lancets = []
    for lx in (367, 399):
        rows = {6: 1, 7: 3, 8: 5, 9: 7, 10: 9}
        for y in range(11, 27):
            rows[y] = 10
        lancets.append((lx, rows))

    outer_mask = Image.new("L", (W, H), 0)
    od = ImageDraw.Draw(outer_mask)
    for y, hw in outer.items():
        od.line([(cx - hw, y), (cx + hw, y)], fill=255)

    lancet_mask = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(lancet_mask)
    for lx, rows in lancets:
        for y, hw in rows.items():
            ld.line([(lx - hw, y), (lx + hw, y)], fill=255)

    # ---- stone field of the big arch ----
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    for y, hw in outer.items():
        t = max(0.0, min(1.0, (y - 1) / 28.0))
        fd.line([(cx - hw, y), (cx + hw, y)],
                fill=mix(mix(STONE, STONE_HI, 0.30), STONE_LO, 0.10 + t * 0.25))
    im.paste(frame, (0, 0), outer_mask)

    # ---- night glass inside both lancets ----
    glass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    for y in range(6, 27):
        t = (y - 6) / 20.0
        gd.line([(356, y), (410, y)], fill=mix(SKY0, SKY2, t * 0.92))
    # stars
    for i, (sx, sy) in enumerate(((361, 9), (365, 14), (372, 8), (370, 18),
                                  (392, 8), (396, 13), (404, 9), (401, 18))):
        gd.point((sx, sy), fill=(226, 232, 210, 255) if i % 3 else (240, 214, 148, 255))
        if i % 3 == 0:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                gd.point((sx + dx, sy + dy), fill=(150, 172, 176, 255))
    # crescent moon in the right light
    mx, my = 401, 15
    for yy in range(my - 2, my + 3):
        for xx in range(mx - 2, mx + 3):
            if (xx - mx) ** 2 + (yy - my) ** 2 <= 6:
                gd.point((xx, yy), fill=(238, 228, 188, 255))
    for yy in range(my - 2, my + 3):
        for xx in range(mx - 2, mx + 3):
            if (xx - (mx + 2)) ** 2 + (yy - my) ** 2 <= 5:
                gd.point((xx, yy), fill=(20, 34, 66, 255))
    # distant spires and roofline
    gd.polygon([(362, 24), (364, 19), (366, 24)], fill=(7, 12, 24, 255))
    gd.rectangle([363, 24, 365, 26], fill=(7, 12, 24, 255))
    gd.point((364, 23), fill=GOLD_LO)
    gd.polygon([(396, 24), (398, 20), (400, 24)], fill=(7, 12, 24, 255))
    gd.rectangle([397, 24, 399, 26], fill=(7, 12, 24, 255))
    gd.point((398, 23), fill=GOLD_LO)
    gd.line([(357, 26), (409, 26)], fill=(6, 10, 20, 255))
    im.paste(glass, (0, 0), lancet_mask)

    # ---- arch + lancet edges ----
    for y, hw in outer.items():
        d.point((cx - hw, y), fill=OUT_SOFT)
        d.point((cx + hw, y), fill=OUT_SOFT)
        if hw > 2:
            d.point((cx - hw + 1, y), fill=STONE_HI)
            d.point((cx + hw - 1, y), fill=STONE_LO)
    # spring moulding and flanks
    for x0, x1 in ((350, 356), (410, 416)):
        d.line([(x0, 10), (x1, 10)], fill=STONE_LO)
        d.line([(x0, 9), (x1, 9)], fill=STONE_HI)
    d.line([(353, 11), (353, 26)], fill=STONE_HI)
    d.line([(355, 11), (355, 26)], fill=STONE_LO)
    d.line([(413, 11), (413, 26)], fill=STONE_LO)
    for lx, rows in lancets:
        for y, hw in rows.items():
            d.point((lx - hw, y), fill=OUT_SOFT)
            d.point((lx + hw, y), fill=OUT_SOFT)
            if hw > 1:
                d.point((lx - hw - 1, y), fill=STONE_HI)
            if y > 6:
                d.point((lx - hw + 1, y), fill=(110, 118, 150, 255))

    # ---- central pier and quatrefoil ----
    d.line([(379, 7), (379, 28)], fill=STONE_HI)
    d.line([(387, 7), (387, 28)], fill=OUT_SOFT)
    d.point((380, 26), fill=STONE)
    d.point((386, 26), fill=STONE_LO)
    d.ellipse([380, 7, 386, 13], fill=(16, 13, 28, 255))
    d.point((383, 8), fill=GOLD)
    d.point((383, 12), fill=GOLD)
    d.point((381, 10), fill=GOLD)
    d.point((385, 10), fill=GOLD)
    d.point((383, 10), fill=GOLD_HI)

    # ---- apex finial, sill ----
    d.point((cx, 0), fill=GOLD_HI)
    d.point((cx - 1, 1), fill=GOLD_LO)
    d.point((cx + 1, 1), fill=GOLD_LO)
    d.rectangle([348, 27, 418, 29], fill=mix(STONE, STONE_HI, 0.2))
    d.line([(348, 27), (418, 27)], fill=STONE_HI)
    d.line([(348, 29), (418, 29)], fill=OUT_SOFT)
    d.line([(348, 27), (348, 29)], fill=OUT_SOFT)
    d.line([(418, 27), (418, 29)], fill=OUT_SOFT)
    d.rectangle([352, 28, 354, 29], fill=STONE_LO)
    d.rectangle([412, 28, 414, 29], fill=STONE_LO)
    d.point((350, 28), fill=STONE_HI)
    d.point((416, 28), fill=STONE_HI)


def draw_sconce(d):
    x = 440
    d.rectangle([437, 14, 444, 15], fill=OUT_SOFT)
    d.line([(440, 14), (440, 10)], fill=(58, 50, 74, 255))
    d.line([(440, 11), (444, 9)], fill=(58, 50, 74, 255))
    d.rectangle([439, 8, 441, 12], fill=(226, 208, 168, 255))
    d.line([(439, 8), (439, 12)], fill=(248, 236, 200, 255))
    d.point((440, 7), fill=GOLD_HI)
    d.point((440, 6), fill=GOLD_HI)
    d.point((441, 7), fill=GOLD)
    d.point((439, 7), fill=GOLD)
    d.point((438, 8), fill=GOLD_LO)
    d.point((442, 8), fill=GOLD_LO)


def draw_cobweb(d):
    for x0, y0, x1, y1 in ((447, 0, 431, 7), (447, 0, 438, 11), (447, 0, 447, 10),
                           (431, 7, 438, 11), (438, 11, 447, 10)):
        d.line([(x0, y0), (x1, y1)], fill=(48, 40, 70, 255))


def make_bg():
    im = Image.new("RGBA", (W, H), WALL)
    d = ImageDraw.Draw(im)
    for y in range(0, 29):
        t = y / 28.0
        d.line([(0, y), (W - 1, y)], fill=mix(mix(WALL_LO, WALL, 0.45), mix(WALL, WALL_HI, 0.5), t))
    brick_wall(d, 258, 448, 2, 29, WALL, seed=8)
    draw_bookshelf(d)
    draw_pillar(d)
    draw_tapestry(d)
    draw_portrait(d)
    draw_window(im, d)
    draw_sconce(d)
    draw_cobweb(d)
    # baseboard
    d.rectangle([0, 28, W - 1, 29], fill=(33, 24, 43, 255))
    d.line([(0, 28), (W - 1, 28)], fill=(54, 40, 62, 255))
    # stone floor
    d.rectangle([0, 29, W - 1, 31], fill=(22, 17, 38, 255))
    d.line([(0, 29), (W - 1, 29)], fill=(36, 28, 56, 255))
    for x in range(0, W, 16):
        d.line([(x, 30), (x, 31)], fill=(13, 10, 24, 255))
        d.line([(x + 1, 30), (min(W - 1, x + 15), 30)], fill=(29, 22, 48, 255))
    # moonlight pooling under the window
    for i in range(5):
        col = mix((22, 17, 38), (58, 82, 114), 0.12 - i * 0.02)
        d.rectangle([356 + i * 3, 30, 412 - i * 3, 30], fill=col)
    # warm spill near the sconce
    for x in range(430, 448):
        d.point((x, 30), fill=mix((22, 17, 38), (110, 78, 46), 0.08))
    return im


# ---------------------------------------------------------------------------
# apprentice character
# ---------------------------------------------------------------------------
ARMS = {
    "idle": {"left": [(6, 15), (5, 18), (4, 21)], "right": [(17, 15), (18, 17), (18, 19)],
             "lh": (3, 21), "rh": (18, 19)},
    "cast0": {"left": [(6, 15), (4, 17), (2, 17)], "right": [(17, 15), (18, 13), (19, 12)],
              "lh": (1, 16), "rh": (19, 12)},
    "cast1": {"left": [(6, 15), (3, 16), (1, 15)], "right": [(17, 15), (18, 12), (19, 10)],
              "lh": (0, 14), "rh": (19, 10)},
    "cast2": {"left": [(6, 15), (3, 17), (0, 18)], "right": [(17, 15), (19, 14), (20, 13)],
              "lh": (0, 17), "rh": (20, 13)},
    "cheer0": {"left": [(6, 15), (4, 13), (3, 12)], "right": [(17, 15), (18, 12), (18, 11)],
               "lh": (2, 11), "rh": (18, 10)},
    "cheer1": {"left": [(6, 15), (3, 12), (2, 10)], "right": [(17, 15), (19, 11), (19, 9)],
               "lh": (1, 9), "rh": (19, 8)},
    "panic0": {"left": [(6, 15), (7, 13), (8, 12)], "right": [(17, 16), (19, 19), (19, 19)],
               "lh": (8, 11), "rh": (19, 19)},
    "panic1": {"left": [(6, 15), (8, 14), (8, 12)], "right": [(17, 17), (20, 20), (20, 20)],
               "lh": (8, 11), "rh": (20, 20)},
}


def limb(d, points, dy):
    pts = [(x, y + dy) for x, y in points]
    d.line(pts, fill=OUT, width=4, joint="curve")
    d.line(pts, fill=ROBE, width=2, joint="curve")


def hand(d, hx, hy, cuff=True):
    if cuff:
        d.rectangle([hx - 1, hy + 1, hx + 1, hy + 2], fill=GOLD_LO)
    d.rectangle([hx - 1, hy, hx, hy + 1], fill=SKIN)
    d.point((hx, hy + 1), fill=SKIN_LO)


def draw_wand(d, hand_xy, tip):
    d.line([hand_xy, tip], fill=OUT, width=2)
    d.line([hand_xy, tip], fill=(158, 104, 58, 255), width=1)
    # gold ferrule just above the grip
    fx = hand_xy[0] + int(round((tip[0] - hand_xy[0]) * 0.22))
    fy = hand_xy[1] + int(round((tip[1] - hand_xy[1]) * 0.22))
    d.point((fx, fy), fill=GOLD)
    # tip glow
    tx, ty = tip
    d.rectangle([tx - 1, ty - 1, tx + 1, ty + 1], fill=(58, 110, 110, 255))
    d.point((tx, ty), fill=CYAN)
    d.point((tx - 1, ty), fill=CYAN_LO)
    d.point((tx + 1, ty), fill=CYAN_LO)
    d.point((tx, ty - 1), fill=CYAN_LO)
    d.point((tx, ty + 1), fill=CYAN_LO)


def draw_eyes(d, ax, ay, mode):
    if mode == "open_right":
        d.rectangle([8 + ax, 9 + ay, 9 + ax, 9 + ay], fill=EYE)
        d.rectangle([14 + ax, 9 + ay, 15 + ax, 9 + ay], fill=EYE)
        d.point((9 + ax, 9 + ay), fill=IRIS)
        d.point((15 + ax, 9 + ay), fill=IRIS)
    elif mode == "open":
        d.rectangle([8 + ax, 9 + ay, 9 + ax, 9 + ay], fill=EYE)
        d.rectangle([14 + ax, 9 + ay, 15 + ax, 9 + ay], fill=EYE)
        d.point((8 + ax, 9 + ay), fill=IRIS)
        d.point((14 + ax, 9 + ay), fill=IRIS)
    elif mode == "blink":
        d.line([(8 + ax, 9 + ay), (9 + ax, 9 + ay)], fill=SKIN_LO)
        d.line([(14 + ax, 9 + ay), (15 + ax, 9 + ay)], fill=SKIN_LO)
    elif mode == "wide":
        d.rectangle([8 + ax, 9 + ay, 9 + ax, 10 + ay], fill=EYE)
        d.rectangle([14 + ax, 9 + ay, 15 + ax, 10 + ay], fill=EYE)
        d.point((9 + ax, 9 + ay), fill=(238, 240, 232, 255))
        d.point((15 + ax, 9 + ay), fill=(238, 240, 232, 255))
    elif mode == "happy":
        d.point((8 + ax, 10 + ay), fill=EYE)
        d.point((9 + ax, 9 + ay), fill=EYE)
        d.point((10 + ax, 10 + ay), fill=EYE)
        d.point((14 + ax, 10 + ay), fill=EYE)
        d.point((15 + ax, 9 + ay), fill=EYE)
        d.point((16 + ax, 10 + ay), fill=EYE)


def draw_mouth(d, ax, ay, mode):
    if mode == "smirk":
        d.line([(11 + ax, 11 + ay), (12 + ax, 11 + ay)], fill=MOUTH)
        d.point((13 + ax, 10 + ay), fill=MOUTH)
    elif mode == "neutral":
        d.line([(11 + ax, 11 + ay), (12 + ax, 11 + ay)], fill=MOUTH)
    elif mode == "smile":
        d.point((10 + ax, 11 + ay), fill=MOUTH)
        d.point((11 + ax, 12 + ay), fill=MOUTH)
        d.point((12 + ax, 12 + ay), fill=MOUTH)
        d.point((13 + ax, 11 + ay), fill=MOUTH)
    elif mode == "open":
        d.rectangle([11 + ax, 11 + ay, 12 + ax, 12 + ay], fill=(84, 46, 52, 255))
        d.point((11 + ax, 11 + ay), fill=MOUTH)
    elif mode == "frown":
        d.point((10 + ax, 12 + ay), fill=MOUTH)
        d.point((11 + ax, 11 + ay), fill=MOUTH)
        d.point((12 + ax, 11 + ay), fill=MOUTH)
        d.point((13 + ax, 12 + ay), fill=MOUTH)


def draw_hat(d, ax, dy):
    # tall cone with a bent tip: base y=5, tip y=0 leaning right
    d.polygon([(6 + ax, 5 + dy), (17 + ax, 5 + dy), (16 + ax, 2 + dy),
               (15 + ax, 0 + dy), (13 + ax, 0 + dy), (11 + ax, 2 + dy), (8 + ax, 4 + dy)],
              fill=OUT)
    d.polygon([(7 + ax, 4 + dy), (16 + ax, 4 + dy), (15 + ax, 2 + dy),
               (14 + ax, 1 + dy), (12 + ax, 1 + dy), (10 + ax, 2 + dy), (9 + ax, 3 + dy)],
              fill=HAT)
    d.line([(9 + ax, 3 + dy), (12 + ax, 1 + dy)], fill=HAT_HI)
    d.line([(16 + ax, 3 + dy), (14 + ax, 1 + dy)], fill=HAT_LO)
    # floppy wide brim
    d.rectangle([3 + ax, 4 + dy, 20 + ax, 5 + dy], fill=OUT)
    d.rectangle([4 + ax, 4 + dy, 19 + ax, 4 + dy], fill=HAT)
    d.rectangle([5 + ax, 5 + dy, 18 + ax, 5 + dy], fill=darken(HAT, 16))
    d.line([(4 + ax, 4 + dy), (19 + ax, 4 + dy)], fill=HAT_HI)
    # gold band around the base + star pin
    d.line([(5 + ax, 5 + dy), (18 + ax, 5 + dy)], fill=GOLD_LO)
    d.point((9 + ax, 4 + dy), fill=GOLD)
    d.point((10 + ax, 3 + dy), fill=GOLD_HI)


def draw_apprentice(pose):
    im = Image.new("RGBA", (24, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dy = pose["dy"]
    lean = pose["lean"]
    flare = pose.get("flare", 0)
    arm = ARMS[pose["arm"]]

    # boots
    for x0 in (7, 14):
        d.rectangle([x0, 30, x0 + 3, 31], fill=OUT)
        d.rectangle([x0, 30, x0 + 2, 30], fill=(94, 62, 44, 255))
        d.point((x0 + 1, 30), fill=(126, 84, 58, 255))
        d.point((x0 + 1, 31), fill=(58, 38, 30, 255))

    # robe silhouette
    d.polygon([(5, 14 + dy), (18, 14 + dy), (18, 22 + dy), (19 + flare, 29 + dy),
               (4 - flare, 29 + dy), (5, 22 + dy)], fill=OUT)
    d.polygon([(6, 15 + dy), (17, 15 + dy), (17, 22 + dy), (18 + flare, 28 + dy),
               (5 - flare, 28 + dy), (6, 22 + dy)], fill=ROBE)
    d.line([(6 + 1, 16 + dy), (6, 22 + dy)], fill=ROBE_LO)
    d.line([(17, 16 + dy), (17, 22 + dy)], fill=ROBE_LO)
    # front panel
    d.polygon([(8, 16 + dy), (15, 16 + dy), (16, 22 + dy), (16, 27 + dy),
               (8, 27 + dy), (8, 22 + dy)], fill=ROBE_MID)
    d.line([(11, 17 + dy), (11, 27 + dy)], fill=ROBE_LO)
    # buttons
    d.point((12, 17 + dy), fill=GOLD_LO)
    d.point((12, 19 + dy), fill=GOLD_LO)
    # gold hem
    d.line([(5 - flare, 28 + dy), (18 + flare, 28 + dy)], fill=GOLD_LO)
    # belt
    d.rectangle([6, 21 + dy, 17, 22 + dy], fill=GOLD_LO)
    d.line([(6, 21 + dy), (17, 21 + dy)], fill=GOLD)
    d.rectangle([10, 21 + dy, 13, 22 + dy], fill=GOLD)
    d.point((11, 21 + dy), fill=GOLD_HI)
    d.point((12, 22 + dy), fill=GOLD_LO)
    # belt pouch
    d.rectangle([14, 23 + dy, 16, 25 + dy], fill=OUT)
    d.rectangle([14, 23 + dy, 15, 24 + dy], fill=(96, 66, 44, 255))
    d.point((15, 23 + dy), fill=GOLD_LO)

    # satchel strap from left shoulder down to the belt pouch
    for xx, yy in ((9, 16), (10, 17), (11, 18), (12, 19), (12, 20),
                   (13, 21), (14, 22)):
        d.point((xx, yy + dy), fill=(74, 48, 34, 255))
    d.point((12, 19 + dy), fill=GOLD_LO)
    d.point((13, 20 + dy), fill=(74, 48, 34, 255))

    # scarf and hanging tail
    d.rectangle([7, 13 + dy, 16, 14 + dy], fill=OUT)
    d.rectangle([8, 13 + dy, 15, 14 + dy], fill=PLUM)
    d.line([(8, 13 + dy), (15, 13 + dy)], fill=PLUM_HI)
    d.line([(8, 14 + dy), (15, 14 + dy)], fill=GOLD_LO)
    d.rectangle([8, 15 + dy, 9, 19 + dy], fill=OUT)
    d.rectangle([8, 15 + dy, 8, 18 + dy], fill=PLUM)
    d.point((8, 19 + dy), fill=GOLD_LO)

    # neck
    d.rectangle([10, 12 + dy, 13, 13 + dy], fill=SKIN)
    d.line([(10, 13 + dy), (13, 13 + dy)], fill=SKIN_LO)

    # head
    ax = lean
    d.rectangle([7 + ax, 6 + dy, 16 + ax, 13 + dy], fill=OUT)
    d.rectangle([8 + ax, 7 + dy, 15 + ax, 12 + dy], fill=SKIN)
    d.line([(15 + ax, 7 + dy), (15 + ax, 12 + dy)], fill=SKIN_LO)
    d.point((8 + ax, 10 + dy), fill=SKIN_HI)
    d.point((15 + ax, 12 + dy), fill=SKIN_LO)
    # hair: fringe with a centre part plus side locks
    d.rectangle([8 + ax, 6 + dy, 15 + ax, 6 + dy], fill=HAIR)
    d.rectangle([8 + ax, 7 + dy, 10 + ax, 7 + dy], fill=HAIR)
    d.rectangle([13 + ax, 7 + dy, 15 + ax, 7 + dy], fill=HAIR)
    d.rectangle([7 + ax, 7 + dy, 7 + ax, 9 + dy], fill=HAIR)
    d.rectangle([16 + ax, 7 + dy, 16 + ax, 9 + dy], fill=HAIR)
    d.point((9 + ax, 6 + dy), fill=HAIR_HI)
    d.point((11 + ax, 7 + dy), fill=HAIR_HI)
    d.point((14 + ax, 6 + dy), fill=HAIR_HI)
    d.point((8 + ax, 7 + dy), fill=HAIR_LO)
    # brows
    d.line([(8 + ax, 8 + dy), (9 + ax, 8 + dy)], fill=HAIR_LO)
    d.line([(14 + ax, 8 + dy), (15 + ax, 8 + dy)], fill=HAIR_LO)
    draw_eyes(d, ax, dy, pose["eyes"])
    d.point((12 + ax, 10 + dy), fill=SKIN_LO)
    draw_mouth(d, ax, dy, pose["mouth"])

    draw_hat(d, ax, dy)

    # left arm (in front of the backdrop, may shield the face)
    lh = arm["lh"]
    limb(d, arm["left"], dy)
    hand(d, lh[0], lh[1] + dy)

    # right arm, wand, then hand over the grip
    rh = arm["rh"]
    limb(d, arm["right"], dy)
    tip = pose["wand"]
    draw_wand(d, (rh[0], rh[1] + dy), (tip[0], tip[1] + dy))
    hand(d, rh[0], rh[1] + dy)
    return im


def make_char():
    def pose(**kw):
        base = dict(dy=0, lean=0, eyes="open", mouth="smirk", arm="idle", wand=(22, 6))
        base.update(kw)
        return base
    idle = [
        pose(wand=(22, 6)),
        pose(wand=(22, 6)),
        pose(dy=-1, wand=(22, 5)),
        pose(lean=1, wand=(22, 6)),
    ]
    action = [
        pose(mouth="neutral", arm="cast0", wand=(22, 7)),
        pose(dy=-1, lean=1, mouth="open", arm="cast1", wand=(23, 2)),
        pose(lean=1, mouth="open", arm="cast2", wand=(23, 8)),
        pose(mouth="neutral", arm="cast0", wand=(22, 5)),
    ]
    success = [
        pose(mouth="smile", arm="cheer0", wand=(22, 5)),
        pose(dy=-1, eyes="happy", mouth="smile", arm="cheer1", wand=(21, 1)),
        pose(dy=-1, eyes="happy", mouth="smile", arm="cheer1", wand=(21, 1), flare=1),
        pose(mouth="smile", arm="cheer0", wand=(22, 3)),
    ]
    error = [
        pose(lean=-1, eyes="wide", mouth="open", arm="panic0", wand=(22, 20)),
        pose(lean=-1, eyes="wide", mouth="open", arm="panic1", wand=(23, 23)),
        pose(dy=1, eyes="blink", mouth="frown", arm="panic1", wand=(22, 24)),
        pose(mouth="frown", wand=(22, 10)),
    ]
    sheet = Image.new("RGBA", (96, 128), (0, 0, 0, 0))
    for row, frames in enumerate((idle, action, success, error)):
        for col, p in enumerate(frames):
            sheet.paste(draw_apprentice(p), (col * 24, row * 32))
    return sheet


# ---------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------
def make_prop():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([1, 14, 14, 15], fill=(8, 6, 16, 110))
    d.rectangle([3, 15, 12, 15], fill=(8, 6, 16, 150))
    # leaning scroll
    d.rectangle([0, 7, 2, 13], fill=OUT)
    d.rectangle([1, 8, 2, 12], fill=PARCH)
    d.point((1, 8), fill=PARCH_HI)
    d.point((2, 10), fill=PARCH_LO)
    # bottom book
    d.rectangle([2, 10, 13, 14], fill=OUT)
    d.rectangle([3, 11, 12, 13], fill=(94, 46, 62, 255))
    d.line([(3, 11), (12, 11)], fill=(132, 72, 84, 255))
    d.rectangle([4, 12, 11, 12], fill=PARCH_LO)
    d.rectangle([11, 11, 12, 13], fill=GOLD_LO)
    d.point((12, 12), fill=GOLD)
    # top book
    d.rectangle([3, 7, 12, 10], fill=OUT)
    d.rectangle([4, 8, 11, 9], fill=(52, 82, 92, 255))
    d.line([(4, 8), (11, 8)], fill=(92, 130, 134, 255))
    d.rectangle([4, 9, 11, 9], fill=PARCH_LO)
    d.point((5, 8), fill=GOLD_LO)
    # potion
    d.rectangle([5, 3, 9, 7], fill=OUT)
    d.rectangle([6, 4, 8, 6], fill=(42, 74, 82, 255))
    d.rectangle([6, 5, 8, 6], fill=(111, 218, 168, 255))
    d.point((6, 5), fill=(180, 244, 204, 255))
    d.rectangle([6, 2, 8, 2], fill=(122, 78, 44, 255))
    d.point((7, 1), fill=(160, 116, 70, 255))
    # candle
    d.rectangle([11, 4, 13, 8], fill=OUT)
    d.rectangle([11, 5, 13, 8], fill=(226, 210, 172, 255))
    d.line([(11, 5), (11, 8)], fill=(246, 236, 204, 255))
    d.rectangle([11, 3, 13, 3], fill=GOLD_LO)
    d.point((12, 2), fill=(255, 196, 96, 255))
    d.point((12, 1), fill=(255, 228, 140, 255))
    d.point((13, 2), fill=(232, 150, 70, 255))
    return im


# ---------------------------------------------------------------------------
# foreground reading desk (placed at x=330, y=24)
# ---------------------------------------------------------------------------
def make_desk():
    im = Image.new("RGBA", (78, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # book stack on the floor at the left end
    d.rectangle([1, 5, 10, 7], fill=OUT)
    d.rectangle([2, 5, 9, 6], fill=(92, 52, 66, 255))
    d.line([(2, 5), (9, 5)], fill=(126, 76, 86, 255))
    d.rectangle([3, 4, 8, 4], fill=(60, 88, 98, 255))
    d.point((8, 6), fill=GOLD_LO)
    # desk top
    d.rectangle([0, 4, 77, 5], fill=OUT)
    d.rectangle([1, 4, 76, 4], fill=(98, 68, 96, 255))
    d.rectangle([1, 5, 76, 5], fill=(48, 33, 52, 255))
    d.line([(1, 4), (76, 4)], fill=(126, 92, 122, 255))
    # apron
    d.rectangle([4, 6, 73, 7], fill=OUT_SOFT)
    d.rectangle([5, 6, 72, 6], fill=(62, 42, 64, 255))
    d.line([(5, 6), (72, 6)], fill=GOLD_LO)
    d.rectangle([5, 7, 72, 7], fill=(34, 23, 36, 255))
    for x in (21, 57):
        d.line([(x, 6), (x, 7)], fill=(44, 30, 46, 255))
    d.line([(9, 6), (72, 6)], fill=(76, 52, 76, 255))
    # drawer
    d.rectangle([45, 6, 55, 7], fill=(72, 50, 68, 255))
    d.point((50, 6), fill=GOLD)
    d.point((50, 7), fill=GOLD_LO)
    # candle at the left end (the warm halo is added by the fragment's env layer)
    d.rectangle([6, 0, 9, 4], fill=OUT)
    d.rectangle([7, 1, 8, 3], fill=(226, 210, 172, 255))
    d.point((7, 1), fill=(246, 236, 204, 255))
    d.rectangle([6, 4, 9, 4], fill=GOLD_LO)
    d.point((7, 0), fill=(255, 240, 180, 255))
    d.point((8, 0), fill=(236, 156, 72, 255))
    # papers
    d.rectangle([13, 3, 21, 4], fill=OUT_SOFT)
    d.rectangle([14, 3, 20, 3], fill=PARCH)
    d.line([(14, 4), (20, 4)], fill=PARCH)
    d.point((15, 3), fill=PLUM)
    # open grimoire (centre of the desk)
    bx0, bx1 = 27, 65
    d.rectangle([bx0, 0, bx1, 4], fill=OUT)
    d.rectangle([bx0 + 1, 0, bx1 - 1, 3], fill=(78, 46, 62, 255))
    # page blocks with a warm gutter shadow
    for px0, px1 in ((bx0 + 2, 44), (48, bx1 - 2)):
        d.rectangle([px0, 0, px1, 3], fill=PARCH)
        d.rectangle([px0, 0, px1, 0], fill=PARCH_HI)
        d.rectangle([px0, 3, px1, 3], fill=PARCH_LO)
        # corner curl
        d.point((px0, 0), fill=(78, 46, 62, 255))
        d.point((px1, 0), fill=(78, 46, 62, 255))
        # two lines of text
        for yy, col in ((1, (150, 122, 92, 255)), (2, (166, 138, 106, 255))):
            x = px0 + 2
            while x + 3 <= px1 - 2:
                d.point((x, yy), fill=col)
                d.point((x + 1, yy), fill=col)
                d.point((x + 2, yy), fill=col)
                d.point((x + 4, yy), fill=col)
                x += 6
    # spine, ribbon and gold clasp
    d.rectangle([45, 0, 47, 3], fill=(62, 36, 50, 255))
    d.line([(46, 0), (46, 4)], fill=(196, 78, 82, 255))
    d.point((45, 4), fill=(196, 78, 82, 255))
    d.point((47, 4), fill=(196, 78, 82, 255))
    d.point((46, 0), fill=GOLD_HI)
    d.line([(bx0, 4), (bx1, 4)], fill=(96, 52, 68, 255))
    d.point((bx0 + 1, 4), fill=GOLD)
    d.point((bx1 - 1, 4), fill=GOLD)
    # inkpot and quill on the right
    d.rectangle([66, 2, 71, 5], fill=OUT)
    d.rectangle([67, 3, 70, 4], fill=(34, 54, 68, 255))
    d.point((67, 3), fill=CYAN_LO)
    d.rectangle([66, 5, 71, 5], fill=(52, 38, 58, 255))
    d.line([(69, 2), (75, 0)], fill=OUT)
    d.line([(69, 2), (75, 0)], fill=(226, 216, 186, 255))
    d.point((72, 1), fill=PARCH)
    d.point((74, 0), fill=PARCH_HI)
    return im


# ---------------------------------------------------------------------------
# contact sheet for local review (not a shipped asset)
# ---------------------------------------------------------------------------
def contact_sheet(bg, char, prop, desk):
    margin = 8
    bw, bh = bg.width * 3, bg.height * 3
    cw, ch = char.width * 5, char.height * 5
    pw, ph = prop.width * 8, prop.height * 8
    dw, dh = desk.width * 5, desk.height * 5
    out = Image.new("RGBA", (max(bw, cw, pw + dw + margin) + margin * 2,
                             bh + ch + max(ph, dh) + margin * 4), (10, 8, 20, 255))
    out.paste(bg.resize((bw, bh), Image.NEAREST), (margin, margin))
    out.paste(char.resize((cw, ch), Image.NEAREST), (margin, margin * 2 + bh))
    y = margin * 3 + bh + ch
    out.paste(prop.resize((pw, ph), Image.NEAREST), (margin, y))
    out.paste(desk.resize((dw, dh), Image.NEAREST), (margin * 2 + pw, y))
    return out


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    bg = make_bg()
    char = make_char()
    prop = make_prop()
    desk = make_desk()
    for img, name in ((bg, "bg.png"), (char, "char.png"), (prop, "prop.png"), (desk, "desk.png")):
        size = img.size
        assert size in ((448, 32), (96, 128), (16, 16), (78, 8)), (name, size)
        kb = save(img, name) / 1024.0
        print(f"{name}: {size[0]}x{size[1]}  {kb:.1f} KB")
    board = contact_sheet(bg, char, prop, desk)
    board.save("/tmp/wizard-art-board.png")
    print("contact sheet: /tmp/wizard-art-board.png", board.size)


if __name__ == "__main__":
    main()
