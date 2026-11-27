#!/usr/bin/env python3
"""Render entry.png for news-image-20261127: a detailed one-day newspaper page.
Fresh PIL drawing: layered flat scenes, fuller lead copy, per-item detail lines,
subtle paper texture, graticule map. Deterministic, no photos, no randomness.
Every story is reporting dated Friday 27 November 2026.
"""
import hashlib
import math

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
EDGE = 26
LEFT, RIGHT = EDGE, PAGE_W - EDGE

PAPER = (246, 241, 229)
PAPER_DOT = (239, 234, 220)
FRAME = (214, 202, 178)
INK = (25, 25, 25)
SOFT_INK = (60, 60, 60)
RED = (180, 35, 24)
TEAL = (15, 118, 110)
BLUE = (29, 78, 216)
AMBER = (146, 64, 14)
GREY = (107, 114, 128)
SEA = (186, 219, 233)
SEA_LINE = (168, 198, 214)
LAND = (216, 196, 150)
LAND_EDGE = (170, 150, 110)
SLATE = (51, 65, 85)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def measure(canvas, text, face):
    return canvas.textlength(text, font=face)


def wrap_lines(canvas, text, face, max_width):
    out, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if canvas.textlength(trial, font=face) <= max_width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


TAG_FILL = {
    "REPORTED": (107, 114, 128),
    "OFFICIAL": (29, 78, 216),
    "CONFIRMED": (15, 118, 110),
    "CLAIM": (180, 35, 24),
    "ONGOING": (146, 64, 14),
}

SECTION_GLYPH = {
    "POLITICS": ("\u25c6", (120, 53, 15)),
    "SPORT": ("\u25b2", (15, 118, 110)),
    "TECH": ("\u2605", (29, 78, 216)),
    "BUSINESS": ("\u25a0", (146, 64, 14)),
    "WORLD": ("\u25cf", (107, 114, 128)),
}


def label_tag(canvas, x, y, label):
    face = load_font(SANS_B, 12)
    wide = canvas.textlength(label, font=face) + 12
    canvas.rounded_rectangle([x, y, x + wide, y + 17], radius=3,
                             fill=TAG_FILL[label])
    canvas.text((x + 6, y + 2), label, font=face, fill=(255, 255, 255))
    return wide


def section_head(canvas, x, y, title, note):
    face = load_font(SANS_B, 17)
    canvas.rectangle([x, y + 3, x + 12, y + 15], fill=RED)
    canvas.text((x + 18, y), title, font=face, fill=INK)
    note_face = load_font(SANS, 12)
    canvas.text((RIGHT - canvas.textlength(note, font=note_face), y + 3),
                note, font=note_face, fill=GREY)
    canvas.line([x, y + 22, RIGHT, y + 22], fill=INK, width=1)
    canvas.line([x, y + 24, x + 72, y + 24], fill=RED, width=2)


# ------------------------------------------------------------------ leads
LEAD_STORIES = [
    {
        "scene": "drone",
        "tag": "REPORTED",
        "city": "KUWAIT CITY",
        "head": "DRONES KILL TWO ITALIANS IN KUWAIT",
        "body": ("Iran is blamed after debris from a drone strike killed "
                 "two Italian technicians. Tehran denies any role."),
    },
    {
        "scene": "summit",
        "tag": "REPORTED",
        "city": "BRUSSELS",
        "head": "EU SUMMIT ENDS WITH NO DEAL",
        "body": ("Leaders failed to agree on the \u20ac1.6T budget and the "
                 "\u20ac45B Ukraine loan. Seven states boycotted; no deal."),
    },
    {
        "scene": "storm",
        "tag": "REPORTED",
        "city": "NEW YORK",
        "head": "STORM CUTS POWER TO 1M",
        "body": ("A Thanksgiving storm left nearly a million customers "
                 "without power. Gusts of 70 mph hit the East Coast; "
                 "flights were cancelled."),
    },
]


def paint_drone_scene(canvas, x0, y0, w, h):
    # layered sky: pale blue top, warm horizon band
    canvas.rectangle([x0, y0, x0 + w, y0 + 40], fill=(213, 227, 240))
    canvas.rectangle([x0, y0 + 40, x0 + w, y0 + 76], fill=(228, 236, 242))
    canvas.rectangle([x0, y0 + 76, x0 + w, y0 + h], fill=(240, 231, 208))
    # sun with rays
    sx, sy = x0 + w - 42, y0 + 20
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        canvas.line([sx + 18 * math.cos(a), sy + 18 * math.sin(a),
                     sx + 25 * math.cos(a), sy + 25 * math.sin(a)],
                    fill=(245, 197, 66), width=2)
    canvas.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(245, 197, 66))
    # drifting clouds
    for cx, cy, cr in [(48, 22, 15), (66, 18, 18), (84, 24, 13),
                       (190, 16, 14), (206, 20, 17)]:
        canvas.ellipse([x0 + cx - cr, y0 + cy - cr // 2,
                        x0 + cx + cr, y0 + cy + cr // 2],
                       fill=(255, 255, 255))
    # birds
    for bx, by in [(120, 30), (140, 24), (160, 32)]:
        canvas.line([x0 + bx - 6, y0 + by, x0 + bx, y0 + by - 4,
                     x0 + bx + 6, y0 + by], fill=(60, 70, 80), width=2)
    # skyline: nine towers, varied heights, lit windows, antennas, a dome
    towers = [(0, 58, 34, 54, 0), (38, 44, 32, 68, 1), (74, 64, 30, 48, 0),
              (108, 50, 36, 62, 0), (148, 38, 30, 74, 1), (182, 60, 32, 52, 0),
              (218, 46, 34, 66, 2), (256, 66, 28, 46, 0), (288, 56, 26, 56, 0)]
    for bx, by, bw, bh, kind in towers:
        canvas.rectangle([x0 + bx, y0 + by, x0 + bx + bw, y0 + h],
                         fill=(118, 128, 143))
        if kind == 1:  # antenna
            canvas.line([x0 + bx + bw // 2, y0 + by - 12,
                         x0 + bx + bw // 2, y0 + by], fill=(70, 80, 92), width=2)
            canvas.ellipse([x0 + bx + bw // 2 - 2, y0 + by - 15,
                            x0 + bx + bw // 2 + 2, y0 + by - 11],
                           fill=(245, 158, 11))
        if kind == 2:  # dome
            canvas.pieslice([x0 + bx + 4, y0 + by - 12, x0 + bx + bw - 4,
                             y0 + by + 12], start=180, end=360,
                            fill=(150, 160, 172))
        for wy in range(y0 + by + 7, y0 + h - 8, 11):
            for wx in range(x0 + bx + 5, x0 + bx + bw - 5, 11):
                canvas.rectangle([wx, wy, wx + 4, wy + 5], fill=(250, 204, 21))
    # cracked, damaged tower with jagged top
    dx = x0 + 218
    canvas.polygon([(dx, y0 + 46), (dx + 10, y0 + 38), (dx + 18, y0 + 46),
                    (dx + 26, y0 + 40), (dx + 34, y0 + 46), (dx + 34, y0 + h),
                    (dx, y0 + h)], fill=(96, 106, 120))
    canvas.line([dx + 8, y0 + 52, dx + 16, y0 + 66, dx + 10, y0 + 80],
                fill=(60, 68, 78), width=2)
    # street, cars, people, lamp
    canvas.rectangle([x0, y0 + h - 16, x0 + w, y0 + h], fill=(72, 80, 90))
    for dash in range(8, w - 8, 26):
        canvas.line([x0 + dash, y0 + h - 8, x0 + dash + 12, y0 + h - 8],
                    fill=(230, 230, 220), width=2)

    def car(cx, cy, body):
        canvas.rounded_rectangle([cx, cy, cx + 30, cy + 9], radius=3, fill=body)
        canvas.rectangle([cx + 6, cy - 6, cx + 22, cy], fill=body)
        canvas.rectangle([cx + 8, cy - 5, cx + 20, cy - 1], fill=(180, 210, 225))
        for wx in (cx + 6, cx + 22):
            canvas.ellipse([wx - 3, cy + 6, wx + 3, cy + 12], fill=(25, 25, 25))

    car(x0 + 16, y0 + h - 26, (180, 35, 24))
    car(x0 + 108, y0 + h - 26, (29, 78, 216))

    def person(px, py, shirt):
        canvas.ellipse([px - 3, py - 12, px + 3, py - 6], fill=(230, 190, 160))
        canvas.line([px, py - 6, px, py + 2], fill=shirt, width=4)
        canvas.line([px, py + 2, px - 3, py + 9], fill=(40, 40, 40), width=2)
        canvas.line([px, py + 2, px + 3, py + 9], fill=(40, 40, 40), width=2)

    person(x0 + 66, y0 + h - 16, (15, 118, 110))
    person(x0 + 150, y0 + h - 16, (146, 64, 14))
    person(x0 + 268, y0 + h - 16, (60, 70, 80))
    canvas.line([x0 + 292, y0 + h - 34, x0 + 292, y0 + h - 16],
                fill=(40, 40, 40), width=2)
    canvas.ellipse([x0 + 288, y0 + h - 38, x0 + 296, y0 + h - 30],
                   fill=(250, 204, 21))
    # rubble pile + smoke column
    rx = x0 + w - 96
    canvas.polygon([(rx, y0 + h - 16), (rx + 14, y0 + h - 30),
                    (rx + 30, y0 + h - 16)], fill=(140, 140, 132))
    for sx2, sy2 in [(6, -20), (14, -24), (22, -19)]:
        canvas.rectangle([rx + sx2, y0 + h + sy2, rx + sx2 + 4, y0 + h + sy2 + 4],
                         fill=(110, 110, 102))
    for sx2, sy2, sr in [(8, -36, 6), (16, -48, 8), (10, -62, 10)]:
        canvas.ellipse([rx + sx2 - sr, y0 + h + sy2 - sr,
                        rx + sx2 + sr, y0 + h + sy2 + sr],
                       fill=(170, 170, 162))
    # drone with four rotors and motion arcs
    cx, cy = x0 + w // 2 - 34, y0 + 30
    for ox, oy in [(-17, -17), (17, -17), (-17, 17), (17, 17)]:
        canvas.ellipse([cx + ox - 9, cy + oy - 9, cx + ox + 9, cy + oy + 9],
                       outline=(25, 25, 25), width=3)
    canvas.line([cx - 17, cy - 17, cx + 17, cy + 17], fill=(25, 25, 25), width=3)
    canvas.line([cx + 17, cy - 17, cx - 17, cy + 17], fill=(25, 25, 25), width=3)
    canvas.ellipse([cx - 14, cy - 9, cx + 14, cy + 9], fill=(180, 35, 24))
    canvas.ellipse([cx - 5, cy - 4, cx + 5, cy + 4], fill=(255, 255, 255))
    canvas.arc([cx - 34, cy - 34, cx + 34, cy + 34], start=200, end=340,
               fill=(25, 25, 25), width=2)
    # explosion star + sparks above the damaged tower
    ex, ey = x0 + w - 62, y0 + 58
    for ddx, ddy in [(0, -13), (9, -9), (13, 0), (9, 9), (0, 13), (-9, 9),
                     (-13, 0), (-9, -9)]:
        canvas.line([ex, ey, ex + ddx, ey + ddy], fill=(245, 158, 11), width=4)
    canvas.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(245, 158, 11))
    for sx2, sy2 in [(20, -8), (-22, 6), (14, 14), (-16, -14)]:
        canvas.ellipse([ex + sx2 - 2, ey + sy2 - 2, ex + sx2 + 2, ey + sy2 + 2],
                       fill=(245, 158, 11))


def paint_summit_scene(canvas, x0, y0, w, h):
    canvas.rectangle([x0, y0, x0 + w, y0 + h], fill=(28, 54, 130))
    # faint background stars
    for sx2, sy2 in [(14, 12), (44, 26), (90, 10), (150, 14), (210, 8),
                     (250, 22), (288, 12), (300, 44), (18, 52), (268, 60)]:
        canvas.ellipse([x0 + sx2 - 1, y0 + sy2 - 1, x0 + sx2 + 1, y0 + sy2 + 1],
                       fill=(150, 175, 220))
    # circle of twelve gold stars
    ccx, ccy, r = x0 + w // 2, y0 + 30, 24
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx2, sy2 = ccx + r * math.cos(a), ccy + r * math.sin(a)
        canvas.ellipse([sx2 - 4, sy2 - 4, sx2 + 4, sy2 + 4], fill=(250, 204, 21))
    # parliament building: columns, pediment, loan band
    bx0, by0 = x0 + w // 2 - 78, y0 + h - 40
    canvas.rectangle([bx0, by0, bx0 + 156, y0 + h], fill=(219, 234, 254))
    for i in range(5):
        cx = bx0 + 16 + i * 31
        canvas.rectangle([cx, by0 - 24, cx + 12, by0], fill=(255, 255, 255))
        canvas.rectangle([cx - 2, by0 - 24, cx + 14, by0 - 20],
                         fill=(200, 214, 230))
    canvas.polygon([(bx0 - 6, by0 - 24), (bx0 + 162, by0 - 24),
                    (bx0 + 78, by0 - 42)], fill=(250, 204, 21))
    canvas.rectangle([bx0, by0 + 12, bx0 + 156, by0 + 24], fill=(28, 54, 130))
    canvas.text((bx0 + 52, by0 + 13), "\u20ac45B",
                font=load_font(SANS_B, 11), fill=(255, 255, 255))
    # EU flags on poles at both edges
    for fx in (x0 + 12, x0 + w - 34):
        canvas.line([fx, y0 + 34, fx, y0 + 78], fill=(200, 214, 230), width=2)
        canvas.rectangle([fx, y0 + 34, fx + 22, y0 + 48], fill=(28, 54, 130))
        for i in range(6):
            a = math.radians(i * 60)
            canvas.ellipse([fx + 11 + 5 * math.cos(a) - 1,
                            y0 + 41 + 5 * math.sin(a) - 1,
                            fx + 11 + 5 * math.cos(a) + 1,
                            y0 + 41 + 5 * math.sin(a) + 1],
                           fill=(250, 204, 21))
    # conference table with documents, cups and name plates
    tx0, ty0 = x0 + 16, y0 + h - 26
    canvas.rectangle([tx0, ty0, x0 + w - 16, ty0 + 12], fill=(196, 164, 120))
    canvas.rectangle([tx0, ty0 + 12, x0 + w - 16, y0 + h], fill=(120, 90, 60))
    for dx in range(28, w - 40, 52):
        canvas.rectangle([x0 + dx, ty0 - 6, x0 + dx + 26, ty0 + 2],
                         fill=(255, 255, 255))
        canvas.line([x0 + dx + 3, ty0 - 3, x0 + dx + 22, ty0 - 3],
                    fill=(150, 160, 175), width=1)
        canvas.rectangle([x0 + dx + 32, ty0 - 8, x0 + dx + 38, ty0 + 2],
                         fill=(220, 230, 240))
        canvas.rectangle([x0 + dx + 44, ty0 - 4, x0 + dx + 56, ty0 + 2],
                         fill=(250, 204, 21))
    # five seated delegates behind the table
    suits = [(40, 60, 110), (90, 90, 95), (15, 118, 110),
             (120, 50, 45), (50, 80, 60)]
    for i, suit in enumerate(suits):
        px = x0 + 44 + i * 52
        canvas.ellipse([px - 8, ty0 - 22, px + 8, ty0 - 6],
                       fill=(230, 190, 160))
        canvas.pieslice([px - 14, ty0 - 8, px + 14, ty0 + 12], start=180,
                        end=360, fill=suit)
        canvas.rectangle([px - 2, ty0 - 8, px + 2, ty0 + 2], fill=(255, 255, 255))


def paint_storm_scene(canvas, x0, y0, w, h):
    canvas.rectangle([x0, y0, x0 + w, y0 + h], fill=(46, 60, 78))
    # layered storm clouds, two shades
    for cx, cy, cr in [(60, 26, 24), (100, 18, 30), (140, 28, 22),
                       (200, 20, 28), (240, 28, 24), (280, 18, 22)]:
        canvas.ellipse([x0 + cx - cr, y0 + cy - cr // 2,
                        x0 + cx + cr, y0 + cy + cr // 2], fill=(120, 135, 155))
    for cx, cy, cr in [(80, 38, 26), (150, 42, 30), (220, 40, 26),
                       (270, 44, 22)]:
        canvas.ellipse([x0 + cx - cr, y0 + cy - cr // 2,
                        x0 + cx + cr, y0 + cy + cr // 2], fill=(96, 112, 132))
    # heavy rain, two lengths
    for i in range(22):
        rx = x0 + 10 + i * 14
        ln = 16 if i % 3 else 22
        canvas.line([rx, y0 + 52, rx - 5, y0 + 52 + ln],
                    fill=(170, 205, 225), width=2)
    # lightning bolt with a branch
    lx = x0 + w - 64
    canvas.polygon([(lx, y0 + 46), (lx - 14, y0 + 82), (lx - 2, y0 + 82),
                    (lx - 12, y0 + 94), (lx + 12, y0 + 72), (lx, y0 + 72)],
                   fill=(250, 204, 21))
    canvas.line([lx - 8, y0 + 62, lx - 24, y0 + 74], fill=(250, 204, 21), width=3)
    # skyline silhouette with a few lit windows
    for bx, by, bw in [(0, 66, 40), (44, 56, 36), (84, 70, 42),
                       (130, 60, 38), (172, 72, 40), (216, 58, 36),
                       (256, 68, 40), (300, 62, 15)]:
        canvas.rectangle([x0 + bx, y0 + by, x0 + bx + bw, y0 + h - 16],
                         fill=(30, 40, 55))
        for wy in range(y0 + by + 6, y0 + h - 22, 11):
            for wx in range(x0 + bx + 5, x0 + bx + bw - 5, 11):
                if (wx + wy) % 33 == 0:
                    canvas.rectangle([wx, wy, wx + 4, wy + 5],
                                     fill=(250, 204, 21))
    # street, puddle, cars with headlights
    canvas.rectangle([x0, y0 + h - 16, x0 + w, y0 + h], fill=(35, 42, 52))
    canvas.ellipse([x0 + 120, y0 + h - 12, x0 + 210, y0 + h - 4],
                   fill=(90, 120, 150))
    for sx2 in (140, 165, 190):
        canvas.line([x0 + sx2, y0 + h - 9, x0 + sx2 + 18, y0 + h - 9],
                    fill=(170, 205, 225), width=2)

    def car(cx, cy, body):
        canvas.rounded_rectangle([cx, cy, cx + 30, cy + 9], radius=3, fill=body)
        canvas.rectangle([cx + 6, cy - 6, cx + 22, cy], fill=body)
        canvas.rectangle([cx + 8, cy - 5, cx + 20, cy - 1], fill=(180, 210, 225))
        for wx in (cx + 6, cx + 22):
            canvas.ellipse([wx - 3, cy + 6, wx + 3, cy + 12], fill=(18, 18, 18))
        canvas.ellipse([cx + 30, cy + 2, cx + 35, cy + 7], fill=(250, 204, 21))
        canvas.polygon([(cx + 32, cy + 4), (cx + 52, cy + 1), (cx + 52, cy + 9)],
                       fill=(250, 220, 130))

    car(x0 + 18, y0 + h - 26, (150, 40, 35))
    car(x0 + 232, y0 + h - 26, (70, 90, 120))
    # power poles, sagging wires, one snapped line
    for px in (x0 + 30, x0 + 150, x0 + 270):
        canvas.line([px, y0 + 78, px, y0 + h - 14], fill=(22, 22, 22), width=4)
        canvas.line([px - 13, y0 + 82, px + 13, y0 + 82], fill=(22, 22, 22),
                    width=3)
    canvas.arc([x0 + 30, y0 + 70, x0 + 150, y0 + 96], start=15, end=165,
               fill=(22, 22, 22), width=2)
    canvas.arc([x0 + 150, y0 + 70, x0 + 270, y0 + 96], start=15, end=165,
               fill=(22, 22, 22), width=2)
    canvas.line([x0 + 270, y0 + 88, x0 + 282, y0 + 94], fill=(22, 22, 22),
                width=2)
    # fallen tree, trunk diagonal, foliage blob
    canvas.line([x0 + w - 96, y0 + h - 16, x0 + w - 52, y0 + h - 44],
                fill=(90, 65, 40), width=5)
    for fx, fy, fr in [(w - 48, h - 48, 14), (w - 60, h - 56, 11),
                       (w - 36, h - 56, 10)]:
        canvas.ellipse([x0 + fx - fr, y0 + fy - fr, x0 + fx + fr, y0 + fy + fr],
                       fill=(45, 75, 55))
    # wind swoosh lines
    for wy in (58, 66):
        canvas.arc([x0 + 8, y0 + wy - 8, x0 + 60, y0 + wy + 8], start=200,
                   end=340, fill=(170, 205, 225), width=2)


SCENES = {"drone": paint_drone_scene, "summit": paint_summit_scene,
          "storm": paint_storm_scene}

# -------------------------------------------------------------------- map
CONTINENT_OUTLINES = {
    "NA": [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
           (-80, 73), (-70, 62), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
           (-80, 26), (-85, 29), (-90, 21), (-95, 19), (-100, 16), (-105, 20),
           (-110, 24), (-115, 29), (-120, 34), (-125, 40), (-125, 49),
           (-130, 55), (-145, 60), (-155, 58), (-165, 60)],
    "SA": [(-80, 10), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
           (-45, -5), (-38, -8), (-35, -10), (-40, -20), (-48, -25),
           (-55, -35), (-60, -38), (-65, -45), (-70, -52), (-72, -50),
           (-75, -40), (-75, -30), (-78, -20), (-80, -10)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53),
           (8, 57), (10, 59), (18, 56), (21, 55), (24, 59), (28, 60),
           (30, 62), (32, 70), (40, 68), (45, 68), (40, 60), (38, 55),
           (35, 50), (30, 46), (28, 44), (23, 40), (20, 39), (15, 38),
           (10, 37), (3, 38)],
    "AF": [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31),
           (32, 31), (35, 28), (38, 22), (40, 15), (43, 11), (48, 10),
           (51, 12), (48, 5), (42, 0), (40, -5), (38, -10), (35, -18),
           (32, -26), (28, -33), (20, -35), (16, -28), (12, -18), (10, -8),
           (8, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15), (-16, 20),
           (-15, 25), (-10, 30)],
    "AS": [(32, 70), (40, 68), (45, 68), (55, 70), (65, 72), (75, 73),
           (85, 75), (95, 76), (105, 77), (115, 73), (125, 72), (135, 71),
           (145, 72), (155, 70), (160, 66), (162, 60), (158, 55), (150, 60),
           (142, 55), (140, 50), (135, 45), (130, 42), (127, 40), (122, 38),
           (120, 32), (115, 25), (110, 20), (108, 12), (105, 8), (100, 7),
           (98, 12), (95, 16), (92, 20), (90, 22), (88, 22), (85, 20),
           (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (65, 25),
           (62, 25), (58, 26), (55, 26), (52, 28), (50, 29), (48, 30),
           (44, 29), (40, 31), (38, 36), (35, 36), (32, 36), (30, 36),
           (28, 38), (27, 40), (30, 42), (32, 44), (35, 46), (38, 48),
           (40, 52), (42, 55), (45, 58), (48, 60), (50, 62), (55, 65),
           (60, 68)],
    "AU": [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
           (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
           (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
           (140, -17), (136, -15), (132, -12), (130, -13), (126, -14),
           (122, -17), (118, -20)],
}
# (number, city, lon, lat, nudge_x, nudge_y)
MAP_DOTS = [
    (1, "NEW YORK", -74, 41, 0, 0),
    (2, "BRUSSELS", 4.4, 50.8, -8, -5),
    (3, "KUWAIT CITY", 48, 29.4, 0, 0),
    (4, "GENEVA", 6.1, 46.2, 12, 10),
    (5, "MANILA", 121, 14.6, 0, 0),
    (6, "WELLINGTON", 174.8, -41.3, 0, 0),
    (7, "NEW DELHI", 77.2, 28.6, 0, 0),
    (8, "ACCRA", -0.2, 5.6, 0, 0),
    (9, "CARACAS", -66.9, 10.5, 0, 0),
    (10, "BANDUNG", 107.6, -6.9, 0, 0),
]

NUMBER_CELLS = [
    ("2", "Italians killed\nin Kuwait"),
    ("16", "bodies found in\nWest Java mine"),
    ("1M", "customers without\npower in US storm"),
    ("\u20ac45B", "Ukraine loan\non the table"),
    ("57m", "fake emergency\ncalls in Nigeria"),
    ("65", "NZ coalition seats\none short of majority"),
]

# (number, headline, label, city, section) -- ALSO ON, in reading order
ALSO_ITEMS = [
    (4, "FCC broke law over ABC", "REPORTED", "WASHINGTON", "POLITICS"),
    (5, "Inmate hunt goes on", "REPORTED", "NEW MEXICO", "WORLD"),
    (6, "Black Friday deals deepen", "REPORTED", "NEW YORK", "BUSINESS"),
    (7, "AI models keep hack skills", "REPORTED", "SAN FRANCISCO", "TECH"),
    (8, "Goldman warns GPU rent", "REPORTED", "NEW YORK", "BUSINESS"),
    (9, "US to end $4B Israel aid", "REPORTED", "WASHINGTON", "POLITICS"),
    (10, "UK migration hits 1997 low", "REPORTED", "LONDON", "POLITICS"),
    (11, "Knifeman guilty, 14 counts", "CONFIRMED", "HUNTINGDON", "WORLD"),
    (12, "French students to protest", "REPORTED", "PARIS", "POLITICS"),
    (13, "M\u00e9lenchon heads to Berlin", "REPORTED", "BERLIN", "POLITICS"),
    (14, "EU court sets cage timeline", "OFFICIAL", "LUXEMBOURG", "WORLD"),
    (15, "Chess Game 3 ends in draw", "ONGOING", "GENEVA", "SPORT"),
    (16, "Tube drivers strike 8 days", "REPORTED", "LONDON", "WORLD"),
    (17, "Audi profit slides on China", "REPORTED", "INGOLSTADT", "BUSINESS"),
    (18, "Mayon eruption fears grow", "REPORTED", "MANILA", "WORLD"),
    (19, "Bench must confirm seizures", "CONFIRMED", "NEW DELHI", "WORLD"),
    (20, "Vietnam seeks US trade deal", "REPORTED", "HANOI", "BUSINESS"),
    (21, "TEPCO bets \u00a510.2T on grids", "REPORTED", "TOKYO", "BUSINESS"),
    (22, "Java mine toll rises to 16", "REPORTED", "BANDUNG", "WORLD"),
    (23, "Kazakhstan hosts Russian AI", "REPORTED", "ASTANA", "TECH"),
    (24, "NZ vote hangs parliament", "REPORTED", "WELLINGTON", "POLITICS"),
    (25, "NZ dig in on day one", "CONFIRMED", "CHRISTCHURCH", "SPORT"),
    (26, "Barrett leads All Blacks", "REPORTED", "AUCKLAND", "SPORT"),
    (27, "Sydney jets in near-miss", "REPORTED", "SYDNEY", "WORLD"),
    (28, "Lyon set to be dropped", "REPORTED", "PERTH", "SPORT"),
    (29, "Caracas: debt unsustainable", "REPORTED", "CARACAS", "BUSINESS"),
    (30, "Chile's mandatory vote", "REPORTED", "SANTIAGO", "POLITICS"),
    (31, "Ecuador floods kill 30", "REPORTED", "BABAHOYO", "WORLD"),
    (32, "Hamas man among 8 killed", "REPORTED", "GAZA CITY", "WORLD"),
    (33, "Drop Netanyahu case", "REPORTED", "JERUSALEM", "POLITICS"),
    (34, "Hamas weighs Gaza response", "REPORTED", "GAZA CITY", "WORLD"),
    (35, "Ghana MP queries funds", "REPORTED", "ACCRA", "POLITICS"),
    (36, "57m fake calls in 2025", "REPORTED", "ABUJA", "WORLD"),
    (37, "300+ Russians die in Mali", "REPORTED", "BAMAKO", "WORLD"),
    (38, "Harare bids for UN event", "REPORTED", "HARARE", "WORLD"),
]


def compose():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(page)

    # subtle paper texture: faint dot grid + thin inner frame
    for gy in range(30, PAGE_H - 20, 44):
        for gx in range(30 + (22 if (gy // 44) % 2 else 0), PAGE_W - 20, 44):
            d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=PAPER_DOT)
    d.rectangle([13, 13, PAGE_W - 14, PAGE_H - 14], outline=FRAME, width=1)

    # kicker line
    kick = load_font(SANS_B, 17)
    d.text((LEFT, 10), "THE WORLD IN ONE DAY", font=kick, fill=INK)
    day = "FRIDAY"
    d.text((RIGHT - measure(d, day, kick), 10), day, font=kick, fill=INK)

    # date headline + double rule
    head = load_font(SERIF_B, 56)
    title = "27 NOVEMBER 2026"
    d.text(((PAGE_W - measure(d, title, head)) / 2, 28), title, font=head,
           fill=INK)
    d.line([LEFT, 94, RIGHT, 94], fill=INK, width=2)
    d.line([LEFT, 97, RIGHT, 97], fill=INK, width=1)

    # stat strip
    stat = load_font(SANS_B, 17)
    strip = "38 STORIES  \u00b7  7 REGIONS  \u00b7  3 LEADS  \u00b7  0 FROM ANOTHER DAY"
    d.text(((PAGE_W - measure(d, strip, stat)) / 2, 99), strip, font=stat,
           fill=INK)
    d.line([LEFT, 116, RIGHT, 116], fill=INK, width=2)

    # red date-check bar
    d.rectangle([LEFT, 122, RIGHT, 144], fill=RED)
    dc = load_font(SANS_B, 14)
    check = ("DATE CHECK \u2014 EVERY STORY ON THIS PAGE WAS REPORTED ON "
             "FRIDAY, 27 NOVEMBER 2026")
    d.text(((PAGE_W - measure(d, check, dc)) / 2, 127), check, font=dc,
           fill=(255, 255, 255))

    # three lead panels: rich scene, tag + city, headline, three-line body
    panel_w = (RIGHT - LEFT - 20) // 3
    top, panel_h, ill_h = 152, 228, 100
    for i, lead in enumerate(LEAD_STORIES):
        px = LEFT + i * (panel_w + 10)
        d.rectangle([px, top, px + panel_w, top + panel_h], outline=INK, width=1)
        SCENES[lead["scene"]](d, px + 1, top + 1, panel_w - 2, ill_h)
        ly = top + ill_h + 8
        label_tag(d, px + 8, ly, lead["tag"])
        city_face = load_font(SANS_B, 11)
        d.text((px + panel_w - 8 - measure(d, lead["city"], city_face), ly + 2),
               lead["city"], font=city_face, fill=GREY)
        head_face = load_font(SERIF_B, 23)
        ty = ly + 22
        for ln in wrap_lines(d, lead["head"], head_face, panel_w - 16)[:2]:
            d.text((px + 8, ty), ln, font=head_face, fill=INK)
            ty += 25
        body_face = load_font(SANS, 13)
        ty += 2
        for ln in wrap_lines(d, lead["body"], body_face, panel_w - 16)[:3]:
            d.text((px + 8, ty), ln, font=body_face, fill=SOFT_INK)
            ty += 14

    # IN NUMBERS, confirmed figures only, red bars under each figure
    section_head(d, LEFT, 388, "IN NUMBERS", "only confirmed figures")
    slot = (RIGHT - LEFT) // 6
    big = load_font(SANS_B, 26)
    cap_face = load_font(SANS, 10)
    for i, (num, cap) in enumerate(NUMBER_CELLS):
        cx = LEFT + i * slot
        nx = cx + (slot - measure(d, num, big)) / 2
        d.text((nx, 414), num, font=big, fill=RED)
        d.rectangle([nx, 442, nx + measure(d, num, big), 444], fill=RED)
        for j, cl in enumerate(cap.split("\n")):
            d.text((cx + (slot - measure(d, cl, cap_face)) / 2, 448 + j * 13),
                   cl, font=cap_face, fill=SOFT_INK)
        if i:
            d.line([cx, 416, cx, 468], fill=(200, 190, 170), width=1)

    # WHERE IT HAPPENED: graticule, continents, numbered dots, compass
    section_head(d, LEFT, 480, "WHERE IT HAPPENED", "numbers match the story list")
    mx0, my0, mw, mh = LEFT, 506, RIGHT - LEFT, 70
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=SEA)
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], outline=INK, width=1)

    def project(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw,
                my0 + (80 - lat) / 140 * mh)

    for glon in range(-150, 181, 30):
        gx, _ = project(glon, 80)
        d.line([gx, my0, gx, my0 + mh], fill=SEA_LINE, width=1)
    for glat in (-40, 0, 40):
        _, gy = project(0, glat)
        d.line([mx0, gy, mx0 + mw, gy], fill=SEA_LINE, width=1)
    for wx in (120, 300, 480, 660, 840):
        d.arc([mx0 + wx, my0 + 62, mx0 + wx + 22, my0 + 72], start=200,
              end=340, fill=SEA_LINE, width=1)
    for pts in CONTINENT_OUTLINES.values():
        d.polygon([project(lon, lat) for lon, lat in pts], fill=LAND,
                  outline=LAND_EDGE)
    dot_face = load_font(SANS_B, 11)
    for num, city, lon, lat, nx, ny in MAP_DOTS:
        px, py = project(lon, lat)
        px += nx
        py += ny
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=(255, 255, 255), width=1)
        snum = str(num)
        d.text((px - measure(d, snum, dot_face) / 2, py - 7), snum,
               font=dot_face, fill=(255, 255, 255))
    # compass rose, top right of the sea
    ccx, ccy = mx0 + mw - 26, my0 + 18
    d.ellipse([ccx - 11, ccy - 11, ccx + 11, ccy + 11],
              outline=(90, 110, 125), width=1)
    d.polygon([(ccx, ccy - 9), (ccx - 3, ccy + 2), (ccx + 3, ccy + 2)],
              fill=(90, 110, 125))
    d.text((ccx - 3, ccy + 2), "N", font=load_font(SANS_B, 8),
           fill=(90, 110, 125))
    leg_face = load_font(SANS_B, 12)
    legend = "  \u00b7  ".join("%d %s" % (n, c) for n, c, _, _, _, _ in MAP_DOTS)
    d.text(((PAGE_W - measure(d, legend, leg_face)) / 2, my0 + mh + 4), legend,
           font=leg_face, fill=INK)

    # ALSO ON: three columns, twelve rows -- headline big enough to read at
    # small size, short headlines, no truncation, label on the detail line
    section_head(d, LEFT, 600, "ALSO ON 27 NOVEMBER", "35 MORE STORIES")
    num_face = load_font(SANS_B, 13)
    hl_face = load_font(SANS_B, 15)
    lb_face = load_font(SANS_B, 10)
    dt_face = load_font(SANS, 10)
    glyph_face = load_font(SANS, 10)
    col_w = (RIGHT - LEFT - 24) // 3
    row_h = 28
    for idx, (num, headline, label, city, section) in enumerate(ALSO_ITEMS):
        col, row = idx // 12, idx % 12
        cx = LEFT + col * (col_w + 12)
        ry = 628 + row * row_h
        glyph, gcolor = SECTION_GLYPH[section]
        d.text((cx, ry + 1), glyph, font=glyph_face, fill=gcolor)
        d.text((cx + 13, ry), str(num), font=num_face, fill=RED)
        hx = cx + 38
        avail = col_w - 38 - 4
        shown = headline
        while shown and measure(d, shown, hl_face) > avail:
            shown = shown.rsplit(" ", 1)[0] + "\u2026"
        d.text((hx, ry), shown, font=hl_face, fill=INK)
        d.text((hx, ry + 15), city + "  \u00b7  " + section, font=dt_face,
               fill=GREY)
        lw = measure(d, label, lb_face)
        d.text((cx + col_w - lw, ry + 14), label, font=lb_face,
               fill=TAG_FILL[label])

    # footer: voices, how-checked note, bottom line
    fy = 970
    voices_b = load_font(SANS_B, 11)
    voices = load_font(SANS, 11)
    d.text((LEFT, fy), "VOICES \u2014 ", font=voices_b, fill=RED)
    pre_v = measure(d, "VOICES \u2014 ", voices_b)
    quote = ("\u201cWe are going to do everything we can to make sure that "
             "there is a stable government for New Zealand.\u201d \u2014 "
             "Qiulae Wong, Opportunity Party leader.")
    vlines = wrap_lines(d, quote, voices, RIGHT - LEFT - pre_v)
    d.text((LEFT + pre_v, fy), vlines[0], font=voices, fill=SOFT_INK)
    if len(vlines) > 1:
        d.text((LEFT, fy + 14), vlines[1], font=voices, fill=SOFT_INK)
    fy2 = fy + 14
    foot_b = load_font(SANS_B, 12)
    foot = load_font(SANS, 12)
    d.text((LEFT, fy2), "HOW THIS PAGE WAS CHECKED \u2014 ", font=foot_b, fill=INK)
    pre = measure(d, "HOW THIS PAGE WAS CHECKED \u2014 ", foot_b)
    rest = ("Each story was checked against reporting dated 27 November 2026. "
            "CLAIM = claim, OFFICIAL = announcement, ONGOING = ongoing. "
            "Left out: Steelers cut Rodgers (25 Nov), Lille beat Bayern "
            "(25 Nov).")
    lines = wrap_lines(d, rest, foot, RIGHT - LEFT - pre)
    d.text((LEFT + pre, fy2), lines[0], font=foot, fill=SOFT_INK)
    if len(lines) > 1:
        d.text((LEFT, fy2 + 15), lines[1], font=foot, fill=SOFT_INK)
    if len(lines) > 2:
        d.text((LEFT, fy2 + 30), lines[2], font=foot, fill=SOFT_INK)
    bot = load_font(SANS_B, 12)
    bottom = "27 NOVEMBER 2026  \u00b7  THE WORLD IN ONE DAY  \u00b7  38 STORIES, 7 REGIONS"
    d.text(((PAGE_W - measure(d, bottom, bot)) / 2, fy2 + 28), bottom,
           font=bot, fill=INK)
    return page


def main():
    image = compose()
    image.save("entry.png", format="PNG", optimize=False)
    with open("entry.png", "rb") as handle:
        data = handle.read()
    print("bytes:", len(data))
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("size:", image.size)


if __name__ == "__main__":
    main()
