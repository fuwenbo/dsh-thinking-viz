#!/usr/bin/env python3
"""Generate the original pixel art for PIXEL-07 / pixel-avengers.

Everything is drawn procedurally with Pillow on the logical pixel grid:

  assets/bg.png    448x32   future command centre (screen bank, desk, core)
  assets/char.png   96x128  4x4 sprite sheet, 24x32 cells
  assets/prop.png    16x16  floor-standing holographic mission terminal

The art is original: no Marvel characters, armour, logos, film stills or UI
are copied. Run from the repo root:

  python3 themes/pixel-avengers/make_assets.py

Then re-embed the PNGs:

  node tools/embed-art.mjs pixel-avengers
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
SHOTS = os.path.join(HERE, "shots")

# ---------------------------------------------------------------- palette ---
T = (0, 0, 0, 0)
K = (2, 5, 10, 255)        # outline / deepest shadow
INK = (4, 9, 16, 255)
D0 = (9, 19, 32, 255)      # armour shadow
D1 = (18, 36, 55, 255)     # dark armour
M1 = (40, 70, 98, 255)     # mid armour
M2 = (62, 100, 134, 255)   # light armour
L1 = (96, 142, 178, 255)   # rim light
L2 = (156, 198, 226, 255)  # highlight
CY = (46, 190, 255, 255)   # energy blue
CY2 = (135, 231, 255, 255)
CY3 = (220, 249, 255, 255)
RD = (255, 58, 70, 255)    # alert red
RD2 = (255, 158, 128, 255)
AMB = (255, 178, 72, 255)
CAP = (24, 46, 68, 255)    # cape
CAP2 = (38, 72, 100, 255)
CAP3 = (64, 108, 140, 255)
GLASS = (6, 18, 30, 255)
PANEL = (10, 24, 38, 255)
STEEL = (26, 44, 63, 255)
STEEL_D = (15, 28, 42, 255)
STEEL_L = (49, 75, 100, 255)
STEEL_H = (91, 126, 158, 255)
WALL = (7, 16, 28, 255)
WALL_D = (5, 11, 20, 255)
FLOOR = (8, 18, 30, 255)


# ---------------------------------------------------------------- helpers ---
def px(d: ImageDraw.ImageDraw, x: int, y: int, c) -> None:
    d.point((x, y), fill=c)


def rect(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, c) -> None:
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)


def frame(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, c) -> None:
    d.rectangle((x, y, x + w - 1, y + h - 1), outline=c, width=1)


def hline(d, x0, x1, y, c) -> None:
    d.line((x0, y, x1, y), fill=c)


def vline(d, x, y0, y1, c) -> None:
    d.line((x, y0, x, y1), fill=c)


def poly(d, points, fill, outline=None) -> None:
    if outline is None:
        d.polygon(points, fill=fill)
    else:
        d.polygon(points, fill=fill, outline=outline)


def save(im: Image.Image, name: str) -> None:
    os.makedirs(ASSETS, exist_ok=True)
    im.save(os.path.join(ASSETS, name), "PNG", optimize=True)


def preview(im: Image.Image, name: str, scale: int) -> None:
    os.makedirs(SHOTS, exist_ok=True)
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(
        os.path.join(SHOTS, name), "PNG", optimize=True
    )


# =============================================================== background ==
def draw_ceiling(d: ImageDraw.ImageDraw) -> None:
    rect(d, 0, 0, 448, 1, (2, 5, 10, 255))
    rect(d, 0, 1, 448, 2, (13, 24, 37, 255))
    rect(d, 0, 3, 448, 1, (7, 14, 24, 255))
    for x in range(0, 448, 32):
        rect(d, x, 1, 1, 3, (5, 11, 20, 255))
        rect(d, x + 1, 1, 3, 1, (24, 41, 60, 255))
        px(d, x + 4, 2, (52, 80, 106, 255))
    for x in range(14, 448, 96):
        rect(d, x, 1, 4, 1, (8, 30, 44, 255))
        px(d, x + 1, 2, (30, 90, 116, 255))
    # thin light strip over the stage
    hline(d, 300, 447, 3, (14, 34, 50, 255))


def draw_wall(d: ImageDraw.ImageDraw) -> None:
    # wall base: slight vertical gradient, darker near the ceiling
    for y in range(4, 27):
        if y < 8:
            c = (6, 13, 23, 255)
        elif y < 18:
            c = WALL
        else:
            c = (6, 14, 25, 255)
        hline(d, 0, 297, y, c)
    hline(d, 0, 297, 26, (11, 23, 37, 255))
    # vertical panel seams
    for x in (19, 57, 95, 133, 171, 209, 247, 285):
        vline(d, x, 4, 26, (11, 22, 35, 255))
        vline(d, x + 1, 4, 26, (14, 27, 42, 255))
    hline(d, 0, 297, 18, (10, 21, 34, 255))
    # service pipe run above the consoles
    hline(d, 4, 292, 19, (16, 30, 45, 255))
    hline(d, 4, 292, 20, (7, 15, 25, 255))
    for x in range(8, 292, 32):
        rect(d, x, 18, 2, 3, (20, 36, 52, 255))
        px(d, x, 18, (38, 62, 86, 255))


def draw_viewport(d: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 22, 6, 88, 18
    rect(d, x0, y0, x1 - x0 + 1, y1 - y0 + 1, (34, 56, 78, 255))
    rect(d, x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, (4, 10, 18, 255))
    rect(d, x0 + 2, y0 + 2, x1 - x0 - 2, y1 - y0 - 2, (2, 6, 12, 255))
    # stars
    for sx, sy, c in (
        (30, 10, (58, 92, 118, 255)), (39, 8, (36, 62, 84, 255)),
        (47, 14, (78, 116, 144, 255)), (58, 9, (40, 66, 90, 255)),
        (66, 13, (60, 96, 122, 255)), (78, 8, (34, 58, 78, 255)),
        (74, 16, (52, 86, 110, 255)), (52, 16, (30, 52, 72, 255)),
    ):
        px(d, sx, sy, c)
    # planet limb behind the glass
    cx, cy, r = 46, 53, 35
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            dist = math.hypot(x - cx, y - cy)
            if dist <= r:
                rect(d, x, y, 1, 1, (9, 25, 39, 255))
                if r - 1.6 < dist <= r:
                    rect(d, x, y, 1, 1, (38, 94, 122, 255))
    # mullions
    for mx in (43, 65):
        vline(d, mx, y0 + 2, y1 - 2, (23, 40, 57, 255))
    px(d, 25, 7, (70, 106, 132, 255))
    px(d, 86, 17, (70, 106, 132, 255))


def draw_holo_board(d: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 94, 7, 140, 18
    rect(d, x0, y0, x1 - x0 + 1, y1 - y0 + 1, (28, 47, 66, 255))
    rect(d, x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, GLASS)
    for gx in range(x0 + 4, x1 - 1, 7):
        vline(d, gx, y0 + 2, y1 - 2, (9, 28, 42, 255))
    for gy in (10, 13, 16):
        hline(d, x0 + 2, x1 - 2, gy, (9, 26, 39, 255))
    rect(d, 98, 9, 22, 2, (19, 70, 94, 255))
    rect(d, 98, 9, 9, 1, (43, 122, 152, 255))
    rect(d, 98, 12, 15, 2, (14, 48, 66, 255))
    rect(d, 115, 12, 13, 2, (23, 82, 106, 255))
    rect(d, 102, 15, 27, 1, (12, 42, 58, 255))
    px(d, 134, 9, CY)
    px(d, 136, 9, (18, 74, 94, 255))
    px(d, 129, 15, AMB)
    px(d, 96, 8, (44, 76, 100, 255))


def draw_wave_board(d: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 148, 8, 192, 18
    rect(d, x0, y0, x1 - x0 + 1, y1 - y0 + 1, (26, 44, 62, 255))
    rect(d, x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, (5, 13, 22, 255))
    mid = 13
    for x in range(x0 + 3, x1 - 2):
        y = mid + int(round(math.sin((x - x0) / 3.4) * 2.4))
        px(d, x, y, (29, 100, 126, 255))
        if x % 5 == 0:
            px(d, x, mid, (11, 36, 50, 255))
    hline(d, x0 + 2, x1 - 2, mid, (10, 30, 43, 255))
    px(d, x1 - 3, y0 + 2, RD)
    px(d, x0 + 2, y0 + 2, (63, 100, 128, 255))


def draw_door(d: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 198, 6, 238, 26
    rect(d, x0, y0, x1 - x0 + 1, y1 - y0 + 1, (24, 41, 59, 255))
    rect(d, x0 + 2, y0 + 2, x1 - x0 - 3, y1 - y0 - 3, (6, 13, 23, 255))
    vline(d, x0 + 2, y0 + 2, y1 - 1, (36, 59, 82, 255))
    vline(d, (x0 + x1) // 2, y0 + 2, y1 - 1, (12, 24, 37, 255))
    vline(d, x1 - 2, y0 + 2, y1 - 1, (16, 30, 45, 255))
    # door status keypad
    rect(d, 222, 12, 6, 5, (14, 27, 41, 255))
    px(d, 224, 13, AMB)
    px(d, 226, 13, (90, 60, 20, 255))
    px(d, 224, 15, (35, 110, 70, 255))
    px(d, 226, 15, (35, 110, 70, 255))
    # light slit at the floor
    hline(d, x0 + 4, x1 - 4, y1 - 2, (28, 62, 84, 255))


def draw_racks(d: ImageDraw.ImageDraw) -> None:
    for rx in (242, 258):
        rect(d, rx, 12, 14, 15, (17, 31, 46, 255))
        rect(d, rx + 1, 13, 12, 13, (7, 16, 26, 255))
        rect(d, rx, 12, 14, 1, (37, 58, 80, 255))
        for y in range(15, 25, 3):
            hline(d, rx + 2, rx + 11, y, (10, 23, 36, 255))
            px(d, rx + 2, y, (20, 44, 60, 255))
    for lx, ly, c in ((245, 14, CY), (248, 17, (18, 80, 96, 255)),
                      (261, 15, AMB), (265, 20, RD), (245, 21, (26, 96, 118, 255)),
                      (264, 17, (35, 108, 76, 255))):
        px(d, lx, ly, c)


def draw_arch(d: ImageDraw.ImageDraw) -> None:
    # corridor arch framing the command stage
    rect(d, 270, 3, 5, 24, (20, 36, 53, 255))
    rect(d, 291, 3, 6, 25, (20, 36, 53, 255))
    vline(d, 270, 3, 26, (42, 67, 91, 255))
    vline(d, 291, 3, 27, (48, 76, 102, 255))
    vline(d, 296, 3, 27, (10, 22, 34, 255))
    rect(d, 275, 3, 16, 2, (16, 30, 45, 255))
    poly(d, [(270, 7), (277, 3), (283, 3), (272, 12)], (15, 29, 43, 255))
    poly(d, [(296, 7), (289, 3), (283, 3), (294, 12)], (15, 29, 43, 255))
    # cyan guide strip on the stage side
    rect(d, 293, 8, 1, 15, (19, 76, 96, 255))
    px(d, 293, 7, (42, 142, 170, 255))
    px(d, 293, 24, (42, 142, 170, 255))


def draw_console_low(d: ImageDraw.ImageDraw, x: int, y: int, w: int, hue=0) -> None:
    """A low crew console drawn in one-point perspective."""
    top = y
    rect(d, x, top + 3, w, 7, (13, 26, 40, 255))
    poly(d, [(x, top + 4), (x + 4, top), (x + w - 5, top),
             (x + w - 1, top + 4)], (27, 45, 63, 255))
    hline(d, x + 4, x + w - 5, top, (48, 74, 98, 255))
    hline(d, x + 3, x + w - 4, top + 1, (36, 58, 79, 255))
    for sx in range(x + 6, x + w - 8, 13):
        rect(d, sx, top + 2, 7, 2, (8, 17, 27, 255))
        hline(d, sx, sx + 5, top + 2, (21, 90, 118, 255) if hue == 0 else (110, 78, 30, 255))
    # front face
    rect(d, x + 1, top + 5, w - 2, 4, (16, 30, 45, 255))
    for fx in range(x + 5, x + w - 5, 9):
        vline(d, fx, top + 5, top + 8, (11, 23, 36, 255))
    hline(d, x + 2, x + w - 3, top + 9, (8, 17, 27, 255))
    rect(d, x + 3, top + 9, w - 6, 1, (17, 66, 84, 255))
    # floor shade
    rect(d, x + 2, top + 10, w - 4, 1, (5, 12, 20, 255))


def draw_chair_desk(d: ImageDraw.ImageDraw) -> None:
    # empty operator chair and a small desk
    rect(d, 148, 16, 6, 9, (12, 25, 39, 255))
    rect(d, 149, 16, 4, 6, (18, 34, 50, 255))
    rect(d, 147, 24, 8, 2, (9, 19, 30, 255))
    rect(d, 150, 26, 2, 2, (13, 25, 38, 255))
    rect(d, 160, 21, 30, 7, (15, 28, 42, 255))
    poly(d, [(160, 22), (163, 20), (186, 20), (189, 22)], (28, 47, 65, 255))
    rect(d, 166, 21, 9, 1, (22, 94, 120, 255))
    rect(d, 178, 21, 5, 1, (32, 120, 150, 255))
    px(d, 168, 23, CY)
    px(d, 182, 23, AMB)
    hline(d, 162, 187, 27, (8, 17, 27, 255))


def draw_floor_and_stage(d: ImageDraw.ImageDraw) -> None:
    # floor band
    for y in range(26, 32):
        hline(d, 0, 447, y, FLOOR if y > 27 else (9, 20, 33, 255))
    hline(d, 0, 447, 26, (15, 30, 45, 255))
    # one-point perspective grid, vanishing at the stage edge
    vx, vy = 300, 26
    for bx in range(-160, 640, 80):
        # only draw below the horizon; clip to the canvas naturally
        for step in range(0, 7):
            t = step / 7
            x = int(round(vx + (bx - vx) * (0.18 + t * 0.82)))
            y = int(round(vy + (31 - vy) * (0.18 + t * 0.82)))
            if 27 <= y <= 31:
                px(d, x, y, (11, 24, 37, 255))
    for y in (29, 31):
        hline(d, 0, 447, y, (10, 21, 33, 255))
    # stage platform
    hline(d, 298, 447, 27, (22, 48, 64, 255))
    hline(d, 298, 447, 28, (16, 57, 72, 255))
    rect(d, 298, 29, 150, 3, (7, 15, 24, 255))
    hline(d, 300, 445, 29, (10, 31, 42, 255))
    # reflections under the working consoles
    hline(d, 36, 74, 28, (12, 43, 55, 255))
    hline(d, 102, 130, 29, (10, 36, 47, 255))
    hline(d, 164, 184, 28, (12, 40, 52, 255))


def draw_screen(d: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 300, 1, 416, 16
    # outer frame
    rect(d, x0, y0, x1 - x0 + 1, y1 - y0 + 1, (25, 42, 60, 255))
    hline(d, x0, x1, y0, (71, 105, 134, 255))
    vline(d, x0, y0, y1, (59, 89, 116, 255))
    hline(d, x0, x1, y1, (8, 16, 26, 255))
    vline(d, x1, y0, y1, (9, 18, 29, 255))
    rect(d, x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, (10, 19, 30, 255))
    # bezel
    rect(d, 303, 4, 110, 10, (4, 10, 17, 255))
    # screen field, subtle top-down gradient
    grads = [(6, 21, 34), (6, 22, 36), (7, 24, 39), (7, 26, 42),
             (8, 28, 45), (8, 30, 48), (9, 32, 51), (9, 33, 53),
             (10, 35, 56), (10, 36, 58)]
    for i, (r, g, b) in enumerate(grads):
        hline(d, 304, 412, 4 + i, (r, g, b, 255))
    # grid
    for gx in range(306, 412, 8):
        vline(d, gx, 5, 13, (12, 40, 57, 255))
    for gy in (6, 8, 10, 12):
        hline(d, 305, 411, gy, (10, 33, 48, 255))
    # abstract tactical landmasses (original shapes, not Earth)
    masses = [
        ([(310, 9), (313, 6), (319, 5), (325, 7), (327, 9), (324, 12), (318, 13), (313, 12)],
         (28, 90, 112, 255)),
        ([(334, 8), (337, 5), (344, 5), (350, 7), (353, 9), (350, 12), (344, 13), (338, 12),
          (335, 10)], (32, 100, 122, 255)),
        ([(360, 9), (364, 7), (371, 6), (377, 8), (380, 10), (377, 12), (371, 13), (365, 12),
          (361, 11)], (27, 86, 108, 255)),
        ([(386, 8), (389, 7), (392, 9), (389, 11), (386, 10)], (31, 96, 118, 255)),
    ]
    for points, fill in masses:
        poly(d, points, fill, (82, 190, 212, 255))
    for mx, my, c in ((316, 8, (54, 142, 164, 255)), (321, 10, (48, 132, 154, 255)),
                      (341, 7, (60, 154, 176, 255)), (347, 10, (48, 134, 156, 255)),
                      (348, 8, (66, 164, 186, 255)), (367, 9, (52, 138, 160, 255)),
                      (374, 10, (58, 148, 170, 255)), (388, 9, (64, 160, 182, 255))):
        px(d, mx, my, c)
    # route line + task nodes (original operation path)
    route = [(316, 10), (326, 8), (336, 9), (344, 8), (352, 9), (362, 10), (372, 9), (382, 10)]
    for i in range(len(route) - 1):
        ax, ay = route[i]
        bx, by = route[i + 1]
        steps = max(abs(bx - ax), abs(by - ay))
        for s in range(steps):
            if s % 2 == 0:
                t = s / max(1, steps)
                px(d, int(round(ax + (bx - ax) * t)), int(round(ay + (by - ay) * t)),
                   (62, 178, 204, 255))
    for nx, ny, c in ((316, 10, CY), (344, 8, CY2), (372, 9, (74, 206, 232, 255)),
                      (382, 10, AMB)):
        px(d, nx, ny, c)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(d, nx + ox, ny + oy, (20, 74, 92, 255))
    # right status stack
    for i, (yy, bar, c) in enumerate(((5, 12, (48, 164, 188, 255)),
                                     (8, 7, (44, 142, 166, 255)),
                                     (11, 4, (128, 92, 38, 255)))):
        rect(d, 394, yy, 16, 2, (8, 24, 35, 255))
        rect(d, 395, yy, bar, 2, c)
        px(d, 410, yy, (44, 88, 108, 255))
    # bottom ticks
    for tx in range(306, 336, 6):
        px(d, tx, 13, (29, 96, 116, 255))
    # top frame sensors and the lower shelf
    px(d, 310, 2, (54, 94, 122, 255))
    px(d, 356, 2, (54, 94, 122, 255))
    px(d, 406, 2, (54, 94, 122, 255))
    rect(d, 296, 16, 124, 2, (26, 43, 61, 255))
    hline(d, 296, 419, 16, (57, 88, 114, 255))
    hline(d, 296, 419, 18, (8, 16, 26, 255))
    for bx, c in ((306, (26, 96, 118, 255)), (360, CY), (414, (92, 70, 34, 255))):
        px(d, bx, 17, c)
    # projector lens under the shelf
    rect(d, 354, 17, 5, 1, (10, 30, 43, 255))
    px(d, 356, 17, CY2)
    # support struts
    rect(d, 307, 18, 2, 3, (20, 35, 50, 255))
    rect(d, 409, 18, 2, 3, (20, 35, 50, 255))


def draw_desk(d: ImageDraw.ImageDraw) -> None:
    # command desk: angled top, front panel, under-light
    poly(d, [(322, 20), (386, 20), (390, 24), (318, 24)], (38, 62, 88, 255))
    hline(d, 324, 384, 20, (96, 136, 168, 255))
    hline(d, 320, 388, 24, (56, 86, 114, 255))
    hline(d, 323, 385, 23, (21, 38, 55, 255))
    # top console pads
    for sx in (330, 348, 366):
        rect(d, sx, 21, 9, 2, (8, 19, 30, 255))
        rect(d, sx + 1, 21, 5, 1, (28, 100, 124, 255))
    rect(d, 351, 21, 3, 2, (10, 26, 39, 255))
    px(d, 352, 22, CY2)
    for sx in range(324, 386, 6):
        px(d, sx, 22, (23, 42, 60, 255))
    # front panel
    rect(d, 318, 25, 72, 4, (26, 45, 64, 255))
    hline(d, 318, 389, 25, (58, 90, 118, 255))
    hline(d, 318, 389, 28, (7, 14, 23, 255))
    for fx in (330, 345, 360, 375):
        vline(d, fx, 25, 28, (12, 24, 38, 255))
    # small status screen
    rect(d, 334, 26, 18, 2, (7, 19, 30, 255))
    rect(d, 335, 26, 7, 1, (52, 178, 204, 255))
    rect(d, 343, 26, 4, 1, (94, 216, 236, 255))
    rect(d, 348, 26, 3, 1, (38, 130, 154, 255))
    # original command mark: simple hex ring, not a franchise logo
    hexpts = [(362, 26), (365, 26), (366, 27), (365, 28), (362, 28), (361, 27)]
    d.polygon(hexpts, outline=(86, 168, 190, 255))
    px(d, 363, 27, CY)
    # under-light
    rect(d, 320, 29, 66, 1, (40, 130, 152, 255))
    rect(d, 322, 30, 62, 1, (9, 26, 37, 255))
    # feet
    rect(d, 322, 30, 4, 1, (10, 21, 33, 255))
    rect(d, 380, 30, 5, 1, (10, 21, 33, 255))


def draw_core(d: ImageDraw.ImageDraw) -> None:
    # vertical power core on the far right
    # top cap
    poly(d, [(419, 4), (441, 4), (444, 8), (416, 8)], (32, 51, 71, 255))
    hline(d, 420, 440, 4, (74, 108, 138, 255))
    hline(d, 417, 443, 8, (7, 15, 24, 255))
    # beacon housing
    rect(d, 427, 1, 7, 3, (17, 31, 45, 255))
    rect(d, 429, 2, 3, 2, (71, 16, 24, 255))
    px(d, 430, 2, (112, 28, 36, 255))
    # housing
    rect(d, 416, 8, 28, 20, (14, 26, 39, 255))
    vline(d, 416, 8, 27, (47, 72, 98, 255))
    vline(d, 443, 8, 27, (10, 20, 31, 255))
    rect(d, 419, 9, 22, 18, (7, 17, 27, 255))
    # glass column
    rect(d, 423, 10, 14, 16, (8, 26, 39, 255))
    rect(d, 426, 10, 8, 16, (24, 82, 104, 255))
    rect(d, 428, 10, 4, 16, (42, 156, 186, 255))
    rect(d, 429, 10, 2, 16, (96, 216, 240, 255))
    rect(d, 430, 11, 1, 14, (150, 233, 248, 255))
    for gy in range(10, 26, 3):
        px(d, 427 + (gy % 2), gy, (96, 214, 238, 255))
    # rings
    for ry in (11, 15, 19, 23, 26):
        rect(d, 416, ry, 28, 2, (30, 49, 68, 255))
        hline(d, 417, 442, ry, (57, 86, 112, 255))
        hline(d, 417, 442, ry + 1, (12, 23, 36, 255))
        px(d, 430, ry, (122, 202, 222, 255))
    # base
    rect(d, 414, 27, 32, 4, (17, 30, 43, 255))
    hline(d, 414, 445, 27, (54, 82, 108, 255))
    for vx in range(418, 442, 4):
        vline(d, vx, 28, 30, (10, 20, 31, 255))
    hline(d, 416, 443, 30, (46, 140, 160, 255))
    rect(d, 414, 31, 32, 1, (5, 11, 19, 255))
    # feed cables from the screen shelf
    for cy in (9, 10):
        for cx in range(404, 416):
            py = cy + (1 if (cx // 3) % 2 else 0)
            px(d, cx, py, (18, 34, 50, 255))
    px(d, 412, 9, (36, 112, 132, 255))
    # side vents
    for vy in (29, 30):
        hline(d, 444, 446, vy, (9, 18, 28, 255))


def make_bg() -> Image.Image:
    im = Image.new("RGBA", (448, 32), WALL_D)
    d = ImageDraw.Draw(im)
    draw_wall(d)
    draw_viewport(d)
    draw_holo_board(d)
    draw_wave_board(d)
    draw_door(d)
    draw_racks(d)
    draw_chair_desk(d)
    draw_console_low(d, 32, 20, 46, hue=0)
    draw_console_low(d, 96, 22, 34, hue=1)
    draw_console_low(d, 206, 21, 30, hue=0)
    draw_arch(d)
    draw_floor_and_stage(d)
    draw_screen(d)
    draw_desk(d)
    draw_core(d)
    draw_ceiling(d)
    # faint haze behind the stage to separate the layers
    for y in range(4, 27):
        for x in range(298, 448):
            if (x + y) % 7 == 0 and y < 16:
                pass
    return im


# ===================================================================== hero ==
HERO_W, HERO_H = 24, 32


def _stamp(d: ImageDraw.ImageDraw, a, b, color, size: int) -> None:
    """Stamp square blocks along a segment to build a crisp pixel band."""
    span = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    off = size // 2
    for i in range(span + 1):
        t = i / span if span else 0
        x = int(round(a[0] + (b[0] - a[0]) * t))
        y = int(round(a[1] + (b[1] - a[1]) * t))
        rect(d, x - off, y - off, size, size, color)


def _limb(d: ImageDraw.ImageDraw, points, front: bool, hand_c=None) -> None:
    """Armoured arm built from stamped bands: 4px silhouette, 2px fill, glove."""
    base = M1 if front else D1
    for i in range(len(points) - 1):
        _stamp(d, points[i], points[i + 1], K, 4)
    for i in range(len(points) - 1):
        _stamp(d, points[i], points[i + 1], base, 2)
    if front:
        # lit outer edge on the upper arm
        ax, ay = points[0]
        bx, by = points[1]
        dx, dy = bx - ax, by - ay
        length = max(1.0, (dx * dx + dy * dy) ** 0.5)
        nx, ny = -dy / length, dx / length
        for i in range(0, max(abs(dx), abs(dy)) + 1, 2):
            t = i / max(1, max(abs(dx), abs(dy)))
            px(d, int(round(ax + dx * t + nx * 1.6)), int(round(ay + dy * t + ny * 1.6)), L1)
    hx, hy = points[-1]
    rect(d, hx - 1, hy - 1, 3, 3, K)
    rect(d, hx, hy - 1, 2, 2, hand_c or (M2 if front else M1))
    px(d, hx + 1, hy, L1 if front else CAP3)


def hero_frame(pose: dict) -> Image.Image:
    im = Image.new("RGBA", (HERO_W, HERO_H), T)
    d = ImageDraw.Draw(im)

    cs = pose.get("cape_shift", 0)
    cf = pose.get("cape_flare", 0)
    head_dx = pose.get("head_dx", 0)
    head_dy = pose.get("head_dy", 0)
    visor = pose.get("visor", CY)
    visor_hot = pose.get("visor_hot", CY3)
    core = pose.get("core", CY)
    core_hot = pose.get("core_hot", CY2)
    lamp = pose.get("lamp")
    front_arm = pose.get("front_arm", [(18, 14), (19, 18), (18, 21)])
    back_arm = pose.get("back_arm", [(6, 13), (5, 18), (5, 21)])
    sparks = pose.get("sparks", [])

    # ---- cape behind everything
    cape = [
        (6, 10), (18, 10), (21 + cs, 13), (21 + cs, 18), (23 + cf, 24),
        (21 + cf, 30), (19 + cs, 27), (17 + cf, 31), (14 + cs, 28),
        (11 + cf, 31), (9 + cs, 28), (6 + cf, 30), (3 + cf, 24),
        (4 + cs, 18), (3 + cs, 14),
    ]
    poly(d, cape, CAP, CAP2)
    # cloth folds and a lit outer edge so the cape separates from the room
    d.line([(6, 12), (4, 19), (6, 27)], fill=CAP2, width=1)
    d.line([(16, 12), (19, 20), (19, 26)], fill=CAP3, width=1)
    d.line([(3 + cs, 14), (4 + cs, 19), (4 + cf, 23)], fill=CAP2, width=1)
    d.line([(21 + cs, 14), (22 + cs, 19), (23 + cf, 24)], fill=CAP3, width=1)
    px(d, 20 + cs, 16, CAP3)
    px(d, 21 + cs, 22, CAP3)
    px(d, 19 + cf, 29, CAP2)
    px(d, 6 + cs, 26, CAP2)

    # ---- back arm
    _limb(d, back_arm, front=False)

    # ---- legs (behind the torso; the belt covers the hip seam)
    # left leg
    rect(d, 8, 21, 4, 5, K)
    rect(d, 8, 21, 3, 4, D1)
    vline(d, 8, 21, 24, M1)
    px(d, 9, 21, M2)
    rect(d, 7, 25, 4, 2, K)
    rect(d, 8, 25, 2, 1, M2)
    rect(d, 8, 26, 3, 3, K)
    rect(d, 8, 26, 2, 3, D1)
    vline(d, 8, 27, 28, M1)
    rect(d, 7, 29, 5, 3, K)
    rect(d, 8, 29, 3, 1, M2)
    rect(d, 8, 30, 3, 1, M1)
    rect(d, 9, 31, 2, 1, D0)
    px(d, 11, 29, L2)
    px(d, 7, 29, L1)
    # right leg
    rect(d, 13, 21, 4, 5, K)
    rect(d, 13, 21, 3, 4, D1)
    vline(d, 13, 21, 24, M1)
    px(d, 14, 21, M2)
    rect(d, 13, 25, 4, 2, K)
    rect(d, 13, 25, 2, 1, M2)
    rect(d, 13, 26, 3, 3, K)
    rect(d, 13, 26, 2, 3, D1)
    vline(d, 13, 27, 28, M1)
    rect(d, 13, 29, 5, 3, K)
    rect(d, 14, 29, 3, 1, M2)
    rect(d, 14, 30, 3, 1, M1)
    rect(d, 15, 31, 2, 1, D0)
    px(d, 17, 29, L2)
    px(d, 13, 29, L1)

    # ---- torso
    poly(d, [(8, 11), (16, 11), (17, 14), (16, 19), (14, 21),
             (9, 21), (8, 19), (7, 14)], D1, K)
    hline(d, 9, 15, 11, (23, 42, 61, 255))
    # chest plate
    poly(d, [(9, 12), (15, 12), (16, 16), (14, 19), (9, 19), (8, 16)], M1)
    hline(d, 9, 15, 12, L1)
    vline(d, 8, 13, 17, (20, 37, 54, 255))
    vline(d, 16, 13, 17, (18, 34, 50, 255))
    hline(d, 9, 15, 18, (22, 41, 60, 255))
    # chest core: a small original diamond, not a franchise emblem
    px(d, 12, 13, core)
    px(d, 12, 14, core_hot)
    px(d, 12, 15, core)
    px(d, 10, 14, (22, 76, 96, 255))
    px(d, 14, 14, (22, 76, 96, 255))
    # abdomen ribs
    hline(d, 10, 14, 19, (16, 30, 46, 255))
    hline(d, 10, 14, 20, (13, 27, 42, 255))
    # collar / neck guard
    poly(d, [(9, 10), (15, 10), (16, 11), (8, 11)], M2, K)
    px(d, 9, 10, L2)
    px(d, 15, 10, L1)
    px(d, 12, 10, CY)
    px(d, 10, 11, (22, 42, 61, 255))
    px(d, 14, 11, (22, 42, 61, 255))
    # belt
    rect(d, 8, 20, 9, 2, K)
    rect(d, 9, 20, 7, 1, (24, 43, 62, 255))
    rect(d, 11, 20, 3, 2, (34, 57, 79, 255))
    px(d, 12, 20, core)

    # ---- back pauldron
    poly(d, [(3, 13), (6, 11), (8, 12), (9, 15), (6, 16), (3, 15)], M1, K)
    hline(d, 4, 7, 12, L1)
    px(d, 6, 11, L1)
    px(d, 4, 13, M2)
    px(d, 4, 14, (19, 37, 54, 255))
    px(d, 7, 15, (16, 32, 47, 255))

    # ---- front pauldron
    poly(d, [(15, 11), (20, 12), (21, 15), (18, 16), (15, 14)], M1, K)
    hline(d, 16, 20, 12, L1)
    px(d, 20, 12, L2)
    px(d, 19, 13, M2)
    px(d, 18, 14, core)
    px(d, 17, 14, (18, 36, 53, 255))
    px(d, 18, 15, (16, 32, 48, 255))

    # ---- front arm over the shoulder plate, so the raised pose reads
    _limb(d, front_arm, front=True)

    # ---- head
    hx = head_dx
    hy = head_dy
    # antenna
    vline(d, 16 + hx, 0 + hy, 4 + hy, K)
    px(d, 16 + hx, 0 + hy, L2)
    px(d, 16 + hx, 1 + hy, AMB)
    px(d, 16 + hx, 3 + hy, M2)
    # swept crest
    poly(d, [(8 + hx, 3 + hy), (10 + hx, 0 + hy), (13 + hx, 0 + hy),
             (14 + hx, 2 + hy), (12 + hx, 3 + hy)], M1, K)
    px(d, 11 + hx, 0 + hy, L2)
    px(d, 12 + hx, 0 + hy, L1)
    px(d, 9 + hx, 2 + hy, M2)
    px(d, 13 + hx, 2 + hy, M2)
    # neck
    rect(d, 10 + hx, 9 + hy, 3, 2, K)
    rect(d, 10 + hx, 9 + hy, 2, 1, M1)
    px(d, 11 + hx, 9 + hy, L1)
    # helmet shell
    poly(d, [(9 + hx, 2 + hy), (15 + hx, 2 + hy), (16 + hx, 4 + hy),
             (16 + hx, 8 + hy), (14 + hx, 9 + hy), (10 + hx, 9 + hy),
             (8 + hx, 8 + hy), (8 + hx, 4 + hy)], D1, K)
    hline(d, 10 + hx, 14 + hx, 3 + hy, M2)
    px(d, 9 + hx, 3 + hy, L2)
    px(d, 15 + hx, 3 + hy, L1)
    vline(d, 8 + hx, 5 + hy, 7 + hy, (28, 48, 68, 255))
    vline(d, 16 + hx, 8 + hy, 9 + hy, L1)
    # visor recess + glowing band
    rect(d, 10 + hx, 4 + hy, 6, 3, K)
    rect(d, 10 + hx, 5 + hy, 5, 1, visor)
    px(d, 14 + hx, 5 + hy, visor_hot)
    px(d, 10 + hx, 6 + hy, (13, 52, 70, 255))
    # jaw plate
    rect(d, 10 + hx, 7 + hy, 5, 2, D1)
    rect(d, 10 + hx, 8 + hy, 4, 1, M2)
    px(d, 14 + hx, 8 + hy, L1)
    px(d, 11 + hx, 9 + hy, (15, 31, 46, 255))
    px(d, 13 + hx, 9 + hy, (15, 31, 46, 255))
    # side comm pod
    rect(d, 15 + hx, 4 + hy, 2, 4, K)
    rect(d, 15 + hx, 4 + hy, 1, 3, M1)
    px(d, 16 + hx, 6 + hy, (18, 40, 58, 255))

    # ---- shoulder alert lamp
    if lamp:
        rect(d, 4, 12, 2, 2, K)
        rect(d, 4, 12, 1, 1, lamp)
        px(d, 5, 12, RD2 if lamp == RD else (64, 48, 30, 255))
    else:
        px(d, 4, 12, (22, 40, 58, 255))

    # ---- sparks near the raised hand
    for sx, sy, sc in sparks:
        px(d, sx, sy, sc)

    return im


def make_char() -> Image.Image:
    sheet = Image.new("RGBA", (96, 128), T)

    idle_poses = []
    for i in range(4):
        idle_poses.append({
            "cape_shift": (-1, 0, 1, 0)[i],
            "cape_flare": (0, 1, 1, 0)[i],
            "head_dx": 0,
            "head_dy": (0, 0, 1, 0)[i],
            "visor": CY if i != 2 else CY2,
            "visor_hot": CY3 if i % 2 == 0 else CY2,
            "core": CY if i % 2 == 0 else CY2,
            "core_hot": CY3 if i == 2 else CY2,
            "front_arm": [(18, 14), (19, 18), (18, 21)],
            "back_arm": [(6, 13), (5, 18), (5, 21)],
            "lamp": None,
            "sparks": [(4, 22, (26, 92, 112, 255))],
        })

    action_arms = [
        ([(18, 14), (20, 12), (21, 10)], (21, 10)),
        ([(18, 14), (21, 11), (22, 8)], (22, 8)),
        ([(18, 14), (21, 9), (21, 6)], (21, 6)),
        ([(18, 14), (20, 11), (21, 9)], (21, 9)),
    ]
    action_poses = []
    for i, (arm, (hx, hy)) in enumerate(action_arms):
        action_poses.append({
            "cape_shift": (-1, -1, 0, 0)[i],
            "cape_flare": (1, 2, 2, 1)[i],
            "head_dx": 0,
            "head_dy": (0, -1, 0, 0)[i],
            "visor": CY2 if i == 2 else CY,
            "visor_hot": CY3,
            "core": CY2,
            "core_hot": CY3 if i >= 1 else CY2,
            "front_arm": arm,
            "back_arm": [(6, 13), (5, 17), (6, 20)],
            "sparks": [(min(23, hx + 1), max(1, hy - 1), CY3)] if i >= 1 else
                      [(min(23, hx + 1), max(1, hy), CY2)],
        })

    success_arms = [
        ([(18, 14), (20, 10), (20, 7)], (20, 7)),
        ([(18, 14), (20, 9), (20, 5)], (20, 5)),
        ([(18, 14), (20, 8), (20, 3)], (20, 3)),
        ([(18, 14), (20, 9), (20, 4)], (20, 4)),
    ]
    success_poses = []
    for i, (arm, (hx, hy)) in enumerate(success_arms):
        success_poses.append({
            "cape_shift": (0, -1, -1, 0)[i],
            "cape_flare": (2, 3, 3, 2)[i],
            "head_dx": 0,
            "head_dy": -1 if i in (1, 2) else 0,
            "visor": CY3 if i != 1 else CY2,
            "visor_hot": CY3,
            "core": CY3,
            "core_hot": CY3,
            "front_arm": arm,
            "back_arm": [(6, 13), (4, 15), (4, 18)],
            "lamp": None,
            "sparks": [(hx - 1, max(1, hy - 1), CY3), (min(23, hx + 1), max(1, hy - 1), CY3)] if i >= 1 else
                      [(hx, max(1, hy - 1), CY3)],
        })

    error_arms = [
        ([(18, 14), (15, 15), (13, 17)], [(6, 13), (4, 12), (3, 9)]),
        ([(18, 14), (15, 15), (13, 17)], [(6, 13), (4, 12), (3, 9)]),
        ([(18, 14), (15, 15), (13, 17)], [(6, 13), (4, 12), (3, 9)]),
        ([(18, 14), (16, 15), (14, 17)], [(6, 13), (4, 13), (3, 10)]),
    ]
    error_poses = []
    for i, (farm, barm) in enumerate(error_arms):
        error_poses.append({
            "cape_shift": (1, 1, 0, 0)[i],
            "cape_flare": (2, 3, 3, 2)[i],
            "head_dx": 0,
            "head_dy": 0,
            "visor": RD if i in (1, 3) else (188, 50, 52, 255),
            "visor_hot": RD2 if i == 1 else RD,
            "core": (140, 44, 48, 255),
            "core_hot": RD if i == 2 else (196, 66, 62, 255),
            "front_arm": farm,
            "back_arm": barm,
            "lamp": RD if i % 2 == 0 else None,
            "sparks": [(3, 8, RD2)] if i == 1 else [],
        })

    rows = [idle_poses, action_poses, success_poses, error_poses]
    for row, poses in enumerate(rows):
        for col, pose in enumerate(poses):
            cell = hero_frame(pose)
            alpha = cell.getchannel("A")
            solid = alpha.point(lambda a: 255 if a > 0 else 0)
            grown = solid.filter(ImageFilter.MaxFilter(3))
            ring = ImageChops.subtract(grown, solid)
            outline = Image.new("RGBA", cell.size, (3, 9, 16, 255))
            cell.paste(outline, (0, 0), ring)
            sheet.alpha_composite(cell, (col * 24, row * 32))
    return sheet


# ===================================================================== prop ==
def make_prop() -> Image.Image:
    im = Image.new("RGBA", (16, 16), T)
    d = ImageDraw.Draw(im)

    # floor shadow
    rect(d, 3, 15, 10, 1, (24, 44, 58, 255))
    # pedestal
    rect(d, 4, 12, 8, 3, K)
    rect(d, 5, 12, 6, 2, (42, 68, 90, 255))
    hline(d, 5, 10, 12, (92, 130, 158, 255))
    rect(d, 6, 13, 4, 1, (9, 23, 35, 255))
    px(d, 7, 13, CY)
    px(d, 8, 13, CY2)
    rect(d, 5, 15, 6, 1, (8, 18, 28, 255))
    # emitter column
    rect(d, 7, 9, 2, 3, (21, 39, 55, 255))
    px(d, 7, 9, CY)
    # projector cone (dithered, keeps the screen readable)
    for y in range(6, 12):
        half = (y - 5)
        for x in range(8 - half, 8 + half + 1):
            if 0 <= x < 16 and (x + y) % 3 == 0:
                px(d, x, y, (16, 54, 70, 255))
    # holo map plane: a small isometric tactical map
    map_pts = [(2, 5), (8, 2), (14, 5), (8, 8)]
    poly(d, map_pts, (9, 34, 48, 255), (70, 194, 218, 255))
    # grid on the plane
    for i in (1, 2):
        # rows parallel to the left edge
        x0 = 2 + i * 2
        y0 = 5 + i
        x1 = 8 + i * 2
        y1 = 5 + i
        px(d, x0, y0, (40, 132, 156, 255))
        px(d, x0 + 1, y0, (34, 114, 136, 255))
        px(d, x0 + 2, y0, (36, 122, 144, 255))
        px(d, x0 + 3, y0, (31, 104, 126, 255))
        px(d, x0 + 4, y0, (33, 110, 132, 255))
    px(d, 8, 3, (110, 224, 242, 255))
    px(d, 4, 5, (44, 148, 172, 255))
    px(d, 12, 5, (44, 148, 172, 255))
    px(d, 8, 7, (44, 148, 172, 255))
    # mission nodes on the map
    for nx, ny, c in ((5, 4, CY), (8, 3, CY2), (11, 5, AMB)):
        px(d, nx, ny, c)
        px(d, nx, ny - 1, (11, 44, 58, 255))
    # link line between nodes
    px(d, 6, 4, (56, 168, 194, 255))
    px(d, 7, 3, (56, 168, 194, 255))
    px(d, 9, 4, (56, 168, 194, 255))
    px(d, 10, 4, (56, 168, 194, 255))
    # hanging scan spark
    px(d, 8, 6, CY3)
    return im


# ================================================================ previews ==
def make_preview_images(bg, char, prop) -> None:
    # scene mock at 2x with the actor and prop composited where the engine draws
    scene = bg.copy()
    scene.alpha_composite(char.crop((0, 0, 24, 32)), (298, 0))
    scene.alpha_composite(prop, (386, 16))
    preview(scene, "asset-scene-2x.png", 2)
    preview(bg, "asset-bg-3x.png", 3)
    preview(char, "asset-char-6x.png", 6)
    preview(prop, "asset-prop-10x.png", 10)


def main() -> None:
    bg = make_bg()
    char = make_char()
    prop = make_prop()
    save(bg, "bg.png")
    save(char, "char.png")
    save(prop, "prop.png")
    make_preview_images(bg, char, prop)
    for name in ("bg.png", "char.png", "prop.png"):
        path = os.path.join(ASSETS, name)
        print(name, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
