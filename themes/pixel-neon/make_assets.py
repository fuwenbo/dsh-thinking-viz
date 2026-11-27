#!/usr/bin/env python3
"""Vice City Nights — original pixel art for the pixel-neon theme.

Every pixel here is drawn from scratch with Pillow. No external images, no
game maps / vehicle liveries / characters / logos / screenshots are copied.

    python3 make_assets.py

Writes assets/*.png and a set of magnified previews in shots/art-*.png so the
result can be eyeballed without a browser. Re-runnable and deterministic.
"""

import os
import random

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
SHOTS = os.path.join(ROOT, "shots")

# ---------------------------------------------------------------- palette ---
INK = (6, 5, 14)
SKY = [
    (8, 5, 20), (10, 6, 24), (12, 7, 28), (15, 8, 33),
    (20, 10, 39), (27, 12, 45), (36, 15, 52), (48, 18, 59),
    (62, 21, 65), (78, 25, 71), (94, 30, 77), (110, 37, 84),
]
PINK = (255, 79, 163)
CYAN = (79, 230, 255)
AMBER = (255, 209, 102)
RED = (255, 47, 95)
GREEN = (111, 255, 176)
CREAM = (255, 233, 201)

FAR_BODY = (12, 8, 22)
FAR_RIM = (46, 28, 64)
NEAR_BODY = (24, 14, 44)
NEAR_RIM = (72, 44, 96)

WATER = [(11, 19, 44), (9, 16, 37), (8, 13, 33)]
ROAD = [
    (24, 20, 42), (22, 18, 38), (20, 17, 35), (19, 16, 33),
    (17, 15, 30), (16, 14, 29), (15, 13, 27), (14, 12, 26),
    (13, 11, 24), (12, 10, 23), (11, 10, 21), (10, 9, 20),
    (9, 8, 18), (9, 7, 17), (8, 7, 16), (7, 6, 14),
]


def rgba(c, a=255):
    return c if len(c) == 4 else (c[0], c[1], c[2], a)


def blend(dst, src):
    sa = src[3] / 255.0
    da = dst[3] / 255.0
    oa = sa + da * (1 - sa)
    if oa <= 0:
        return (0, 0, 0, 0)
    out = [int(round((src[i] * sa + dst[i] * da * (1 - sa)) / oa)) for i in range(3)]
    return (out[0], out[1], out[2], int(round(oa * 255)))


class Canvas:
    """Tiny RGBA raster helper. All coordinates are inclusive."""

    def __init__(self, w, h, color=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.image = Image.new("RGBA", (w, h), color)

    def put(self, x, y, color):
        x, y = int(x), int(y)
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        c = rgba(color)
        if c[3] == 255:
            self.image.putpixel((x, y), c)
        elif c[3] > 0:
            self.image.putpixel((x, y), blend(self.image.getpixel((x, y)), c))

    def row(self, x0, x1, y, color):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.put(x, y, color)

    def col(self, x, y0, y1, color):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.put(x, y, color)

    def box(self, x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def paste(self, img, x, y):
        self.image.paste(img, (x, y), img)

    def save(self, name):
        os.makedirs(ASSETS, exist_ok=True)
        path = os.path.join(ASSETS, name)
        self.image.save(path, "PNG", optimize=True)
        print("  %-14s %3dx%-3d %6dB" % (name, self.w, self.h, os.path.getsize(path)))


# ------------------------------------------------------------------- sky ----
FAR_BUILDINGS = [
    (0, 4, 10), (12, 2, 6), (20, 5, 12), (34, 3, 8), (44, 6, 14),
    (60, 2, 6), (68, 4, 10), (80, 7, 16), (98, 3, 8), (108, 5, 12),
    (122, 2, 7), (132, 6, 14), (148, 4, 9), (160, 3, 8), (170, 6, 12),
    (184, 2, 6), (192, 5, 10), (204, 7, 18), (224, 3, 8), (234, 5, 12),
    (248, 4, 9), (260, 2, 6), (268, 6, 14), (284, 4, 10), (296, 3, 8),
    (306, 5, 14), (322, 2, 7), (330, 6, 12), (344, 4, 10), (356, 3, 8),
    (366, 5, 14), (382, 2, 6), (390, 6, 12), (404, 4, 10), (416, 3, 8),
    (426, 5, 14), (442, 2, 6),
]
NEAR_BUILDINGS = [
    (18, 1, 8), (60, 0, 5), (90, 5, 10), (120, 2, 6), (170, 4, 8),
    (200, 1, 6), (230, 5, 8), (262, 3, 6), (300, 0, 5), (330, 4, 8),
    (380, 2, 6), (410, 5, 8),
]
FAR_WINDOWS = [(90, 76, 120, 150), (70, 96, 120, 130), (120, 80, 110, 130)]
NEAR_WINDOWS = [(255, 200, 120, 210), (255, 120, 170, 190), (110, 220, 240, 170), (190, 150, 220, 150)]


def draw_moon(cv):
    layer = Canvas(9, 9)
    for y in range(9):
        for x in range(9):
            dx, dy = x - 4, y - 4
            d = dx * dx + dy * dy
            if d <= 4.6:
                layer.put(x, y, (255, 214, 214))
            elif d <= 13.0:
                layer.put(x, y, (255, 170, 200, 34))
    for y in range(9):
        for x in range(9):
            dx, dy = x - 5.5, y - 2.5
            if dx * dx + dy * dy <= 3.0:
                layer.image.putpixel((x, y), (0, 0, 0, 0))
    cv.paste(layer.image, 243, -1)


def draw_skyline(cv):
    rng = random.Random(7)
    for x0, top, w in FAR_BUILDINGS:
        cv.box(x0, top, x0 + w - 1, 11, FAR_BODY)
        cv.row(x0, x0 + w - 1, top, FAR_RIM)
        cv.col(x0 + w - 1, top + 1, 11, (28, 18, 46, 170))
        for wx in range(x0 + 2, x0 + w - 1, 2):
            for wy in range(top + 2, 11, 2):
                if rng.random() < 0.16:
                    c = rng.choice(FAR_WINDOWS)
                    cv.put(wx, wy, c)
                    if rng.random() < 0.32:
                        cv.put(wx + 1, wy, (c[0], c[1], c[2], c[3] // 2))
    for x0, top, w in NEAR_BUILDINGS:
        cv.box(x0, top, x0 + w - 1, 11, NEAR_BODY)
        cv.row(x0, x0 + w - 1, top, NEAR_RIM)
        if top > 0:
            cv.col(x0 + w // 2, max(0, top - 2), top - 1, (16, 11, 28))
        for wx in range(x0 + 2, x0 + w - 1, 2):
            for wy in range(top + 2, 11, 2):
                if rng.random() < 0.26:
                    c = rng.choice(NEAR_WINDOWS)
                    cv.put(wx, wy, c)
                    if rng.random() < 0.4:
                        cv.put(wx + 1, wy, (c[0], c[1], c[2], min(255, c[3] + 30)))
        if rng.random() < 0.55:
            cv.col(x0 + 1, top + 1, 10, rng.choice([(255, 79, 163, 90), (79, 230, 255, 80)]))
        if w >= 7 and rng.random() < 0.4:
            sx = x0 + 2
            cv.box(sx, top + 1, sx + 4, top + 1, (255, 79, 163, 150))
            cv.box(sx, top + 2, sx + 4, top + 2, (120, 34, 84, 120))
        # vertical neon sign on some towers
        if w >= 6 and rng.random() < 0.45:
            sx = x0 + w - 2
            tint = rng.choice([PINK, CYAN, AMBER])
            y1 = min(10, top + 4)
            cv.col(sx, top + 1, y1, (tint[0], tint[1], tint[2], 235))
            cv.col(sx - 1, top + 1, y1, (tint[0], tint[1], tint[2], 38))
            cv.col(sx + 1, top + 1, y1, (tint[0], tint[1], tint[2], 38))


REFLECTIONS = [
    (22, 3, PINK), (58, 2, AMBER), (96, 4, CYAN), (128, 2, AMBER),
    (166, 3, PINK), (204, 2, CYAN), (236, 3, AMBER), (246, 5, (255, 190, 220)),
    (284, 2, PINK), (318, 3, CYAN), (350, 4, AMBER), (392, 2, PINK),
    (420, 3, CYAN),
]


def draw_water(cv):
    for i, c in enumerate(WATER):
        cv.row(0, 447, 12 + i, c)
    cv.row(0, 447, 12, (60, 26, 62, 70))
    rng = random.Random(23)
    for x, w, c in REFLECTIONS:
        cv.row(x, x + w - 1, 12, (c[0], c[1], c[2], 120))
        cv.row(x + 1, x + w, 13, (c[0], c[1], c[2], 80))
        cv.row(x + 1, x + w - 1, 14, (c[0], c[1], c[2], 52))
    for _ in range(14):
        x = rng.randrange(2, 446)
        y = rng.randrange(12, 15)
        cv.put(x, y, (255, 236, 246, rng.choice([90, 130, 170])))
    cv.row(0, 447, 15, (26, 20, 44))
    cv.row(0, 447, 16, (13, 10, 26))
    for x in (40, 96, 155, 240, 320, 400):
        cv.col(x, 15, 16, (8, 7, 18))
    cv.row(0, 447, 16, (120, 90, 60, 26))


def draw_road(cv):
    for i, c in enumerate(ROAD):
        cv.row(0, 447, 17 + i, c)
    cv.row(0, 447, 17, (62, 46, 84, 110))
    for x in range(4, 448, 12):
        cv.row(x, min(447, x + 4), 21, (130, 122, 152, 100))
    for x in range(2, 448, 16):
        cv.row(x, min(447, x + 6), 27, (150, 140, 122, 78))
    # wet patch
    cv.box(118, 26, 138, 29, (9, 15, 30, 210))
    cv.row(120, 136, 25, (14, 22, 44, 160))
    cv.row(121, 125, 26, (255, 79, 163, 80))
    cv.row(128, 133, 27, (79, 230, 255, 70))
    cv.row(123, 127, 28, (255, 209, 102, 60))
    cv.row(130, 136, 29, (255, 79, 163, 46))
    # manhole
    cv.box(176, 23, 179, 24, (28, 24, 46))
    cv.row(176, 179, 23, (44, 38, 64))
    # skid marks near the car
    cv.row(320, 342, 29, (6, 6, 11, 110))
    cv.row(326, 344, 30, (6, 6, 11, 80))
    # small puddle under the tail lights
    cv.row(300, 309, 30, (12, 18, 36, 150))
    cv.row(303, 307, 30, (255, 79, 163, 56))


def make_bg():
    cv = Canvas(448, 32)
    for y, c in enumerate(SKY):
        cv.row(0, 447, y, c)
    for i, a in enumerate((16, 24, 34, 46)):
        cv.row(0, 447, 8 + i, (255, 79, 163, a))
    draw_moon(cv)
    draw_skyline(cv)
    draw_water(cv)
    draw_road(cv)
    cv.save("bg.png")
    return cv


# ------------------------------------------------------------------ env ----
def draw_palm(cv, bx, by, h):
    for i in range(h):
        y = by - i
        x = bx + (1 if i > h - 4 else 0)
        cv.put(x, y, (9, 12, 16))
        cv.put(x + 1, y, (16, 21, 24))
    top_x, top_y = bx + 1, by - h
    fronds = [
        [(0, -1), (0, -2), (0, -3)],
        [(-1, -1), (-2, -2), (-3, -2), (-4, -2)],
        [(-1, 0), (-2, 0), (-3, 1), (-4, 1)],
        [(-1, 1), (-2, 2), (-2, 3)],
        [(1, -1), (2, -2), (3, -3), (4, -3)],
        [(1, 0), (2, 0), (3, 1), (4, 1)],
        [(1, 1), (2, 2), (3, 3)],
    ]
    for path in fronds:
        for i, (dx, dy) in enumerate(path):
            c = (14, 24, 26) if i < len(path) - 1 else (52, 160, 130)
            cv.put(top_x + dx, top_y + dy, c)
    cv.put(top_x, top_y, (30, 70, 60))
    cv.put(top_x - 1, top_y - 1, (60, 200, 160, 150))
    cv.put(top_x + 2, top_y - 1, (40, 140, 120, 120))


def draw_lamp(cv, x, top):
    cv.col(x, top + 3, 16, (18, 20, 32))
    cv.col(x + 1, top + 3, 16, (10, 11, 20))
    cv.row(x, x + 2, top, (18, 20, 32))
    cv.row(x, x + 2, top + 1, (10, 11, 20))
    cv.put(x + 2, top + 1, (255, 214, 150))
    cv.put(x + 2, top + 2, (255, 170, 90, 190))
    cv.put(x + 1, top + 2, (255, 190, 120, 90))
    for dx, dy in ((-1, 0), (3, 0), (0, 3), (2, 3)):
        cv.put(x + 2 + dx, top + 1 + dy, (255, 190, 120, 40))
    cv.row(x - 4, x + 8, 17, (255, 180, 110, 22))
    cv.row(x - 2, x + 6, 18, (255, 180, 110, 14))


def make_env():
    cv = Canvas(448, 32)
    # --- motel block on the right ---
    x0 = 360
    cv.box(x0, 7, 447, 16, (26, 18, 44))
    cv.row(x0, 447, 7, (16, 10, 30))
    cv.row(x0 + 1, 446, 8, (38, 26, 62))
    cv.row(x0 + 1, 446, 7, (255, 79, 163, 210))
    for fx in (398, 424, 444):
        cv.put(fx, 7, (150, 44, 100, 190))
    for px in range(x0, 448, 22):
        cv.col(px, 9, 16, (32, 22, 54))
    # windows
    lit = {364: "warm", 376: "blue", 400: "warm", 412: "pink", 436: "warm"}
    for wx in (364, 376, 388, 400, 412, 424, 436):
        cv.box(wx, 9, wx + 3, 12, (58, 40, 82))
        cv.box(wx + 1, 10, wx + 2, 11, (12, 10, 24))
        kind = lit.get(wx)
        if kind == "warm":
            cv.box(wx + 1, 10, wx + 2, 11, (255, 206, 130))
            cv.row(wx + 1, wx + 2, 10, (255, 236, 186))
        elif kind == "blue":
            cv.box(wx + 1, 10, wx + 2, 11, (110, 220, 240))
            cv.row(wx + 1, wx + 2, 10, (190, 246, 255))
        elif kind == "pink":
            cv.box(wx + 1, 10, wx + 2, 11, (255, 120, 170))
            cv.row(wx + 1, wx + 2, 10, (255, 180, 210))
        cv.row(wx, wx + 3, 13, (44, 30, 68))
        if kind:
            cv.row(wx - 2, wx + 5, 17, (255, 180, 110, 16))
    # door
    cv.box(362, 13, 367, 16, (10, 8, 20))
    cv.col(361, 12, 16, (255, 209, 102, 150))
    cv.row(362, 367, 12, (255, 209, 102, 90))
    cv.put(366, 14, (255, 209, 102))
    # AC units
    for ax in (392, 416):
        cv.box(ax, 13, ax + 2, 14, (58, 50, 78))
        cv.row(ax, ax + 2, 13, (78, 68, 100))
    # vertical blade sign at the right edge
    cv.box(438, 8, 447, 16, (16, 10, 30))
    cv.col(438, 8, 16, (60, 170, 200, 190))
    cv.row(438, 447, 8, (60, 170, 200, 190))
    for gy in (10, 12, 14):
        cv.row(440, 445, gy, (236, 64, 146, 200))
    cv.row(440, 445, 15, (255, 209, 102, 100))
    # wall base + neon strip
    cv.row(x0, 447, 16, (14, 10, 26))
    cv.row(x0, 447, 15, (255, 79, 163, 40))
    cv.row(362, 402, 18, (255, 180, 110, 18))
    cv.row(436, 447, 18, (255, 79, 163, 20))

    # --- promenade palms & lamps ---
    draw_palm(cv, 44, 16, 8)
    draw_palm(cv, 232, 16, 10)
    draw_palm(cv, 330, 16, 9)
    draw_palm(cv, 420, 16, 11)
    draw_lamp(cv, 100, 3)
    draw_lamp(cv, 190, 4)
    draw_lamp(cv, 286, 3)
    draw_lamp(cv, 340, 2)

    cv.save("env.png")
    return cv


# ------------------------------------------------------------------ car ----
CAR_BODY = {
    2: (17, 30), 3: (16, 31), 4: (15, 32),
    5: (13, 34), 6: (12, 35), 7: (12, 35), 8: (11, 36), 9: (11, 36),
    10: (9, 38), 11: (7, 40),
    12: (4, 43), 13: (3, 44), 14: (2, 45), 15: (2, 45),
    16: (3, 44), 17: (3, 44), 18: (5, 42),
    19: (6, 41), 20: (8, 39), 21: (10, 37),
}
CAR_TIRES = [(4, 10), (37, 43)]
CAR_ROW_COLORS = {
    2: (62, 130, 162), 3: (42, 98, 130), 4: (28, 68, 98),
    5: (26, 62, 90), 6: (24, 58, 84), 7: (24, 58, 84), 8: (22, 54, 80), 9: (22, 54, 80),
    10: (30, 70, 98), 11: (22, 52, 76),
    12: (20, 46, 70), 13: (20, 46, 68), 14: (19, 44, 66), 15: (18, 42, 64),
    16: (15, 36, 58), 17: (13, 30, 50), 18: (12, 26, 44),
    19: (20, 28, 44), 20: (15, 21, 36), 21: (12, 17, 30),
}
GLASS = {5: (15, 32), 6: (14, 33), 7: (14, 33), 8: (13, 34), 9: (13, 34)}


def car_cell(row, frame):
    cv = Canvas(48, 24)
    # ground shadow first
    cv.row(3, 44, 22, (0, 0, 0, 80))
    cv.row(2, 45, 23, (0, 0, 0, 105))
    mask = set()
    for y, (x0, x1) in CAR_BODY.items():
        for x in range(x0, x1 + 1):
            mask.add((x, y))
    for x0, x1 in CAR_TIRES:
        for y in range(19, 24):
            for x in range(x0, x1 + 1):
                mask.add((x, y))
    # 1px outline around the union silhouette
    for (x, y) in list(mask):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 48 and 0 <= ny < 24 and (nx, ny) not in mask:
                cv.put(nx, ny, INK)
    # body fill
    for y, (x0, x1) in CAR_BODY.items():
        c = CAR_ROW_COLORS[y]
        for x in range(x0, x1 + 1):
            cv.put(x, y, c)
    # roof: lit top edge + panel shading
    cv.row(17, 30, 2, (78, 150, 184))
    cv.row(16, 31, 3, (50, 112, 146))
    cv.row(15, 32, 4, (34, 80, 110))
    # rear glass (inset 2px from the C-pillars)
    for y, (x0, x1) in GLASS.items():
        cv.row(x0, x1, y, (7, 14, 26))
    cv.row(15, 32, 5, (22, 46, 70))
    for y in (6, 7, 8, 9):
        x0, x1 = GLASS[y]
        cv.row(x0 + 1, x1 - 1, y, (10, 21, 38) if y < 8 else (9, 19, 34))
    for x, y in ((16, 6), (17, 7), (18, 7), (19, 8), (20, 8)):
        cv.put(x, y, (46, 96, 128))
    for x, y in ((31, 6), (30, 7), (30, 8)):
        cv.put(x, y, (28, 62, 88))
    cv.put(22, 7, (255, 120, 170, 200))
    cv.put(24, 9, (79, 230, 255, 160))
    # head rests
    for hx in (19, 27):
        cv.box(hx, 6, hx + 2, 8, (20, 36, 56))
        cv.row(hx, hx + 2, 6, (30, 52, 76))
        cv.put(hx, 7, (24, 44, 66))
    # trunk lip highlight
    cv.row(10, 37, 10, (44, 96, 126))
    # roof corner rim lights
    cv.put(17, 2, (255, 110, 160))
    cv.put(30, 2, (79, 230, 255))
    cv.put(16, 3, (196, 64, 124))
    cv.put(31, 3, (54, 170, 200))
    # side rim light down both flanks
    for y in range(2, 19):
        x0, x1 = CAR_BODY[y]
        cv.put(x0, y, (186, 62, 120) if y > 4 else (255, 110, 160))
        cv.put(x1, y, (42, 142, 176) if y > 4 else (79, 230, 255))
    # tail light housing + lens
    for hx0 in (6, 32):
        cv.box(hx0, 12, hx0 + 9, 15, (28, 8, 20))
        cv.row(hx0 + 1, hx0 + 8, 13, (255, 140, 166))
        cv.row(hx0 + 1, hx0 + 8, 14, (240, 48, 92))
        cv.row(hx0 + 1, hx0 + 8, 15, (150, 18, 44))
        cv.put(hx0 + 1, 13, (255, 204, 218))
        cv.put(hx0 + 8, 13, (255, 182, 200))
        cv.put(hx0 + 1, 14, (255, 96, 128))
        cv.put(hx0 + 8, 14, (255, 96, 128))
        cv.put(hx0 + 1, 15, (96, 12, 30))
        cv.put(hx0 + 8, 15, (96, 12, 30))
    # center tail strip between the lights
    cv.row(16, 31, 12, (30, 10, 22))
    cv.row(16, 31, 13, (72, 16, 36))
    cv.put(23, 13, (120, 30, 52))
    # plate
    cv.box(19, 16, 28, 18, (8, 8, 14))
    cv.row(20, 27, 16, (198, 204, 216))
    cv.row(20, 27, 17, (170, 178, 194))
    for px in (22, 24, 26):
        cv.put(px, 16, (56, 58, 70))
        cv.put(px, 17, (52, 54, 66))
    cv.row(21, 26, 18, (255, 214, 150, 90))
    # bumper
    cv.row(7, 40, 19, (30, 40, 58))
    cv.row(8, 39, 19, (38, 48, 68))
    cv.row(9, 12, 20, (196, 52, 82))
    cv.row(35, 38, 20, (196, 52, 82))
    cv.put(6, 19, (8, 10, 18))
    cv.put(41, 19, (8, 10, 18))
    cv.row(13, 34, 21, (7, 9, 16))
    for fx in range(16, 34, 4):
        cv.put(fx, 21, (28, 34, 50))
    for ex in (15, 31):
        cv.box(ex, 20, ex + 1, 21, (88, 94, 110))
        cv.put(ex, 21, (8, 8, 14))
        cv.put(ex + 1, 20, (150, 154, 168))
    # wheels
    for i, (x0, x1) in enumerate(CAR_TIRES):
        for y in range(19, 23):
            for x in range(x0, x1 + 1):
                cv.put(x, y, (11, 11, 18))
        for x in range(x0, x1 + 1):
            cv.put(x, 23, (21, 21, 32))
        cv.row(x0, x1, 19, (30, 32, 46))
        side = (150, 50, 90) if i == 0 else (40, 120, 150)
        inner = (96, 32, 62) if i == 0 else (26, 82, 104)
        cv.col(x0 if i == 0 else x1, 19, 22, side)
        cv.col((x0 + 1) if i == 0 else (x1 - 1), 20, 22, inner)
        step = 0 if row in (0, 2) else frame
        for y in range(20, 23):
            for x in range(x0 + 1, x1):
                if (x + y + step) % 3 == 0:
                    cv.put(x, y, (34, 36, 50))
    # ------- state accents -------
    if row == 0:  # idle: tail lights breathe
        pulse = [0, 1, 1, 0][frame]
        if pulse:
            for sx in (7, 33):
                cv.row(sx, sx + 7, 14, (255, 78, 116))
    if row == 1:  # action: engine running, exhaust pops
        for sx in (7, 33):
            cv.row(sx, sx + 7, 13, (255, 150, 176))
        cv.put(16, 20, (236, 252, 255))
        cv.put(30, 20, (236, 252, 255))
        puffs = [(14, 22, 4), (13, 23, 3), (30, 22, 4), (29, 23, 3)]
        for i, (x, y, w) in enumerate(puffs):
            if (frame + i) % 2 == 0:
                cv.row(x, x + w, y, (79, 230, 255, 200))
                cv.put(x + 1, y, (236, 252, 255, 230))
                cv.put(x + 2, y - 1, (255, 140, 190, 180))
        if frame == 0:
            cv.row(11, 21, 23, (120, 230, 255, 110))
            cv.row(26, 36, 23, (120, 230, 255, 110))
    if row == 2:  # success: brake flare + sparkles
        for sx in (7, 33):
            cv.row(sx, sx + 7, 13, (255, 206, 218))
            cv.row(sx, sx + 7, 14, (255, 126, 156))
        cv.row(16, 31, 15, (255, 158, 184))
        for i, (x, y) in enumerate(((8, 6), (41, 5), (5, 2), (44, 9), (24, 3))):
            if frame >= i:
                cv.put(x, y, CREAM)
                cv.put(x + 1, y, (255, 214, 120, 160))
        if frame >= 2:
            cv.row(20, 27, 18, (255, 236, 170, 130))
    if row == 3:  # error: hazards + smoke
        blink = frame % 2 == 0
        for sx in (7, 33):
            cv.row(sx, sx + 7, 13, (255, 176, 64) if blink else (80, 40, 26))
            cv.row(sx, sx + 7, 14, (255, 132, 32) if blink else (56, 28, 22))
        if blink:
            cv.put(5, 12, (255, 200, 90))
            cv.put(42, 12, (255, 200, 90))
        if frame < 2:
            cv.box(33, 21, 40, 23, (74, 76, 90, 120))
            cv.put(36, 21, (104, 106, 120, 130))
    return cv


def make_car():
    sheet = Canvas(192, 96)
    for row in range(4):
        for frame in range(4):
            cell = car_cell(row, frame)
            sheet.paste(cell.image, frame * 48, row * 24)
    sheet.save("car.png")
    return sheet


# ----------------------------------------------------------------- char ----
def driver_cell(pose, frame):
    cv = Canvas(24, 32)
    bob = 0
    if pose == "idle":
        bob = 1 if frame in (1, 2) else 0
    elif pose == "action":
        bob = [0, 1, 0, 1][frame]
    elif pose == "success":
        bob = [0, 0, 1, 0][frame]
    # --- silhouette (ink) ---
    def sil(x0, y0, x1, y1):
        cv.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1, INK)

    hx0, hy0, hx1, hy1 = 8, 3 + bob, 15, 9 + bob
    tx0, ty0, tx1, ty1 = 7, 10 + bob, 16, 19 + bob
    sil(hx0, hy0, hx1, hy1)
    sil(tx0, ty0, tx1, ty1)
    arm_mode = pose
    if arm_mode == "success":
        sil(17, 4 + bob, 19, 11 + bob)
        sil(3, 12 + bob, 6, 20 + bob)
    elif arm_mode == "error":
        sil(2, 13 + bob, 6, 16 + bob)
        sil(17, 13 + bob, 21, 16 + bob)
    elif arm_mode == "action":
        sw = frame % 2
        if sw:
            sil(4, 12 + bob, 6, 19 + bob)
            sil(17, 9 + bob, 19, 16 + bob)
        else:
            sil(4, 9 + bob, 6, 16 + bob)
            sil(17, 12 + bob, 19, 19 + bob)
    else:
        sil(3, 10 + bob, 6, 20 + bob)
        sil(17, 10 + bob, 20, 20 + bob)
    leg_shift = 0
    if pose == "action":
        leg_shift = 1 if frame % 2 == 0 else -1
    sil(7, 20, 16, 30)
    sil(6, 29, 12, 31)
    sil(11, 29, 17, 31)
    # --- head ---
    cv.box(hx0, hy0, hx1, hy1, (176, 120, 96))
    cv.box(hx0, hy0, hx1, hy0 + 1, (26, 21, 44))
    cv.row(hx0 + 1, hx1 - 1, hy0 + 1, (40, 32, 62))
    cv.row(hx0 + 2, hx1 - 3, hy0 + 1, (79, 230, 255, 210))
    cv.row(hx0, hx1, hy0 + 2, (18, 15, 34))
    cv.put(hx0 - 1, hy0 + 2, (18, 15, 34))
    cv.row(hx0 + 1, hx1, hy0 + 3, (150, 100, 80))
    cv.box(hx0, hy0 + 4, hx1, hy1, (176, 120, 96))
    cv.row(hx0, hx1, hy1, (148, 98, 80))
    eyes = (10, hy0 + 4) if pose != "error" else (10, hy0 + 5)
    blink = pose == "idle" and frame == 3
    if blink:
        cv.row(10, 11, eyes[1], (60, 38, 40))
        cv.row(13, 14, eyes[1], (60, 38, 40))
    else:
        cv.put(10, eyes[1], (24, 18, 26))
        cv.put(13, eyes[1], (24, 18, 26))
    cv.put(12, hy0 + 5, (150, 100, 80))
    if pose == "success":
        cv.row(11, 13, hy1 - 1, (230, 230, 240))
    elif pose == "error":
        cv.row(11, 13, hy1, (110, 70, 70))
    else:
        cv.row(11, 13, hy1, (120, 70, 64))
    # rim light: neon only on the cap brim, face edges get darker skin
    cv.col(hx0, hy0 + 2, hy0 + 2, (240, 110, 160))
    cv.col(hx1, hy0 + 2, hy0 + 2, (90, 210, 240))
    cv.col(hx0, hy0 + 4, hy1 - 1, (150, 100, 82))
    cv.col(hx1, hy0 + 4, hy1 - 1, (146, 96, 78))
    # --- torso ---
    cv.box(tx0, ty0, tx1, ty1, (170, 52, 104))
    cv.box(tx0, ty0, tx1, ty0, (30, 26, 46))
    cv.row(tx0 + 2, tx1 - 2, ty0, CYAN)
    cv.row(tx0 + 3, tx1 - 3, ty0, (214, 246, 255))
    cv.box(11, ty0, 12, ty0, (150, 100, 80))
    cv.put(11, ty0, (128, 84, 70))
    cv.box(tx0 + 1, ty0 + 2, tx1 - 1, ty1 - 1, (170, 52, 104))
    cv.col(12, ty0 + 2, ty1 - 1, (232, 96, 148))
    cv.row(tx0 + 1, tx0 + 3, ty1 - 4, (122, 34, 76))
    cv.row(tx1 - 3, tx1 - 1, ty1 - 4, (122, 34, 76))
    cv.row(tx0, tx1, ty1, (30, 26, 46))
    cv.put(11, ty1, (186, 182, 206))
    cv.put(12, ty1, (186, 182, 206))
    cv.col(tx0, ty0 + 2, ty1 - 2, (240, 110, 160))
    cv.col(tx1, ty0 + 2, ty1 - 2, (90, 210, 240))
    cv.col(tx0 + 1, ty0 + 2, ty0 + 4, (198, 72, 126))
    # --- arms ---
    if arm_mode == "success":
        cv.box(17, 5 + bob, 19, 11 + bob, (170, 52, 104))
        cv.box(17, 4 + bob, 19, 4 + bob, (176, 120, 96))
        cv.row(17, 19, 4 + bob, (230, 170, 150))
        cv.box(3, 12 + bob, 6, 20 + bob, (170, 52, 104))
        cv.box(3, 20 + bob, 6, 20 + bob, (176, 120, 96))
        cv.col(4, 12 + bob, 19 + bob, (240, 110, 160))
        cv.col(18, 5 + bob, 11 + bob, (90, 210, 240))
        cv.put(20, 4 + bob, GREEN)
        cv.put(21, 3 + bob, (111, 255, 176, 140))
    elif arm_mode == "error":
        cv.box(2, 13 + bob, 6, 16 + bob, (170, 52, 104))
        cv.box(2, 13 + bob, 2, 16 + bob, (176, 120, 96))
        cv.box(17, 13 + bob, 21, 16 + bob, (170, 52, 104))
        cv.box(21, 13 + bob, 21, 16 + bob, (176, 120, 96))
        cv.row(2, 6, 16 + bob, (122, 34, 76))
        cv.row(17, 21, 16 + bob, (122, 34, 76))
        # floating amber warning
        cv.col(19, 2, 4, (255, 180, 80, 200) if frame % 2 == 0 else (120, 80, 50, 160))
        cv.put(19, 6, (255, 180, 80, 200) if frame % 2 == 0 else (120, 80, 50, 160))
    elif arm_mode == "action":
        sw = frame % 2
        if sw:
            cv.box(4, 12 + bob, 6, 19 + bob, (170, 52, 104))
            cv.box(17, 9 + bob, 19, 16 + bob, (170, 52, 104))
            cv.put(5, 19 + bob, (176, 120, 96))
            cv.put(18, 16 + bob, (176, 120, 96))
            cv.col(5, 12 + bob, 18 + bob, (122, 34, 76))
            cv.col(19, 9 + bob, 15 + bob, (90, 210, 240))
        else:
            cv.box(4, 9 + bob, 6, 16 + bob, (170, 52, 104))
            cv.box(17, 12 + bob, 19, 19 + bob, (170, 52, 104))
            cv.put(5, 16 + bob, (176, 120, 96))
            cv.put(18, 19 + bob, (176, 120, 96))
            cv.col(5, 9 + bob, 15 + bob, (240, 110, 160))
            cv.col(19, 12 + bob, 18 + bob, (122, 34, 76))
    else:
        cv.box(3, 10 + bob, 6, 20 + bob, (170, 52, 104))
        cv.box(17, 10 + bob, 20, 20 + bob, (170, 52, 104))
        cv.box(3, 20 + bob, 6, 20 + bob, (176, 120, 96))
        cv.box(17, 20 + bob, 20, 20 + bob, (176, 120, 96))
        cv.col(4, 11 + bob, 19 + bob, (240, 110, 160))
        cv.col(19, 11 + bob, 19 + bob, (90, 210, 240))
    # --- legs ---
    pants = (26, 22, 44)
    shoe = (30, 24, 44)
    sole = (206, 202, 220)
    if pose == "action":
        if leg_shift > 0:
            cv.box(6, 21, 9, 29, pants)
            cv.box(13, 21, 16, 28, pants)
            cv.col(7, 21, 28, (44, 36, 70))
            cv.col(14, 21, 27, (44, 36, 70))
            cv.box(5, 29, 9, 30, shoe)
            cv.box(13, 28, 17, 30, shoe)
            cv.row(5, 9, 30, sole)
            cv.row(13, 17, 30, sole)
            cv.row(5, 9, 29, (79, 230, 255, 140))
            cv.row(13, 17, 29, (240, 110, 160, 140))
        else:
            cv.box(8, 21, 11, 28, pants)
            cv.box(14, 21, 17, 29, pants)
            cv.col(9, 21, 27, (44, 36, 70))
            cv.col(15, 21, 28, (44, 36, 70))
            cv.box(7, 28, 11, 30, shoe)
            cv.box(14, 29, 18, 30, shoe)
            cv.row(7, 11, 30, sole)
            cv.row(14, 18, 30, sole)
            cv.row(7, 11, 29, (240, 110, 160, 140))
            cv.row(14, 18, 29, (79, 230, 255, 140))
    else:
        cv.box(8, 21, 10, 29, pants)
        cv.box(13, 21, 15, 29, pants)
        cv.col(9, 21, 28, (44, 36, 70))
        cv.col(14, 21, 28, (44, 36, 70))
        cv.box(7, 29, 10, 30, shoe)
        cv.box(13, 29, 16, 30, shoe)
        cv.row(7, 10, 30, sole)
        cv.row(13, 16, 30, sole)
        cv.row(7, 10, 29, (79, 230, 255, 110))
        cv.row(13, 16, 29, (79, 230, 255, 110))
    cv.row(7, 16, 31, (18, 18, 26))
    return cv


def make_char():
    sheet = Canvas(96, 128)
    poses = ["idle", "action", "success", "error"]
    for row, pose in enumerate(poses):
        for frame in range(4):
            cell = driver_cell(pose, frame)
            sheet.paste(cell.image, frame * 24, row * 32)
    sheet.save("char.png")
    return sheet


# ------------------------------------------------------------------ gps ----
def make_gps():
    cv = Canvas(42, 13)
    cv.box(0, 0, 41, 12, (10, 14, 28, 255))
    cv.row(1, 40, 0, (54, 72, 108))
    cv.row(1, 40, 12, (40, 52, 82))
    cv.col(0, 1, 11, (54, 72, 108))
    cv.col(41, 1, 11, (40, 52, 82))
    cv.box(1, 1, 40, 3, (18, 26, 48))
    cv.box(3, 1, 6, 2, (79, 230, 255, 220))
    cv.put(4, 2, (220, 250, 255))
    for i, h in enumerate((1, 2, 2, 3)):
        cv.col(33 + i * 2, 3 - h, 3, (255, 79, 163, 200) if i == 3 else (79, 230, 255, 160))
    cv.row(1, 40, 3, (34, 46, 76))
    cv.box(2, 4, 39, 11, (12, 18, 34))
    cv.row(2, 39, 4, (8, 12, 24))
    for x in (7, 13, 21, 28, 35):
        cv.col(x, 5, 11, (24, 34, 56))
    for y in (6, 9):
        cv.row(2, 39, y, (24, 34, 56))
    cv.box(14, 7, 19, 8, (16, 24, 42))
    cv.box(23, 5, 27, 6, (18, 26, 44))
    cv.row(8, 12, 10, (20, 30, 50))
    cv.box(29, 7, 38, 8, (22, 16, 36))
    cv.row(29, 38, 7, (255, 79, 163, 70))
    cv.put(2, 11, (79, 230, 255, 120))
    cv.put(39, 5, (255, 79, 163, 130))
    cv.save("gps.png")
    return cv


# ----------------------------------------------------------------- prop ----
def make_prop():
    cv = Canvas(16, 16)
    # post + base
    cv.col(7, 9, 15, (52, 44, 84))
    cv.col(8, 9, 15, (16, 12, 30))
    cv.col(7, 9, 14, (86, 78, 126))
    cv.row(5, 10, 15, (34, 28, 56))
    cv.put(6, 15, (20, 16, 40))
    # board
    cv.box(1, 1, 14, 9, (12, 9, 26))
    cv.row(1, 14, 1, (255, 79, 163))
    cv.row(1, 14, 9, (255, 79, 163, 170))
    cv.col(1, 2, 8, (255, 79, 163, 170))
    cv.col(14, 2, 8, (79, 230, 255, 170))
    cv.put(2, 2, (255, 196, 220))
    cv.put(13, 8, (200, 250, 255))
    cv.box(2, 2, 13, 8, (16, 12, 32))
    # palm glyph
    cv.col(6, 4, 7, (79, 230, 255))
    cv.put(5, 4, (79, 230, 255))
    cv.put(7, 4, (79, 230, 255))
    cv.put(4, 5, (79, 230, 255))
    cv.put(8, 5, (79, 230, 255))
    cv.put(5, 5, (79, 230, 255))
    cv.put(7, 5, (79, 230, 255))
    cv.put(3, 4, (79, 230, 255, 150))
    cv.put(9, 4, (79, 230, 255, 150))
    # amber sun
    cv.box(10, 3, 11, 4, (255, 209, 102, 210))
    cv.put(10, 2, (255, 209, 102, 110))
    cv.put(11, 5, (255, 209, 102, 110))
    # ground line
    cv.row(3, 12, 7, (255, 209, 102, 150))
    cv.put(2, 8, (255, 79, 163, 110))
    cv.put(13, 2, (79, 230, 255, 110))
    cv.save("prop.png")
    return cv


# -------------------------------------------------------------- previews ----
def up(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def scene_preview(bg, env, car, char, gps, prop, frame=0, clip="idle"):
    scene = bg.image.copy()
    scene.alpha_composite(env.image)
    row = {"idle": 0, "action": 1, "success": 2, "error": 3}[clip]
    cell = car_cell(row, frame)
    scene.alpha_composite(cell.image, (310, 6))
    dcell = driver_cell(clip, frame)
    scene.alpha_composite(dcell.image, (358, 0))
    scene.alpha_composite(prop.image, (385, 16))
    scene.alpha_composite(gps.image, (403, 18))
    return scene


def main():
    os.makedirs(SHOTS, exist_ok=True)
    print("drawing pixel-neon assets")
    bg = make_bg()
    env = make_env()
    car = make_car()
    char = make_char()
    gps = make_gps()
    prop = make_prop()

    print("writing previews")
    up(bg.image, 3).save(os.path.join(SHOTS, "art-bg.png"), "PNG", optimize=True)
    merged = bg.image.copy()
    merged.alpha_composite(env.image)
    up(merged, 3).save(os.path.join(SHOTS, "art-env.png"), "PNG", optimize=True)
    up(car.image, 5).save(os.path.join(SHOTS, "art-car.png"), "PNG", optimize=True)
    up(char.image, 5).save(os.path.join(SHOTS, "art-char.png"), "PNG", optimize=True)
    up(gps.image, 8).save(os.path.join(SHOTS, "art-gps.png"), "PNG", optimize=True)
    up(prop.image, 8).save(os.path.join(SHOTS, "art-prop.png"), "PNG", optimize=True)
    for clip, frame in (("idle", 0), ("action", 1), ("success", 2), ("error", 1)):
        preview = scene_preview(bg, env, car, char, gps, prop, frame, clip)
        up(preview, 3).save(os.path.join(SHOTS, "art-scene-%s.png" % clip), "PNG", optimize=True)
    print("done")


if __name__ == "__main__":
    main()
