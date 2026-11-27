#!/usr/bin/env python3
"""Draw the original pixel-myth (Journey to the West) theme assets.

Everything is generated procedurally with Pillow: no external artwork, no
screenshots, no traced frames.  Run from the theme directory:

    python3 make_assets.py

Outputs:
    assets/bg.png    448 x 32  misty mountain temple landscape
    assets/char.png   96 x 128 4 x 4 clips of a 24 x 32 staff pilgrim
    assets/prop.png   16 x 16  carved stone stele
"""

from math import sin
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

BG_W, BG_H = 448, 32
CELL_W, CELL_H = 24, 32
CHAR_COLS, CHAR_ROWS = 4, 4
CHAR_W, CHAR_H = CELL_W * CHAR_COLS, CELL_H * CHAR_ROWS


def rgb(value):
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), 255)


# ---------------------------------------------------------------- palette --
INK = rgb("#070a0e")
SKY = [
    "#070b0f", "#080d12", "#090f14", "#0a1117", "#0b1319", "#0c151b",
    "#0d171d", "#0e191f", "#0f1b21", "#101d23", "#111f25", "#122127",
    "#132329", "#14252b", "#15272c", "#16292e", "#172b30", "#182d31",
    "#192f33", "#1a3034",
]
FAR = rgb("#23363b")
FAR_HI = rgb("#30464b")
MID = rgb("#192a2c")
MID_HI = rgb("#233839")
NEAR = rgb("#101c1b")
NEAR_HI = rgb("#1c2f28")
MOON = rgb("#c6cab4")
MOON_DIM = rgb("#9ba391")
STONE = rgb("#2c322c")
STONE_HI = rgb("#454c40")
STONE_DK = rgb("#1b211d")
PATH = rgb("#2c322b")
PATH_HI = rgb("#3d4438")
PATH_DK = rgb("#171c18")
TEMPLE_WALL = rgb("#43251f")
TEMPLE_WALL_HI = rgb("#5b3028")
TEMPLE_DK = rgb("#261713")
ROOF = rgb("#1d2628")
ROOF_HI = rgb("#5a665c")
ROOF_DK = rgb("#111819")
GOLD = rgb("#c9a24a")
GOLD_L = rgb("#e9cb7c")
GOLD_D = rgb("#8a6a2f")
WARM = rgb("#c08a3c")
WARM_D = rgb("#6f4c22")
PINE = rgb("#0e1a15")
PINE_HI = rgb("#223c2a")
MIST = rgb("#9db3a4")

# character palette
O = rgb("#140d0a")
FUR_D = rgb("#33200f")
FUR = rgb("#4d3018")
FUR_L = rgb("#6f4a26")
FACE = rgb("#b3753f")
FACE_L = rgb("#e3b273")
ROBE_D = rgb("#45130f")
ROBE = rgb("#8a2a22")
ROBE_L = rgb("#a83a2a")
SASH = rgb("#b8893c")
SASH_D = rgb("#7d5a25")
ARMOR = rgb("#3a281f")
ARMOR_HI = rgb("#5a4130")
PANTS = rgb("#3b2d20")
BOOT = rgb("#241c15")
BOOT_HI = rgb("#57432e")
WOOD = rgb("#7a5230")
WOOD_HI = rgb("#a8763f")


def px(draw, x, y, color):
    draw.point((int(x), int(y)), fill=color)


def rect(draw, x, y, w, h, color):
    draw.rectangle([int(x), int(y), int(x + w - 1), int(y + h - 1)], fill=color)


def hline(draw, y, x0, x1, color):
    draw.line([(int(x0), int(y)), (int(x1), int(y))], fill=color)


def blend(a, b, t):
    t = max(0.0, min(1.0, t))
    return (
        round(a[0] * (1 - t) + b[0] * t),
        round(a[1] * (1 - t) + b[1] * t),
        round(a[2] * (1 - t) + b[2] * t),
        255,
    )


def soft_haze(img, draw, y, x0, x1, color, strength, freq=17.0, phase=0.0):
    """Blend a wavy one-pixel mist line into already painted pixels."""
    for x in range(max(0, x0), min(BG_W, x1)):
        wobble = int(round(1.2 * sin(x / freq + phase)))
        alpha = strength * (0.55 + 0.45 * sin(x / 9.0 + phase))
        for dy in (0, 1):
            yy = y + wobble + dy
            if 0 <= yy < BG_H and 0 <= x < BG_W:
                base = img.getpixel((x, yy))
                draw.point((x, yy), fill=blend(base, color, alpha * (1.0 if dy == 0 else 0.4)))


def mist_gap(img, draw, y, x0, x1, color, strength, phase=0.0):
    """Mist only in stretches, so it reads as drifting banks, not scanlines."""
    for x in range(max(0, x0), min(BG_W, x1)):
        gate = sin(x / 23.0 + phase)
        if gate < 0.05:
            continue
        wobble = int(round(1.0 * sin(x / 19.0 + phase * 2)))
        alpha = strength * gate
        yy = y + wobble
        if 0 <= yy < BG_H:
            base = img.getpixel((x, yy))
            draw.point((x, yy), fill=blend(base, color, alpha))
        if gate > 0.5:
            yy += 1
            if 0 <= yy < BG_H:
                base = img.getpixel((x, yy))
                draw.point((x, yy), fill=blend(base, color, alpha * 0.5))


# ------------------------------------------------------------- background --
STARS = [
    (18, 2), (33, 5), (57, 3), (74, 7), (96, 2), (118, 5), (141, 3),
    (163, 6), (187, 2), (208, 5), (232, 3), (256, 6), (279, 2), (300, 5),
    (318, 3), (358, 2), (390, 4), (407, 1), (438, 4),
]


def draw_background():
    img = Image.new("RGBA", (BG_W, BG_H), INK)
    d = ImageDraw.Draw(img)

    for y, color in enumerate(SKY):
        hline(d, y, 0, BG_W - 1, rgb(color))
    for y in range(len(SKY), 24):
        hline(d, y, 0, BG_W - 1, rgb(SKY[-1]))

    for x, y in STARS:
        px(d, x, y, rgb("#4a5a5e") if (x + y) % 4 else rgb("#66777a"))

    # moon: three-pixel radius disc with a soft halo
    for y in range(0, 11):
        for x in range(416, 432):
            dist = ((x - 423) ** 2 + (y - 5) ** 2) ** 0.5
            if dist <= 3.0:
                px(d, x, y, MOON)
            elif dist <= 4.6:
                base = img.getpixel((x, y))
                px(d, x, y, blend(base, MOON, 0.16))
    px(d, 422, 4, MOON_DIM)
    px(d, 421, 4, MOON_DIM)
    px(d, 425, 6, MOON_DIM)
    hline(d, 7, 418, 429, blend(rgb(SKY[7]), MIST, 0.4))
    hline(d, 8, 420, 427, blend(rgb(SKY[8]), MIST, 0.25))

    # far mountain range (atmospheric, lighter than the near ridges)
    far_pts = [
        (0, 21), (14, 18), (27, 19), (40, 14), (53, 16), (66, 11),
        (79, 14), (92, 10), (105, 13), (118, 11), (131, 15), (146, 13),
        (161, 17), (178, 14), (194, 18), (210, 16), (225, 20), (241, 18),
        (254, 21), (268, 19), (282, 22), (300, 18), (315, 12), (329, 9),
        (342, 8), (354, 10), (366, 8), (379, 11), (392, 9), (405, 12),
        (418, 10), (431, 12), (448, 10),
    ]
    d.polygon(far_pts + [(BG_W, BG_H), (0, BG_H)], fill=FAR)
    for a, b in [((92, 10), (105, 13)), ((329, 9), (342, 8)), ((366, 8), (379, 11)), ((431, 12), (448, 10))]:
        d.line([a, b], fill=FAR_HI)

    soft_haze(img, d, 15, 0, 250, MIST, 0.20, 21.0, 0.4)
    mist_gap(img, d, 19, 0, 448, MIST, 0.34, 1.1)
    mist_gap(img, d, 22, 0, 448, MIST, 0.20, 2.6)

    # mid ridge with small pines
    mid_pts = [
        (0, 26), (24, 24), (48, 25), (72, 22), (96, 24), (120, 21),
        (146, 24), (170, 22), (196, 25), (222, 23), (246, 25), (270, 24),
        (292, 27), (320, 26), (350, 27), (380, 26), (410, 27), (448, 26),
    ]
    d.polygon(mid_pts + [(BG_W, BG_H), (0, BG_H)], fill=MID)
    for a, b in [((48, 25), (72, 22)), ((96, 24), (120, 21)), ((196, 25), (222, 23))]:
        d.line([a, b], fill=MID_HI)

    def pine(x, base_y, height):
        for i in range(height):
            y = base_y - i
            half = max(0, (height - i) // 3)
            for dx in range(-half, half + 1):
                px(d, x + dx, y, PINE)
            if i % 2 == 0 and half > 0:
                px(d, x - half, y, PINE_HI)
        rect(d, x, base_y + 1, 1, 1, PINE)

    for x, h in [(63, 8), (88, 6), (123, 9), (158, 7), (205, 8), (240, 6), (265, 5)]:
        base = 23 if x < 100 else 22
        pine(x, base, h)

    # right-hand rocky outcrop that carries the temple
    outcrop = [
        (292, BG_H), (300, 31), (312, 28), (322, 25), (330, 24),
        (372, 24), (392, 24), (404, 25), (414, 27), (428, 26),
        (438, 28), (448, 27), (448, BG_H),
    ]
    d.polygon(outcrop, fill=NEAR)
    d.line([(300, 31), (312, 28), (322, 25), (330, 24), (372, 24)], fill=NEAR_HI)
    d.line([(428, 26), (438, 28), (448, 27)], fill=NEAR_HI)
    for x, y0, y1 in [(306, 29, 31), (326, 27, 31), (342, 28, 31), (402, 27, 31), (424, 28, 31)]:
        d.line([(x, y0), (x, y1)], fill=rgb("#0a100e"))

    # terrace, railing and steps
    rect(d, 342, 24, 40, 2, STONE)
    hline(d, 24, 342, 381, STONE_HI)
    hline(d, 25, 344, 379, STONE_DK)
    for rx in (343, 349, 375, 381):
        d.line([(rx, 22), (rx, 24)], fill=STONE)
        px(d, rx, 21, STONE_HI)
    hline(d, 22, 343, 349, STONE)
    hline(d, 22, 375, 381, STONE)
    for i in range(3):
        step_w = 16 + i * 4
        sy = 26 + i
        rect(d, 362 - step_w // 2, sy, step_w, 1, STONE if i % 2 == 0 else STONE_DK)
        hline(d, sy, 362 - step_w // 2, 362 + step_w // 2, STONE_HI)

    # main hall
    rect(d, 348, 18, 28, 6, TEMPLE_WALL)
    hline(d, 18, 349, 374, TEMPLE_DK)
    hline(d, 19, 349, 374, rgb('#2c1a16'))
    hline(d, 19, 349, 374, TEMPLE_WALL_HI)
    hline(d, 23, 349, 374, TEMPLE_DK)
    for x in (350, 357, 367, 374):
        d.line([(x, 19), (x, 23)], fill=TEMPLE_DK)
    # central door + warm slit
    rect(d, 358, 19, 9, 5, rgb("#120d0b"))
    rect(d, 359, 20, 7, 3, TEMPLE_DK)
    d.line([(362, 20), (362, 23)], fill=WARM_D)
    d.line([(363, 21), (363, 23)], fill=WARM)
    # lattice windows, dark panes with a pale frame
    for wx in (351, 370):
        rect(d, wx, 20, 4, 3, rgb("#15100c"))
        hline(d, 20, wx, wx + 3, rgb("#5c4c38"))
        px(d, wx + 1, 21, WARM_D)
        px(d, wx + 2, 21, rgb("#5c4c38"))
    # hanging lanterns
    for lx in (352, 372):
        d.line([(lx, 18), (lx, 20)], fill=TEMPLE_DK)
        px(d, lx, 21, WARM)
        px(d, lx, 22, WARM_D)

    # second roof: solid eave slab with a sloped tile body above
    rect(d, 336, 16, 52, 2, ROOF)
    hline(d, 16, 338, 385, rgb("#46534e"))
    hline(d, 17, 339, 384, ROOF_DK)
    d.polygon([(352, 12), (371, 12), (378, 13), (383, 14), (384, 15),
               (338, 15), (343, 14), (348, 13)], fill=ROOF)
    hline(d, 12, 352, 371, ROOF_HI)
    hline(d, 13, 350, 373, rgb("#3c4a45"))
    for x in range(347, 378, 3):
        px(d, x, 14, ROOF_DK)
    # upturned eave tips, joined to the slab
    px(d, 336, 15, ROOF_HI)
    px(d, 335, 15, ROOF)
    px(d, 387, 15, ROOF_HI)
    px(d, 388, 15, ROOF)

    # upper storey
    rect(d, 354, 10, 16, 4, TEMPLE_WALL)
    hline(d, 11, 355, 368, TEMPLE_WALL_HI)
    for x in (355, 361, 369):
        d.line([(x, 10), (x, 13)], fill=TEMPLE_DK)
    rect(d, 359, 10, 5, 3, rgb("#15100c"))
    px(d, 361, 11, WARM_D)
    px(d, 361, 12, WARM_D)
    # balcony rail
    hline(d, 14, 352, 373, STONE_DK)
    for x in (352, 356, 360, 364, 368, 372):
        px(d, x, 13, STONE)

    # top roof
    rect(d, 340, 8, 44, 2, ROOF)
    hline(d, 8, 342, 381, rgb("#46534e"))
    hline(d, 9, 343, 380, ROOF_DK)
    d.polygon([(356, 5), (367, 5), (372, 6), (377, 7), (378, 8),
               (342, 8), (347, 7), (352, 6)], fill=ROOF)
    hline(d, 5, 356, 367, ROOF_HI)
    hline(d, 6, 354, 369, rgb("#3c4a45"))
    for x in range(351, 374, 3):
        px(d, x, 7, ROOF_DK)
    px(d, 339, 7, ROOF_HI)
    px(d, 338, 7, ROOF)
    px(d, 382, 7, ROOF_HI)
    px(d, 383, 7, ROOF)

    # upper storey
    rect(d, 354, 10, 16, 4, TEMPLE_WALL)
    hline(d, 11, 355, 368, TEMPLE_WALL_HI)
    for x in (355, 361, 369):
        d.line([(x, 10), (x, 13)], fill=TEMPLE_DK)
    rect(d, 359, 10, 5, 3, rgb("#15100c"))
    px(d, 361, 11, WARM_D)
    px(d, 361, 12, WARM_D)
    # balcony rail
    hline(d, 14, 352, 373, STONE_DK)
    for x in (352, 356, 360, 364, 368, 372):
        px(d, x, 13, STONE)

    # top roof
    d.polygon([(356, 6), (367, 6), (371, 7), (375, 8), (380, 9),
               (376, 10), (347, 10), (343, 9), (347, 8), (351, 7)], fill=ROOF)
    hline(d, 6, 356, 367, ROOF_HI)
    hline(d, 7, 353, 370, rgb("#3c4a45"))
    hline(d, 9, 345, 378, ROOF_HI)
    hline(d, 10, 348, 375, ROOF_DK)
    for x in range(350, 374, 3):
        px(d, x, 8, ROOF_DK)
    px(d, 342, 8, ROOF_HI)
    px(d, 341, 7, ROOF_HI)
    px(d, 340, 6, ROOF)
    px(d, 381, 8, ROOF_HI)
    px(d, 382, 7, ROOF_HI)
    px(d, 383, 6, ROOF)

    # upper storey
    rect(d, 354, 10, 16, 4, TEMPLE_WALL)
    hline(d, 11, 355, 368, TEMPLE_WALL_HI)
    for x in (355, 361, 369):
        d.line([(x, 10), (x, 13)], fill=TEMPLE_DK)
    rect(d, 359, 10, 5, 3, rgb("#15100c"))
    px(d, 361, 11, WARM_D)
    px(d, 361, 12, WARM_D)
    # balcony rail
    hline(d, 14, 352, 373, STONE_DK)
    for x in (352, 356, 360, 364, 368, 372):
        px(d, x, 13, STONE)

    # top roof
    for y, x0, x1 in [(6, 356, 367), (7, 352, 371), (8, 348, 375), (9, 344, 379)]:
        hline(d, y, x0, x1, ROOF)
    hline(d, 6, 356, 367, ROOF_HI)
    hline(d, 7, 353, 370, rgb("#3c4a45"))
    hline(d, 9, 346, 377, ROOF_DK)
    for x in range(350, 374, 3):
        px(d, x, 8, ROOF_DK)
    px(d, 343, 8, ROOF_HI)
    px(d, 342, 7, ROOF)
    px(d, 341, 6, ROOF_HI)
    px(d, 380, 8, ROOF_HI)
    px(d, 381, 7, ROOF)
    px(d, 382, 6, ROOF_HI)
    px(d, 344, 10, ROOF_DK)
    px(d, 379, 10, ROOF_DK)

    # finial: pole, orb, two small side flanges
    d.line([(362, 5), (362, 2)], fill=GOLD_D)
    rect(d, 361, 3, 3, 2, GOLD)
    px(d, 361, 3, GOLD_L)
    px(d, 360, 4, GOLD_D)
    px(d, 363, 4, GOLD_D)
    px(d, 362, 1, GOLD_L)

    # pine framing the terrace
    pine(332, 23, 8)

    # haze across the temple base
    mist_gap(img, d, 25, 300, 448, MIST, 0.26, 1.8)
    mist_gap(img, d, 27, 290, 448, MIST, 0.14, 2.9)

    # stone path: irregular slabs, muted, no bright continuous rail
    slabs = [
        (270, 30, 11), (284, 29, 9), (296, 30, 12), (311, 29, 10),
        (324, 30, 9), (336, 29, 12), (351, 30, 10), (364, 29, 9),
        (376, 30, 12), (390, 29, 10), (403, 30, 11), (417, 29, 9),
        (429, 30, 12), (443, 29, 5),
    ]
    for i, (x, y, w) in enumerate(slabs):
        rect(d, x, y, w, 2, PATH if i % 3 else PATH_DK)
        hline(d, y, x + 1, x + w - 2, PATH_HI)
        px(d, x, y + 1, PATH_DK)

    # left-hand ground, mostly under the text scrim
    rect(d, 0, 29, 270, 3, rgb("#111814"))
    for x in range(8, 250, 19):
        rect(d, x, 30, 6, 1, rgb("#1c241d"))
        hline(d, 30, x, x + 5, rgb("#272f25"))

    # path markers that the effects layer can light on step changes
    for mx, my in [(270, 30), (338, 29), (378, 28), (416, 29)]:
        rect(d, mx, my - 3, 2, 3, STONE)
        hline(d, my - 3, mx, mx + 1, STONE_HI)
        px(d, mx, my - 2, rgb("#0d1410"))

    # static rubble at the right edge (foreground layer adds living grass)
    for x, y, w in [(404, 30, 6), (414, 31, 5), (426, 30, 7), (438, 31, 6)]:
        rect(d, x, y, w, 1, rgb("#0c1410"))

    # a few distant birds over the pass
    for bx, by in [(252, 7), (258, 5), (264, 8)]:
        px(d, bx, by, rgb("#2c3c3d"))
        px(d, bx + 1, by - 1, rgb("#2c3c3d"))
        px(d, bx + 2, by, rgb("#2c3c3d"))

    return img


# -------------------------------------------------------------- character --
LEGS_STAND = ((10, 21, 9, 25, 8, 30), (14, 21, 15, 25, 16, 30))
TAIL_IDLE = [(7, 22), (4, 22), (2, 20), (2, 17), (4, 15)]
TAIL_LOW = [(7, 23), (4, 24), (2, 23), (1, 20), (3, 18)]
TAIL_UP = [(7, 22), (4, 21), (2, 19), (2, 15), (4, 13)]
TAIL_OUT = [(7, 23), (4, 24), (2, 22), (1, 18), (3, 15)]


def draw_tail(d, ox, oy, points):
    pts = [(ox + x, oy + y) for x, y in points]
    d.line(pts, fill=O, width=2)
    d.line(pts, fill=FUR, width=1)
    px(d, pts[-1][0], pts[-1][1], FUR_L)
    px(d, pts[-1][0] - 1, pts[-1][1], FUR_L)


def draw_staff(d, ox, oy, tip, butt):
    a = (ox + tip[0], oy + tip[1])
    b = (ox + butt[0], oy + butt[1])
    d.line([a, b], fill=O, width=3)
    d.line([a, b], fill=WOOD, width=2)
    d.line([a, b], fill=WOOD_HI, width=1)
    for cx, cy in (a, b):
        rect(d, cx - 1, cy - 1, 3, 3, O)
        rect(d, cx - 1, cy - 1, 2, 2, GOLD)
        px(d, cx - 1, cy - 1, GOLD_L)
    for t in (0.16, 0.84):
        x = round(tip[0] + (butt[0] - tip[0]) * t)
        y = round(tip[1] + (butt[1] - tip[1]) * t)
        px(d, ox + x, oy + y, GOLD_D)


def draw_head(d, ox, oy, blink=False, expression="normal"):
    # small topknot, then a rounded fur cap
    px(d, ox + 11, oy + 2, FUR)
    px(d, ox + 12, oy + 2, FUR_L)
    px(d, ox + 13, oy + 2, FUR)
    hline(d, oy + 3, ox + 9, ox + 16, O)
    hline(d, oy + 3, ox + 10, ox + 15, FUR_D)
    hline(d, oy + 4, ox + 8, ox + 17, O)
    hline(d, oy + 4, ox + 9, ox + 16, FUR)
    px(d, ox + 10, oy + 4, FUR_L)
    px(d, ox + 11, oy + 4, FUR_L)

    # ears (behind the head rim)
    for side in (-1, 1):
        ex = 5 if side < 0 else 19
        inner = ex + 1 if side < 0 else ex
        rect(d, ox + ex, oy + 7, 2, 2, O)
        px(d, ox + inner, oy + 8, FACE)
        rect(d, ox + ex, oy + 9, 2, 2, O)
        px(d, ox + inner, oy + 9, FACE)

    hline(d, oy + 5, ox + 7, ox + 18, O)
    hline(d, oy + 5, ox + 8, ox + 17, FUR)
    hline(d, oy + 6, ox + 7, ox + 18, O)
    hline(d, oy + 6, ox + 8, ox + 17, FUR_D)
    px(d, ox + 9, oy + 6, FUR)
    px(d, ox + 10, oy + 6, FUR)
    px(d, ox + 11, oy + 6, FUR)
    px(d, ox + 12, oy + 6, GOLD_L)
    px(d, ox + 12, oy + 5, GOLD)

    # bright circlet
    hline(d, oy + 7, ox + 7, ox + 18, O)
    hline(d, oy + 7, ox + 8, ox + 17, GOLD)
    px(d, ox + 8, oy + 7, GOLD_L)
    px(d, ox + 9, oy + 7, GOLD_L)
    px(d, ox + 12, oy + 7, GOLD_L)
    px(d, ox + 13, oy + 7, GOLD_L)

    # face rows, framed by fur
    hline(d, oy + 8, ox + 7, ox + 18, O)
    hline(d, oy + 8, ox + 8, ox + 17, FACE)
    px(d, ox + 8, oy + 8, FUR_D)
    px(d, ox + 17, oy + 8, FUR_D)
    px(d, ox + 9, oy + 8, FUR)
    px(d, ox + 10, oy + 8, FUR)
    px(d, ox + 15, oy + 8, FUR)
    px(d, ox + 16, oy + 8, FUR)
    hline(d, oy + 8, ox + 11, ox + 14, FACE_L)

    hline(d, oy + 9, ox + 7, ox + 18, O)
    hline(d, oy + 9, ox + 8, ox + 17, FACE)
    px(d, ox + 8, oy + 9, FUR_D)
    px(d, ox + 17, oy + 9, FUR_D)
    rect(d, ox + 9, oy + 9, 2, 1, O)
    rect(d, ox + 14, oy + 9, 2, 1, O)
    hline(d, oy + 9, ox + 11, ox + 14, FACE_L)

    hline(d, oy + 10, ox + 7, ox + 18, O)
    hline(d, oy + 10, ox + 8, ox + 17, FACE)
    hline(d, oy + 10, ox + 9, ox + 16, FACE_L)
    px(d, ox + 11, oy + 10, rgb("#8a5a34"))
    px(d, ox + 13, oy + 10, rgb("#8a5a34"))

    hline(d, oy + 11, ox + 8, ox + 17, O)
    hline(d, oy + 11, ox + 9, ox + 16, FACE)
    hline(d, oy + 11, ox + 10, ox + 15, FACE_L)
    hline(d, oy + 11, ox + 11, ox + 13, rgb("#6f4327"))
    px(d, ox + 12, oy + 11, O)

    hline(d, oy + 12, ox + 9, ox + 16, O)
    hline(d, oy + 12, ox + 10, ox + 15, FACE)
    hline(d, oy + 12, ox + 11, ox + 14, FACE_L)

    # brows and eye states
    px(d, ox + 9, oy + 8, FUR_D)
    px(d, ox + 16, oy + 8, FUR_D)
    if blink or expression == "down":
        rect(d, ox + 9, oy + 9, 2, 1, FACE)
        rect(d, ox + 14, oy + 9, 2, 1, FACE)
        hline(d, oy + 9, ox + 9, ox + 10, O)
        hline(d, oy + 9, ox + 14, ox + 15, O)
    elif expression == "shock":
        rect(d, ox + 9, oy + 8, 2, 2, O)
        rect(d, ox + 14, oy + 8, 2, 2, O)
        px(d, ox + 9, oy + 8, FACE_L)
        px(d, ox + 14, oy + 8, FACE_L)

    # neck
    hline(d, oy + 13, ox + 11, ox + 14, FUR_D)
    px(d, ox + 11, oy + 13, O)
    px(d, ox + 14, oy + 13, O)


def draw_leg(d, ox, oy, chain, side):
    hx, hy, kx, ky, fx, fy = chain
    pts = [(ox + hx, oy + hy), (ox + kx, oy + ky), (ox + fx, oy + fy)]
    d.line(pts, fill=O, width=3)
    d.line(pts, fill=PANTS, width=2)
    # highlight down the front of the leg
    px(d, ox + kx, oy + ky + 1, rgb("#4a3d30"))
    rect(d, ox + fx - 1, oy + fy - 1, 4, 2, O)
    rect(d, ox + fx - 1, oy + fy - 1, 3, 1, BOOT)
    px(d, ox + fx - 1, oy + fy - 1, BOOT_HI)
    px(d, ox + fx, oy + fy, BOOT_HI)
    if side == "R":
        px(d, ox + fx + 2, oy + fy, O)


def draw_torso(d, ox, oy, robe_sway=0):
    # robe skirt, ragged hem
    for y, x0, x1 in [(20, 9, 16), (21, 8, 17), (22, 7, 18), (23, 7, 18)]:
        hline(d, oy + y, ox + x0, ox + x1, ROBE if y < 23 else ROBE_D)
    px(d, ox + 7, oy + 23, O)
    px(d, ox + 18, oy + 23, O)
    for x in (8, 9):
        px(d, ox + x, oy + 24, O)
    for x in (12, 13):
        px(d, ox + x, oy + 24, ROBE_D)
    for x in (15, 16):
        px(d, ox + x, oy + 24, O)
    if robe_sway:
        px(d, ox + 8 + robe_sway, oy + 23, ROBE_L)

    # torso
    for y in range(15, 20):
        hline(d, oy + y, ox + 9, ox + 16, ROBE)
        px(d, ox + 8, oy + y, O)
        px(d, ox + 17, oy + y, O)
    hline(d, oy + 15, ox + 10, ox + 11, ROBE_L)
    hline(d, oy + 16, ox + 10, ox + 11, ROBE_L)
    hline(d, oy + 15, ox + 15, ox + 16, ROBE_D)

    # collar
    hline(d, oy + 13, ox + 10, ox + 15, ROBE_D)
    hline(d, oy + 14, ox + 11, ox + 14, FUR_D)
    px(d, ox + 12, oy + 14, SASH_D)
    px(d, ox + 13, oy + 14, SASH_D)

    # sash and knot
    hline(d, oy + 18, ox + 9, ox + 16, SASH)
    hline(d, oy + 19, ox + 9, ox + 16, SASH)
    px(d, ox + 16, oy + 18, GOLD_D)
    px(d, ox + 16, oy + 19, SASH_D)
    px(d, ox + 17, oy + 19, SASH)
    px(d, ox + 17, oy + 20, SASH_D)
    px(d, ox + 17, oy + 21, SASH_D)
    px(d, ox + 17, oy + 22, SASH_D)

    # shoulder armour
    for y in (13, 14):
        hline(d, oy + y, ox + 7, ox + 9, ARMOR)
        hline(d, oy + y, ox + 16, ox + 18, ARMOR)
    hline(d, oy + 12, ox + 7, ox + 9, O)
    hline(d, oy + 12, ox + 16, ox + 18, O)
    px(d, ox + 8, oy + 13, ARMOR_HI)
    px(d, ox + 17, oy + 13, ARMOR_HI)
    px(d, ox + 8, oy + 14, GOLD_D)
    px(d, ox + 17, oy + 14, GOLD_D)

    # front opening
    hline(d, oy + 16, ox + 14, ox + 14, ROBE_D)
    hline(d, oy + 17, ox + 14, ox + 14, ROBE_D)
    hline(d, oy + 18, ox + 14, ox + 14, SASH_D)


def grip_point(tip, butt, t):
    return (
        round(tip[0] + (butt[0] - tip[0]) * t),
        round(tip[1] + (butt[1] - tip[1]) * t),
    )


def draw_arm(d, ox, oy, shoulder, hand, bend=(0, 0), sleeve=ROBE_D):
    sx, sy = shoulder
    hx, hy = hand
    mx = round((sx + hx) / 2 + bend[0])
    my = round((sy + hy) / 2 + bend[1])
    pts = [(ox + sx, oy + sy), (ox + mx, oy + my), (ox + hx, oy + hy)]
    d.line(pts, fill=O, width=3)
    d.line(pts, fill=sleeve, width=2)
    # cuff
    px(d, ox + (mx + hx) // 2, oy + (my + hy) // 2, SASH_D)
    # hand
    rect(d, ox + hx - 1, oy + hy - 1, 3, 3, O)
    rect(d, ox + hx - 1, oy + hy - 1, 2, 2, FACE)
    px(d, ox + hx, oy + hy, FACE_L)


def draw_pose(p):
    img = Image.new("RGBA", (CELL_W, CELL_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox = oy = 0

    ux = p.get("ux", 0)
    uy = p.get("uy", 0)
    hx = p.get("head_dx", 0) + ux
    hy = p.get("head_dy", 0) + uy

    draw_tail(d, ox, oy, p["tail"])

    for side, chain in (("L", p["legs"][0]), ("R", p["legs"][1])):
        draw_leg(d, ox, oy, chain, side)

    draw_torso(d, ox + ux, oy + uy, p.get("robe_sway", 0))

    tip, butt = p["staff"]
    g = grip_point(tip, butt, p["grip"])
    draw_arm(d, ox + ux, oy + uy, (16, 13), g, bend=(1, 1))
    if p.get("two"):
        g2 = grip_point(tip, butt, min(0.92, p["grip"] + 0.14))
        draw_arm(d, ox + ux, oy + uy, (8, 13), g2, bend=(-1, 1))

    if not p.get("two") and p.get("larm") is None:
        draw_arm(d, ox + ux, oy + uy, (8, 13), (7, 21), bend=(-1, 2))
    elif p.get("larm") is not None:
        sh, hand, bend = p["larm"]
        draw_arm(d, ox + ux, oy + uy, sh, hand, bend=bend)

    draw_head(d, ox + hx, oy + hy, p.get("blink", False), p.get("expression", "normal"))
    draw_staff(d, ox, oy, *p["staff"])
    g = grip_point(tip, butt, p["grip"])
    draw_arm(d, ox + ux, oy + uy, (16, 13), g, bend=(1, 1))
    if p.get("two"):
        g2 = grip_point(tip, butt, min(0.92, p["grip"] + 0.14))
        draw_arm(d, ox + ux, oy + uy, (8, 13), g2, bend=(-1, 1))

    if not p.get("two") and p.get("larm") is None:
        draw_arm(d, ox + ux, oy + uy, (8, 13), (7, 21), bend=(-1, 2))
    elif p.get("larm") is not None:
        sh, hand, bend = p["larm"]
        draw_arm(d, ox + ux, oy + uy, sh, hand, bend=bend)

    return img


def pose(**kw):
    p = dict(
        ux=0, uy=0, head_dx=0, head_dy=0, blink=False, expression="normal",
        staff=((21, 1), (19, 31)), grip=0.55, two=False,
        tail=TAIL_IDLE, larm=None, legs=LEGS_STAND, robe_sway=0,
    )
    p.update(kw)
    return p


def draw_character():
    img = Image.new("RGBA", (CHAR_W, CHAR_H), (0, 0, 0, 0))

    idle = [
        pose(tail=TAIL_IDLE),
        pose(uy=-1, tail=TAIL_UP, staff=((21, 0), (19, 30)), robe_sway=1),
        pose(blink=True, tail=TAIL_IDLE, head_dx=0),
        pose(tail=TAIL_OUT, head_dx=1, robe_sway=-1, staff=((22, 2), (18, 31))),
    ]
    action = [
        pose(uy=1, staff=((23, 4), (15, 31)), grip=0.50, two=True,
             legs=((10, 22, 7, 26, 6, 30), (14, 22, 17, 26, 18, 30)), tail=TAIL_LOW),
        pose(uy=-1, staff=((23, 0), (17, 31)), grip=0.38, two=True,
             legs=((10, 21, 8, 24, 7, 28), (14, 21, 15, 25, 16, 30)), tail=TAIL_UP),
        pose(ux=2, staff=((23, 27), (16, 0)), grip=0.60, two=True,
             legs=((10, 22, 7, 25, 5, 29), (14, 22, 18, 25, 20, 29)), tail=TAIL_OUT),
        pose(ux=1, uy=2, staff=((23, 23), (14, 31)), grip=0.55, two=True,
             legs=((10, 23, 8, 27, 7, 30), (14, 23, 17, 28, 18, 30)), tail=TAIL_LOW),
    ]
    success = [
        pose(uy=-1, staff=((20, 0), (20, 31)), grip=0.36, two=True,
             legs=LEGS_STAND, tail=TAIL_UP),
        pose(uy=-2, staff=((19, 0), (21, 31)), grip=0.32, two=True,
             legs=((10, 21, 9, 24, 10, 28), (14, 21, 15, 24, 16, 28)), tail=TAIL_UP),
        pose(uy=2, staff=((22, 2), (22, 31)), grip=0.45,
             larm=((8, 13), (10, 25), (1, 2)),
             legs=((10, 23, 7, 26, 6, 30), (14, 23, 15, 28, 16, 30)), tail=TAIL_LOW),
        pose(uy=-1, head_dx=1, staff=((21, 1), (21, 31)), grip=0.52,
             tail=TAIL_UP, robe_sway=1),
    ]
    error = [
        pose(ux=-2, staff=((23, 4), (12, 31)), grip=0.50, expression="shock",
             larm=((8, 13), (6, 12), (0, -1)),
             legs=((10, 22, 8, 26, 6, 30), (14, 22, 16, 26, 17, 30)), tail=TAIL_LOW),
        pose(ux=-2, staff=((23, 20), (6, 31)), grip=0.45, expression="shock",
             larm=((8, 13), (6, 10), (1, -1)),
             legs=((10, 22, 8, 25, 7, 28), (14, 22, 16, 24, 17, 27)), tail=TAIL_LOW),
        pose(ux=1, uy=2, staff=((3, 9), (3, 31)), grip=0.45, expression="down",
             larm=((8, 13), (7, 19), (1, 3)),
             legs=((10, 23, 7, 27, 6, 30), (14, 23, 16, 28, 17, 30)), tail=TAIL_LOW),
        pose(uy=2, staff=((20, 3), (20, 31)), grip=0.50, expression="down",
             legs=((10, 24, 8, 28, 7, 30), (14, 24, 17, 28, 18, 30)), tail=TAIL_LOW),
    ]

    for row, frames in enumerate((idle, action, success, error)):
        for col, p in enumerate(frames):
            cell = draw_pose(p)
            img.alpha_composite(cell, (col * CELL_W, row * CELL_H))
    return img


# ------------------------------------------------------------------- prop --
def draw_prop():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # base rubble
    rect(d, 2, 13, 12, 2, O)
    rect(d, 3, 13, 10, 1, rgb("#2c332c"))
    rect(d, 4, 14, 8, 1, rgb("#1b211c"))
    # stele body: trapezoid head
    d.polygon([(4, 13), (4, 5), (6, 2), (10, 2), (12, 5), (12, 13)], fill=O)
    d.polygon([(5, 13), (5, 5), (7, 3), (9, 3), (11, 5), (11, 13)], fill=rgb("#3a423a"))
    # lit left edge, shadowed right edge
    d.line([(5, 12), (5, 5), (7, 3)], fill=rgb("#59604f"))
    d.line([(11, 12), (11, 5), (9, 3)], fill=rgb("#252b25"))
    # carved rune (dull gold, not glowing)
    rect(d, 7, 5, 3, 1, GOLD_D)
    rect(d, 8, 6, 1, 3, GOLD_D)
    rect(d, 6, 7, 2, 1, GOLD_D)
    rect(d, 9, 9, 2, 1, GOLD_D)
    px(d, 8, 10, GOLD_D)
    # moss
    px(d, 4, 11, rgb("#3b5236"))
    px(d, 4, 12, rgb("#2c3f2a"))
    px(d, 11, 8, rgb("#33472f"))
    px(d, 10, 13, rgb("#2c3f2a"))
    # crack
    d.line([(6, 4), (6, 6)], fill=rgb("#232a23"))
    return img


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    bg = draw_background()
    char = draw_character()
    prop = draw_prop()
    bg.save(ASSETS / "bg.png")
    char.save(ASSETS / "char.png")
    prop.save(ASSETS / "prop.png")
    print("wrote", ASSETS / "bg.png", bg.size)
    print("wrote", ASSETS / "char.png", char.size)
    print("wrote", ASSETS / "prop.png", prop.size)


if __name__ == "__main__":
    main()
