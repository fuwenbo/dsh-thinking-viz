#!/usr/bin/env python3
"""Original pixel art for the "Survival Protocol" (pixel-resident) theme.

Everything is drawn from scratch with Pillow primitives -- no third party art,
no traced references.  The palette, the survivor and the console are authored
for this theme only.

Run:  python3 themes/pixel-resident/make_assets.py
      python3 themes/pixel-resident/make_assets.py --preview /tmp/resident.png

Outputs (all inside themes/pixel-resident/assets):
  bg.png       448x32   dark lab corridor, emergency strip, wall gear, floor
  char.png     96x128   4x4 sprite sheet, 24x32 cells, rows idle/action/
                        success/error
  station.png  96x28    forensic CRT console placed at (318, 4) by mount.js
  prop.png     16x16    key-card pedestal placed at (400, 16) by mount.js
"""

import argparse
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")

# ---------------------------------------------------------------------------
# palette (dark teal lab + CRT green + alarm red)
# ---------------------------------------------------------------------------
INK = (5, 7, 10)
WALL_0 = (12, 18, 18)
WALL_1 = (18, 27, 25)
WALL_2 = (27, 38, 34)
WALL_3 = (40, 55, 48)
PIPE_0 = (13, 19, 19)
PIPE_1 = (27, 38, 35)
PIPE_2 = (47, 63, 56)
FLOOR_0 = (8, 12, 13)
FLOOR_1 = (14, 20, 19)
FLOOR_2 = (26, 38, 33)
GREEN_0 = (6, 17, 9)
GREEN_1 = (15, 47, 29)
GREEN_2 = (33, 98, 59)
GREEN_3 = (74, 164, 101)
GREEN_4 = (152, 242, 182)
AMBER_0 = (62, 46, 17)
AMBER_1 = (178, 132, 49)
AMBER_2 = (242, 200, 100)
RED_0 = (28, 8, 10)
RED_1 = (76, 15, 19)
RED_2 = (154, 33, 37)
RED_3 = (255, 74, 70)
RED_4 = (255, 180, 165)

SKIN = (190, 138, 98)
SKIN_D = (134, 90, 60)
SKIN_L = (216, 164, 116)
HAIR = (42, 33, 25)
HAIR_L = (66, 51, 37)
JACKET = (60, 76, 55)
JACKET_L = (91, 109, 76)
JACKET_D = (34, 43, 30)
VEST = (41, 47, 40)
VEST_L = (73, 85, 68)
PANTS = (50, 58, 49)
PANTS_D = (31, 37, 30)
BOOT = (23, 27, 21)
BOOT_L = (52, 57, 43)
METAL = (106, 122, 112)
METAL_D = (52, 64, 58)
METAL_L = (146, 162, 148)
GREEN_RIM = (58, 118, 86)
GREEN_RIM_HI = (142, 255, 192)
RED_RIM = (226, 68, 64)


def canvas(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def dither(d, x0, y0, w, h, color, step=3, phase=0):
    for y in range(y0, y0 + h):
        start = x0 + ((y + phase) % step)
        for x in range(start, x0 + w, step):
            d.point((x, y), fill=color)


def outline(img, color=INK):
    """1px silhouette outline around every opaque pixel (4-neighbour)."""
    w, h = img.size
    src = img.copy()
    sp = src.load()
    px = img.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] != 0:
                continue
            if (
                (x > 0 and sp[x - 1, y][3] != 0)
                or (x + 1 < w and sp[x + 1, y][3] != 0)
                or (y > 0 and sp[x, y - 1][3] != 0)
                or (y + 1 < h and sp[x, y + 1][3] != 0)
            ):
                px[x, y] = color


def glints(img, color, points):
    px = img.load()
    for x, y in points:
        if 0 <= x < img.width and 0 <= y < img.height:
            px[x, y] = color


def bevel(d, x0, y0, x1, y1, base, light, dark):
    d.rectangle([x0, y0, x1, y1], fill=base)
    d.rectangle([x0, y0, x1, y0], fill=light)
    d.rectangle([x0, y0, x0, y1], fill=light)
    d.rectangle([x0, y1, x1, y1], fill=dark)
    d.rectangle([x1, y0, x1, y1], fill=dark)


# ---------------------------------------------------------------------------
# background: 448x32
# ---------------------------------------------------------------------------
def draw_bg():
    img = canvas(448, 32)
    d = ImageDraw.Draw(img)
    W, H = 448, 32

    # base wall, slightly lighter on the right half where the CRT lives
    d.rectangle([0, 0, W - 1, H - 1], fill=WALL_0)
    d.rectangle([0, 7, W - 1, 27], fill=(16, 24, 22))
    d.rectangle([300, 7, W - 1, 27], fill=(18, 27, 24))
    d.rectangle([0, 0, W - 1, 0], fill=(3, 5, 7))
    d.rectangle([0, 1, W - 1, 2], fill=(17, 25, 23))
    d.rectangle([0, 3, W - 1, 3], fill=(7, 10, 11))
    d.rectangle([0, 26, W - 1, 27], fill=(10, 15, 14))

    # ceiling pipe run
    d.rectangle([0, 4, 317, 5], fill=PIPE_0)
    d.rectangle([0, 4, 317, 4], fill=PIPE_2)
    for x in range(8, 318, 46):
        d.rectangle([x, 3, x + 1, 6], fill=(8, 12, 12))
        d.point((x, 4), fill=(58, 76, 68))

    # overhead ventilation duct
    d.rectangle([150, 0, 214, 6], fill=(13, 19, 19))
    d.rectangle([150, 0, 214, 0], fill=(48, 64, 57))
    d.rectangle([150, 1, 214, 5], fill=(11, 16, 16))
    for x in range(153, 213, 4):
        d.rectangle([x, 1, x, 4], fill=(22, 32, 30))
    d.rectangle([150, 5, 214, 5], fill=(16, 24, 22))
    d.rectangle([149, 6, 215, 7], fill=(6, 9, 10))

    # wall panel seams + bolts
    for x in (0, 74, 148, 222, 296, 370, 446):
        d.rectangle([x, 7, x, 27], fill=(8, 12, 12))
        d.rectangle([x + 1, 7, x + 1, 27], fill=(26, 37, 33))
    d.rectangle([0, 12, W - 1, 12], fill=(9, 14, 14))
    d.rectangle([0, 21, W - 1, 21], fill=(8, 12, 12))
    for x in (4, 70, 78, 144, 152, 218, 226, 292, 300, 366, 374, 442):
        d.point((x, 9), fill=(42, 58, 51))
        d.point((x, 24), fill=(8, 12, 12))

    # far corridor doorway: black room with a green-ahemed gap
    d.rectangle([24, 6, 84, 27], fill=(22, 32, 29))
    d.rectangle([24, 6, 84, 6], fill=(38, 53, 46))
    d.rectangle([24, 6, 24, 27], fill=(32, 45, 39))
    d.rectangle([84, 6, 84, 27], fill=(10, 15, 14))
    d.rectangle([27, 9, 81, 27], fill=(2, 4, 4))
    d.rectangle([31, 11, 77, 27], fill=(3, 6, 5))
    d.rectangle([54, 11, 54, 27], fill=(5, 9, 8))
    d.rectangle([55, 11, 55, 27], fill=(8, 14, 12))
    # door left ajar: green slit + spill
    d.rectangle([78, 10, 78, 27], fill=(9, 28, 18))
    d.rectangle([79, 11, 79, 26], fill=(38, 116, 72))
    d.rectangle([80, 13, 80, 24], fill=(16, 50, 32))
    dither(d, 74, 12, 4, 14, (12, 36, 23), 2)
    # emergency strip above the frame
    d.rectangle([33, 8, 75, 8], fill=(7, 22, 15))
    d.rectangle([36, 8, 72, 8], fill=(24, 74, 47))
    d.rectangle([45, 8, 63, 8], fill=(56, 142, 92))
    dither(d, 36, 9, 36, 3, (9, 26, 17), 2)
    # keypad plate beside the door
    d.rectangle([58, 15, 66, 18], fill=(10, 16, 15))
    d.rectangle([59, 16, 65, 16], fill=(20, 32, 28))
    d.point((64, 17), fill=(50, 150, 92))

    # specimen cabinet
    d.rectangle([90, 13, 146, 27], fill=(19, 28, 25))
    d.rectangle([90, 13, 146, 13], fill=(40, 55, 47))
    d.rectangle([90, 13, 90, 27], fill=(31, 44, 38))
    d.rectangle([146, 13, 146, 27], fill=(10, 15, 14))
    d.rectangle([93, 15, 143, 25], fill=(8, 13, 12))
    d.rectangle([93, 15, 143, 15], fill=(22, 34, 29))
    d.rectangle([93, 19, 143, 19], fill=(26, 38, 32))
    d.rectangle([93, 23, 143, 23], fill=(26, 38, 32))
    for i, x in enumerate(range(98, 126, 5)):
        d.rectangle([x, 20, x, 22], fill=(13, 33, 22))
        d.rectangle([x, 20, x, 20], fill=(48, 128, 80) if i % 3 else (150, 108, 46))
    for i, x in enumerate(range(100, 132, 8)):
        d.rectangle([x, 16, x + 1, 18], fill=(16, 24, 22))
        d.point((x, 16), fill=(44, 70, 54) if i % 2 else (86, 66, 32))
    d.rectangle([140, 17, 141, 19], fill=METAL_D)
    d.point((141, 18), fill=METAL)
    d.point((94, 16), fill=(30, 90, 56))
    d.point((144, 24), fill=(62, 32, 15))

    # dead wall monitor
    d.rectangle([168, 8, 226, 19], fill=(17, 25, 23))
    d.rectangle([168, 8, 226, 8], fill=(32, 45, 39))
    d.rectangle([168, 19, 226, 20], fill=(9, 13, 12))
    d.rectangle([171, 11, 223, 17], fill=(4, 7, 8))
    d.rectangle([172, 12, 222, 12], fill=(10, 16, 15))
    d.point((221, 18), fill=RED_2)
    d.point((222, 18), fill=(90, 20, 22))
    d.rectangle([168, 21, 226, 21], fill=(7, 11, 11))

    # vertical conduit + valve + junction box
    d.rectangle([250, 0, 252, 27], fill=(12, 18, 17))
    d.rectangle([250, 0, 250, 27], fill=(32, 45, 39))
    d.rectangle([252, 0, 252, 27], fill=(7, 10, 10))
    for y in (4, 12, 20):
        d.rectangle([248, y, 254, y], fill=(18, 27, 24))
    d.rectangle([246, 22, 256, 27], fill=(10, 15, 14))
    d.rectangle([248, 23, 254, 23], fill=(22, 34, 29))
    d.rectangle([248, 26, 254, 26], fill=(7, 11, 10))
    d.rectangle([246, 24, 246, 25], fill=(22, 34, 29))
    d.rectangle([256, 24, 256, 25], fill=(7, 11, 10))
    d.point((251, 24), fill=(36, 52, 45))

    # right wall bay (console covers 318..413, reader 400..415)
    d.rectangle([414, 0, W - 1, 31], fill=(10, 15, 14))
    d.rectangle([414, 7, W - 1, 27], fill=(21, 31, 28))
    d.rectangle([414, 7, 414, 27], fill=(9, 14, 13))
    d.rectangle([414, 7, W - 1, 7], fill=(34, 48, 42))
    d.rectangle([447, 7, 447, 27], fill=(7, 11, 10))
    # vertical pipe
    d.rectangle([416, 8, 418, 27], fill=(15, 22, 20))
    d.rectangle([416, 8, 416, 27], fill=(46, 62, 54))
    d.rectangle([418, 8, 418, 27], fill=(7, 11, 10))
    for y in (10, 18, 26):
        d.rectangle([415, y, 419, y], fill=(23, 34, 30))
    # junction box
    bevel(d, 421, 9, 429, 15, (24, 35, 31), (46, 62, 54), (10, 15, 14))
    d.point((423, 11), (68, 196, 120))
    d.point((426, 11), AMBER_1)
    d.point((423, 13), (130, 42, 38))
    d.point((426, 13), (40, 56, 49))
    # conduit to the beacon
    d.rectangle([435, 8, 436, 12], fill=(10, 15, 14))
    d.rectangle([435, 8, 435, 12], fill=(30, 43, 37))
    # alarm beacon
    d.rectangle([430, 1, 445, 2], fill=(22, 32, 28))
    d.rectangle([431, 2, 444, 3], fill=(14, 20, 18))
    d.rectangle([432, 3, 443, 7], fill=(34, 12, 13))
    d.rectangle([434, 4, 441, 6], fill=(52, 12, 14))
    d.rectangle([435, 4, 440, 5], fill=(88, 18, 21))
    d.rectangle([437, 4, 438, 4], fill=(132, 30, 31))
    d.point((436, 5), fill=(38, 10, 12))
    d.point((439, 5), fill=(38, 10, 12))
    d.rectangle([432, 8, 443, 8], fill=(16, 23, 21))
    d.point((433, 7), (56, 14, 16))
    d.point((442, 7), (56, 14, 16))
    # hazard tape on the wall base
    for i, x in enumerate(range(414, 448, 4)):
        d.rectangle([x, 27, x + 1, 27], fill=(34, 28, 12) if i % 2 == 0 else (10, 12, 9))
    # cable from ceiling + wall socket
    d.line([(426, 0), (426, 5)], fill=(6, 9, 9))
    d.rectangle([424, 4, 429, 6], fill=(16, 24, 21))
    d.rectangle([425, 5, 428, 5], fill=(34, 48, 41))

    # floor
    d.rectangle([0, 28, W - 1, 28], fill=(34, 49, 42))
    d.rectangle([0, 29, W - 1, 29], fill=(14, 20, 19))
    d.rectangle([0, 30, W - 1, 31], fill=FLOOR_0)
    for x in range(0, W, 32):
        d.rectangle([x, 29, x, 31], fill=(9, 13, 12))
        d.point((x + 16, 30), fill=(9, 13, 12))
    for x in range(0, W, 8):
        d.point((x + 3, 31), fill=(11, 16, 15))
    dither(d, 36, 29, 44, 2, (9, 22, 15), 3)
    dither(d, 320, 29, 92, 2, (8, 21, 14), 3)
    for x in (58, 74, 336, 352, 374, 392):
        d.point((x, 29), fill=(36, 72, 54))

    # wall grime streaks + ambient falloff
    for x in range(2, W, 17):
        d.point((x, 27), fill=(8, 12, 11))
        if x % 3 == 0:
            d.point((x, 26), fill=(9, 14, 13))
    dither(d, 0, 22, 300, 4, (9, 14, 13), 5)
    dither(d, 300, 8, 114, 2, (20, 30, 27), 4)

    # faint green CRT ambient on the wall right of the console
    dither(d, 414, 9, 18, 12, (24, 56, 38), 4)
    dither(d, 414, 20, 10, 6, (18, 40, 29), 4)
    return img


# ---------------------------------------------------------------------------
# survivor sprite: 4 rows x 4 frames, 24x32 cells
# ---------------------------------------------------------------------------
def draw_legs(d, stance=0):
    # far leg (behind)
    d.rectangle([7, 19, 9, 25], fill=PANTS_D)
    d.rectangle([7, 19, 7, 25], fill=(58, 66, 54))
    d.rectangle([8, 22, 9, 22], fill=(72, 82, 66))
    d.rectangle([5, 26, 9, 27], fill=BOOT)
    d.rectangle([5, 27, 9, 27], fill=(12, 14, 11))
    d.rectangle([5, 26, 9, 26], fill=BOOT_L)
    # near leg
    sx = stance
    d.rectangle([11 + sx, 19, 14 + sx, 25], fill=PANTS)
    d.rectangle([11 + sx, 19, 11 + sx, 25], fill=(61, 70, 57))
    d.rectangle([13 + sx, 19, 14 + sx, 25], fill=(40, 47, 39))
    d.rectangle([11 + sx, 22, 14 + sx, 22], fill=(74, 85, 68))
    d.rectangle([11 + sx, 26, 17 + sx, 27], fill=BOOT)
    d.rectangle([11 + sx, 27, 17 + sx, 27], fill=(12, 14, 11))
    d.rectangle([11 + sx, 26, 17 + sx, 26], fill=BOOT_L)
    d.rectangle([13 + sx, 27, 13 + sx, 27], fill=METAL_D)
    d.point((16 + sx, 26), fill=(76, 82, 62))


def draw_torso(d, dx=0, dy=0):
    x, y = 6 + dx, 9 + dy
    # backpack
    d.rectangle([2 + dx, 9 + dy, 5 + dx, 16 + dy], fill=(34, 42, 33))
    d.rectangle([2 + dx, 9 + dy, 3 + dx, 16 + dy], fill=(53, 65, 48))
    d.rectangle([2 + dx, 9 + dy, 5 + dx, 9 + dy], fill=(77, 92, 67))
    d.rectangle([2 + dx, 12 + dy, 5 + dx, 12 + dy], fill=(24, 30, 23))
    d.rectangle([4 + dx, 15 + dy, 5 + dx, 16 + dy], fill=(24, 30, 23))
    d.point((2 + dx, 14 + dy), fill=(68, 84, 60))
    # shoulder shelf
    d.rectangle([5 + dx, 9 + dy, 16 + dx, 10 + dy], fill=JACKET)
    d.rectangle([5 + dx, 9 + dy, 16 + dx, 9 + dy], fill=JACKET_L)
    # torso
    d.rectangle([x, 10 + dy, x + 9, 18 + dy], fill=JACKET)
    # vest
    d.rectangle([x + 2, 11 + dy, x + 8, 16 + dy], fill=VEST)
    d.rectangle([x + 2, 11 + dy, x + 8, 11 + dy], fill=VEST_L)
    d.rectangle([x + 2, 16 + dy, x + 8, 16 + dy], fill=(30, 35, 29))
    # jacket sides
    d.rectangle([x, 10 + dy, x + 1, 18 + dy], fill=JACKET_D)
    d.rectangle([x + 9, 10 + dy, x + 9, 18 + dy], fill=JACKET_L)
    # harness strap
    for i in range(6):
        d.point((x + 2 + i, 11 + dy + i), fill=(25, 30, 24))
    # chest pouches
    d.rectangle([x + 4, 13 + dy, x + 6, 14 + dy], fill=(53, 61, 49))
    d.rectangle([x + 4, 13 + dy, x + 6, 13 + dy], fill=(79, 92, 71))
    d.rectangle([x + 3, 15 + dy, x + 5, 16 + dy], fill=(45, 52, 42))
    d.point((x + 5, 14 + dy), fill=METAL_D)
    # belt
    d.rectangle([x, 17 + dy, x + 9, 18 + dy], fill=(27, 32, 26))
    d.rectangle([x + 4, 17 + dy, x + 5, 17 + dy], fill=METAL)
    d.point((x + 5, 18 + dy), fill=METAL_D)
    # collar
    d.rectangle([x + 3, 9 + dy, x + 7, 9 + dy], fill=JACKET_D)
    # machete sheath behind the hip
    d.line([(x - 3, 18 + dy), (x - 4, 13 + dy)], fill=(20, 24, 20))
    d.point((x - 5, 12 + dy), fill=(62, 72, 60))
    d.point((x - 4, 12 + dy), fill=(35, 42, 33))
    # shoulder lamp (right shoulder)
    d.rectangle([16 + dx, 9 + dy, 17 + dx, 10 + dy], fill=METAL_D)
    d.rectangle([16 + dx, 9 + dy, 17 + dx, 9 + dy], fill=METAL)
    d.point((17 + dx, 9 + dy), fill=AMBER_2)
    d.point((18 + dx, 9 + dy), fill=(255, 240, 170))


def draw_head(d, dx=0, dy=0, look=0, lamp=True, alarmed=False):
    hx, hy = 10 + dx + look, 2 + dy
    # neck
    d.rectangle([13 + dx, 8 + dy, 14 + dx, 9 + dy], fill=SKIN_D)
    # skull base (skin)
    d.rectangle([hx, hy, hx + 5, hy + 6], fill=SKIN)
    # hair: top + back
    d.rectangle([hx, hy, hx + 4, hy + 1], fill=HAIR)
    d.rectangle([hx, hy, hx + 1, hy + 6], fill=HAIR)
    d.rectangle([hx, hy + 2, hx, hy + 4], fill=HAIR_L)
    # shadowed cheek side + jaw
    d.rectangle([hx + 2, hy + 2, hx + 2, hy + 6], fill=SKIN_D)
    d.rectangle([hx + 2, hy + 6, hx + 5, hy + 6], fill=SKIN_D)
    # forehead highlight
    d.rectangle([hx + 5, hy + 2, hx + 5, hy + 3], fill=SKIN_L)
    # brow + eye
    d.rectangle([hx + 3, hy + 3, hx + 4, hy + 3], fill=HAIR)
    if alarmed:
        d.point((hx + 4, hy + 4), fill=(244, 236, 212))
        d.rectangle([hx + 4, hy + 6, hx + 5, hy + 6], fill=(26, 13, 11))
    else:
        d.point((hx + 4, hy + 4), fill=(22, 17, 13))
        d.point((hx + 4, hy + 5), fill=SKIN_D)
    # nose
    d.point((hx + 6, hy + 4), fill=SKIN)
    d.point((hx + 6, hy + 5), fill=SKIN_D)
    # headlamp: strap + metal housing + lens
    d.rectangle([hx, hy + 1, hx + 2, hy + 1], fill=(30, 26, 19))
    d.rectangle([hx + 3, hy, hx + 4, hy + 1], fill=(96, 84, 62))
    d.rectangle([hx + 4, hy, hx + 5, hy], fill=AMBER_2 if lamp else (62, 54, 35))
    if lamp:
        d.point((hx + 5, hy), fill=(255, 242, 186))
        d.point((hx + 6, hy), fill=(206, 164, 94))
    # earpiece
    d.rectangle([hx - 1, hy + 3, hx - 1, hy + 4], fill=METAL_D)
    d.point((hx - 1, hy + 4), fill=GREEN_3)


def arm_idle(d, dx=0, dy=0, f=0):
    # near arm hangs, separated from the torso by a 1px seam
    ax, ay = 17 + dx, 11 + dy
    if f == 3:
        ax += 1
    d.rectangle([ax, ay, ax + 1, ay + 4], fill=JACKET)
    d.rectangle([ax + 1, ay, ax + 1, ay + 4], fill=JACKET_L)
    d.rectangle([ax, ay + 5, ax + 1, ay + 5], fill=JACKET_D)
    d.rectangle([ax, ay + 6, ax + 1, ay + 7], fill=SKIN)
    d.point((ax, ay + 7), fill=SKIN_D)
    d.point((ax + 1, ay + 6), fill=SKIN_L)


def arm_action(d, dx=0, dy=0, f=0):
    targets = [(20, 12), (20, 14), (19, 11), (20, 13)]
    hx, hy = targets[f]
    # near arm: deltoid -> upper arm -> forearm -> hand
    d.rectangle([16 + dx, 10 + dy, 17 + dx, 11 + dy], fill=JACKET_L)
    d.rectangle([17 + dx, 11 + dy, 18 + dx, 12 + dy], fill=JACKET)
    if hy >= 12:
        d.rectangle([18 + dx, hy + dy, hx - 1 + dx, hy + 1 + dy], fill=JACKET_D)
    else:
        d.rectangle([18 + dx, 11 + dy, hx - 1 + dx, 12 + dy], fill=JACKET_D)
    d.rectangle([hx + dx, hy + dy, hx + 1 + dx, hy + 1 + dy], fill=SKIN)
    d.point((hx + 1 + dx, hy + dy), fill=SKIN_L)
    d.point((hx + dx, hy + 1 + dy), fill=SKIN_D)
    # far hand braced on the hip
    d.rectangle([5 + dx, 17 + dy, 5 + dx, 17 + dy], fill=SKIN_D)


def arm_success(d, dx=0, dy=0, f=0):
    if f == 0:
        # arm swinging up and out
        d.rectangle([17 + dx, 11 + dy, 18 + dx, 14 + dy], fill=JACKET)
        d.rectangle([18 + dx, 10 + dy, 19 + dx, 11 + dy], fill=JACKET)
        d.rectangle([19 + dx, 10 + dy, 20 + dx, 11 + dy], fill=SKIN)
        d.point((20 + dx, 10 + dy), fill=SKIN_L)
    elif f in (1, 2):
        # arm raised to the side, thumbs up: fist at face height, clear of the head
        d.rectangle([17 + dx, 10 + dy, 18 + dx, 14 + dy], fill=JACKET)
        d.rectangle([18 + dx, 9 + dy, 19 + dx, 9 + dy], fill=JACKET)
        d.rectangle([19 + dx, 8 + dy, 20 + dx, 8 + dy], fill=JACKET_D)
        d.rectangle([20 + dx, 7 + dy, 21 + dx, 7 + dy], fill=JACKET_D)
        d.rectangle([21 + dx, 5 + dy, 22 + dx, 7 + dy], fill=SKIN)
        d.rectangle([22 + dx, 4 + dy, 22 + dx, 4 + dy], fill=SKIN_L)
        d.point((21 + dx, 7 + dy), fill=SKIN_D)
        d.point((22 + dx, 7 + dy), fill=SKIN_D)
    else:
        # lowering, hand near the belt
        d.rectangle([17 + dx, 11 + dy, 18 + dx, 14 + dy], fill=JACKET)
        d.rectangle([18 + dx, 10 + dy, 19 + dx, 11 + dy], fill=JACKET)
        d.rectangle([19 + dx, 11 + dy, 20 + dx, 12 + dy], fill=SKIN)
        d.point((20 + dx, 12 + dy), fill=SKIN_D)


def arm_error(d, dx=0, dy=0, f=0):
    if f == 0:
        # hand up in front of the face
        d.rectangle([16 + dx, 10 + dy, 17 + dx, 11 + dy], fill=JACKET_L)
        d.rectangle([17 + dx, 9 + dy, 18 + dx, 10 + dy], fill=JACKET)
        d.rectangle([18 + dx, 7 + dy, 19 + dx, 8 + dy], fill=SKIN)
        d.point((19 + dx, 7 + dy), fill=SKIN_L)
    elif f == 1:
        # arm flung toward the alarm
        d.rectangle([16 + dx, 10 + dy, 17 + dx, 10 + dy], fill=JACKET_L)
        d.rectangle([17 + dx, 9 + dy, 18 + dx, 9 + dy], fill=JACKET)
        d.rectangle([19 + dx, 8 + dy, 20 + dx, 9 + dy], fill=SKIN)
        d.point((21 + dx, 8 + dy), fill=SKIN_D)
    elif f == 2:
        # both hands up, ducking
        d.rectangle([16 + dx, 10 + dy, 17 + dx, 10 + dy], fill=JACKET)
        d.rectangle([17 + dx, 8 + dy, 18 + dx, 9 + dy], fill=SKIN)
        d.rectangle([5 + dx, 11 + dy, 5 + dx, 13 + dy], fill=JACKET_D)
    else:
        # dropping toward the holster
        d.rectangle([17 + dx, 11 + dy, 18 + dx, 13 + dy], fill=JACKET)
        d.rectangle([18 + dx, 14 + dy, 19 + dx, 15 + dy], fill=SKIN)
        d.point((19 + dx, 15 + dy), fill=SKIN_D)


def build_char():
    sheet = canvas(96, 128)
    for r, kind in enumerate(("idle", "action", "success", "error")):
        for f in range(4):
            img = canvas(24, 32)
            d = ImageDraw.Draw(img)
            if kind == "idle":
                ty = 1 if f == 1 else 0
                look = 1 if f in (2, 3) else 0
                draw_legs(d)
                draw_torso(d, 0, ty)
                draw_head(d, 0, ty, look=look, lamp=True)
                arm_idle(d, 0, ty, f)
                glints(
                    img,
                    GREEN_RIM,
                    [(18 + (1 if f == 3 else 0), 11 + ty), (18, 13 + ty), (17, 26), (16, 9 + ty)],
                )
            elif kind == "action":
                stance = 1 if f in (1, 3) else 0
                draw_legs(d, stance)
                draw_torso(d, 1, 0)
                draw_head(d, 1, 0, look=1, lamp=True)
                arm_action(d, 1, 0, f)
                hx, hy = [(20, 12), (20, 14), (19, 11), (20, 13)][f]
                glints(img, (96, 190, 138), [(hx + 2, hy), (hx + 2, hy + 1)])
                glints(img, (120, 200, 150), [(16, 9)])
            elif kind == "success":
                draw_legs(d)
                draw_torso(d)
                draw_head(d, 0, 0, look=0, lamp=True)
                arm_success(d, 0, 0, f)
                if f in (1, 2):
                    glints(img, GREEN_RIM_HI, [(22, 5), (22, 6)])
                elif f == 0:
                    glints(img, GREEN_RIM_HI, [(20, 9)])
                else:
                    glints(img, GREEN_RIM_HI, [(20, 12)])
                glints(img, (60, 150, 100), [(16, 9)])
            else:
                tx = -1
                look = 1
                stance = 2 if f in (1, 3) else 0
                draw_legs(d, stance)
                draw_torso(d, tx, 0)
                draw_head(d, tx, 0, look=look, lamp=False, alarmed=True)
                arm_error(d, tx, 0, f)
                reds = {
                    0: [(18, 7), (15, 9)],
                    1: [(20, 8), (15, 9)],
                    2: [(17, 8), (15, 9)],
                    3: [(18, 14), (15, 9)],
                }
                glints(img, RED_RIM, reds[f])
            outline(img, INK)
            sheet.alpha_composite(img, (f * 24, r * 32))
    return sheet


# ---------------------------------------------------------------------------
# CRT console: 96x28, placed at (318, 4) -> screen at (325, 10) 55x12
# ---------------------------------------------------------------------------
def build_station():
    img = canvas(96, 28)
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, 95, 27], fill=INK)
    d.rectangle([1, 1, 94, 26], fill=(19, 27, 25))
    d.rectangle([2, 2, 93, 3], fill=(31, 43, 38))
    d.rectangle([2, 4, 93, 4], fill=(14, 20, 19))
    d.rectangle([1, 5, 2, 24], fill=(12, 18, 17))
    d.rectangle([93, 5, 94, 24], fill=(12, 18, 17))
    d.rectangle([2, 25, 93, 26], fill=(11, 16, 15))

    # CRT bezel + glass
    d.rectangle([3, 2, 66, 22], fill=(24, 33, 30))
    d.rectangle([3, 2, 66, 2], fill=(40, 53, 47))
    d.rectangle([3, 3, 66, 3], fill=(16, 23, 21))
    d.rectangle([4, 4, 65, 21], fill=(8, 12, 12))
    d.rectangle([5, 4, 5, 21], fill=(34, 47, 41))
    d.rectangle([6, 5, 62, 18], fill=(10, 16, 14))
    d.rectangle([7, 6, 61, 17], fill=(4, 17, 9))
    d.rectangle([8, 6, 60, 6], fill=(9, 33, 19))
    d.rectangle([8, 17, 60, 17], fill=(3, 11, 6))
    for y in range(8, 17, 2):
        d.rectangle([8, y, 60, y], fill=(6, 24, 13))
    d.rectangle([9, 8, 20, 8], fill=(22, 74, 44))
    d.rectangle([22, 8, 27, 8], fill=(13, 42, 26))
    for i, x in enumerate(range(10, 58, 2)):
        h = 1 + (i * 7) % 4
        d.rectangle([x, 13 - h // 2, x, 13 + h // 2], fill=(10, 42, 25))
    d.rectangle([9, 16, 14, 16], fill=(30, 96, 56))
    d.rectangle([15, 16, 22, 16], fill=(12, 38, 23))
    d.point((9, 7), fill=(60, 130, 86))
    d.point((10, 7), fill=(28, 72, 48))

    # control strip
    d.rectangle([3, 23, 66, 24], fill=(11, 16, 15))
    d.rectangle([3, 23, 66, 23], fill=(22, 31, 28))
    for kx in range(6, 23, 3):
        d.rectangle([kx, 24, kx + 1, 24], fill=(34, 45, 39))
    d.rectangle([6, 25, 22, 25], fill=(9, 13, 12))
    for i in range(2):
        d.rectangle([6 + i * 8, 25, 12 + i * 8, 26], fill=(17, 24, 21))
    for i, c in enumerate(((36, 130, 78), (120, 92, 34), (120, 34, 32))):
        d.rectangle([27 + i * 3, 24, 27 + i * 3, 25], fill=c)
    d.rectangle([38, 23, 54, 25], fill=(9, 13, 12))
    d.rectangle([39, 23, 53, 23], fill=(18, 26, 23))
    d.rectangle([40, 24, 46, 24], fill=(34, 48, 42))
    d.rectangle([48, 24, 52, 24], fill=(24, 34, 30))
    for y in range(23, 26, 2):
        d.rectangle([57, y, 64, y], fill=(7, 11, 10))
        d.rectangle([57, y + 1, 64, y + 1], fill=(27, 36, 32))

    # right service column
    d.rectangle([67, 2, 67, 26], fill=INK)
    d.rectangle([68, 3, 92, 25], fill=(14, 20, 19))
    d.rectangle([68, 3, 92, 3], fill=(26, 36, 32))
    d.rectangle([70, 4, 88, 8], fill=(9, 14, 13))
    d.rectangle([70, 4, 88, 4], fill=(31, 43, 38))
    d.rectangle([72, 6, 86, 7], fill=(3, 5, 5))
    d.rectangle([74, 6, 82, 7], fill=(30, 92, 56))
    d.rectangle([74, 6, 82, 6], fill=(78, 206, 130))
    d.rectangle([70, 10, 90, 18], fill=(8, 12, 11))
    d.rectangle([71, 11, 89, 17], fill=(4, 14, 8))
    for y in range(12, 17, 2):
        d.rectangle([73, y, 86, y], fill=(14, 44, 26))
    d.rectangle([73, 12, 78, 12], fill=(30, 88, 52))
    d.point((88, 16), fill=(30, 100, 60))
    for y in range(20, 26, 2):
        d.rectangle([70, y, 90, y], fill=(8, 11, 10))
        d.rectangle([70, y + 1, 90, y + 1], fill=(24, 32, 29))
    d.rectangle([86, 3, 93, 8], fill=(16, 22, 20))
    d.rectangle([87, 4, 92, 4], fill=(44, 56, 50))
    d.rectangle([88, 5, 91, 6], fill=(96, 20, 22))
    d.rectangle([89, 5, 90, 5], fill=(214, 62, 58))
    d.rectangle([88, 7, 91, 7], fill=(12, 18, 16))

    # hazard strip
    for i, x in enumerate(range(4, 24, 4)):
        d.rectangle([x, 26, min(x + 1, 23), 27], fill=(36, 30, 13) if i % 2 == 0 else (10, 13, 9))
    d.point((26, 26), fill=(31, 42, 37))
    d.point((30, 27), fill=(9, 13, 12))
    d.line([(90, 27), (94, 27)], fill=(9, 13, 12))
    d.line([(91, 26), (94, 26)], fill=(6, 9, 9))
    for (sx, sy) in ((2, 2), (93, 2), (2, 25), (93, 25)):
        d.point((sx, sy), fill=(42, 54, 48))
    # panel seam under the glass
    d.rectangle([4, 22, 65, 22], fill=(15, 22, 20))
    return img


# ---------------------------------------------------------------------------
# key-card pedestal: 16x16, placed at (400, 16)
# ---------------------------------------------------------------------------
def build_prop():
    img = canvas(16, 16)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 12, 13, 13], fill=(27, 36, 32))
    d.rectangle([2, 12, 13, 12], fill=(44, 56, 50))
    d.rectangle([2, 14, 13, 14], fill=(9, 13, 12))
    d.rectangle([3, 14, 4, 15], fill=(13, 18, 16))
    d.rectangle([11, 14, 12, 15], fill=(13, 18, 16))
    d.rectangle([4, 7, 11, 12], fill=(20, 28, 25))
    d.rectangle([4, 7, 5, 12], fill=(32, 43, 38))
    d.rectangle([10, 7, 11, 12], fill=(15, 21, 19))
    d.rectangle([5, 8, 10, 8], fill=(6, 9, 8))
    d.rectangle([5, 8, 10, 8], fill=(11, 28, 18))
    d.rectangle([5, 3, 10, 7], fill=(32, 98, 59))
    d.rectangle([5, 3, 10, 3], fill=(72, 172, 112))
    d.rectangle([6, 4, 9, 4], fill=(20, 60, 38))
    d.rectangle([6, 5, 6, 6], fill=(9, 28, 17))
    d.point((9, 4), fill=(150, 255, 190))
    d.point((9, 6), fill=(12, 40, 24))
    for ky in range(9, 12, 2):
        for kx in range(5, 10, 2):
            d.point((kx, ky), fill=(46, 58, 52))
    d.point((10, 9), fill=GREEN_4)
    d.rectangle([12, 9, 12, 11], fill=(40, 50, 46))
    d.point((12, 10), fill=(90, 110, 96))
    d.line([(13, 13), (14, 15)], fill=(8, 12, 11))
    outline(img, INK)
    return img


# ---------------------------------------------------------------------------
# preview sheet (dev aid, not part of the theme payload)
# ---------------------------------------------------------------------------
def build_preview(bg, sheet, station, prop, path):
    zoom_bg, zoom_sheet, zoom_st, zoom_prop = 4, 6, 4, 8
    pad = 16
    w = max(448 * zoom_bg, 96 * zoom_sheet + 96 * zoom_st + pad) + pad * 2
    h = 32 * zoom_bg + 128 * zoom_sheet + 28 * zoom_st + 16 * zoom_prop + pad * 5
    out = Image.new("RGBA", (w, h), (12, 16, 18, 255))
    out.alpha_composite(bg.resize((448 * zoom_bg, 32 * zoom_bg), Image.NEAREST), (pad, pad))
    y = pad * 2 + 32 * zoom_bg
    out.alpha_composite(
        sheet.resize((96 * zoom_sheet, 128 * zoom_sheet), Image.NEAREST), (pad, y)
    )
    out.alpha_composite(
        station.resize((96 * zoom_st, 28 * zoom_st), Image.NEAREST),
        (pad * 2 + 96 * zoom_sheet, y),
    )
    out.alpha_composite(
        prop.resize((16 * zoom_prop, 16 * zoom_prop), Image.NEAREST),
        (pad * 2 + 96 * zoom_sheet, y + 28 * zoom_st + pad),
    )
    out.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", default="", help="write a zoomed contact sheet here")
    args = ap.parse_args()

    os.makedirs(ASSETS, exist_ok=True)

    bg = draw_bg()
    sheet = build_char()
    station = build_station()
    prop = build_prop()

    bg.save(os.path.join(ASSETS, "bg.png"), optimize=True)
    sheet.save(os.path.join(ASSETS, "char.png"), optimize=True)
    station.save(os.path.join(ASSETS, "station.png"), optimize=True)
    prop.save(os.path.join(ASSETS, "prop.png"), optimize=True)

    for name in ("bg.png", "char.png", "station.png", "prop.png"):
        p = os.path.join(ASSETS, name)
        im = Image.open(p)
        print(f"{name:12s} {im.width}x{im.height}  {os.path.getsize(p) / 1024:.1f} KB")

    if args.preview:
        build_preview(bg, sheet, station, prop, args.preview)
        print("preview ->", args.preview)


if __name__ == "__main__":
    main()
