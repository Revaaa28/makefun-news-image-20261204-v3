#!/usr/bin/env python3
"""Render the ni1204 v3 poster: 'The World in One Day' for Friday 4 December 2026.

Draws a 1024x1024 newspaper-style poster with Pillow at native resolution
(flat fills only, no supersampling) and writes entry.png next to this file.
main.py is a stdlib-only copier; this renderer runs locally, never in the
grader. Every text block is measured while drawing; any overflow is
collected in WARNINGS and printed at the end so copy can be trimmed.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")

W = H = 1024

NAVY = (13, 36, 64)
NAVY2 = (22, 52, 88)
CREAM = (243, 234, 216)
PAPER = (251, 248, 241)
INK = (22, 28, 40)
GREY = (92, 100, 112)
BORDER = (198, 188, 168)
RED = (176, 32, 40)
GOLD = (198, 146, 38)
TEAL = (22, 106, 100)
GREEN = (30, 122, 70)
CHIP_OFFICIAL = (29, 78, 121)
CHIP_CONFIRMED = (30, 122, 70)
CHIP_REPORTED = (154, 106, 20)

WARNINGS = []


def font(size, bold=False):
    return ImageFont.truetype(F_BOLD if bold else F_REG, size)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s, f, maxw):
    """Greedy word wrap by pixel width. Returns list of lines."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(d, x, y, s, f, fill, maxw, leading, max_lines, label):
    """Draw wrapped text; record a warning if it needs more than max_lines."""
    lines = wrap(d, s, f, maxw)
    if len(lines) > max_lines:
        WARNINGS.append(
            "%s: needs %d lines, has %d (%r)" % (label, len(lines), max_lines, s[:40])
        )
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=f, fill=fill)
    return y + len(lines) * leading


def pill(d, x_right, y, s, f, bg, fg):
    """Right-aligned tag pill; returns its left edge."""
    w = text_w(d, s, f) + 14
    d.rounded_rectangle([x_right - w, y, x_right, y + 19], radius=9, fill=bg)
    d.text((x_right - w + 7, y + 3), s, font=f, fill=fg)
    return x_right - w


def badge(d, x, y, num):
    d.ellipse([x, y, x + 24, y + 24], fill=NAVY, outline=(255, 255, 255), width=2)
    s = str(num)
    f = font(13, bold=True)
    d.text((x + 12 - text_w(d, s, f) / 2, y + 4), s, font=f, fill=(255, 255, 255))


def chip(d, x_right, y, s, bg):
    f = font(9, bold=True)
    w = text_w(d, s, f) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], radius=4, fill=bg)
    d.text((x_right - w + 6, y + 2), s, font=f, fill=(255, 255, 255))
    return x_right - w


# ---------------------------------------------------------------- scenes
# Each scene draws into its own small image (flat shapes only) and is pasted.

def scene_bars(w, h):
    im = Image.new("RGB", (w, h), NAVY2)
    d = ImageDraw.Draw(im)
    base = h - 12
    heights = [0.42, 0.55, 0.38, 0.62, 0.30]
    bw = w // 9
    for i, hf in enumerate(heights):
        x = 14 + i * (bw + 7)
        col = (240, 232, 210) if i < 4 else RED
        d.rectangle([x, base - (h - 26) * hf, x + bw, base], fill=col)
    for xx in range(8, w - 8, 14):
        d.line([xx, 14, xx + 7, 14], fill=(255, 255, 255), width=2)
    d.polygon([(w - 66, 20), (w - 40, 34), (w - 44, 40), (w - 70, 27)], fill=RED)
    d.line([w - 92, 16, w - 46, 36], fill=RED, width=3)
    return im


def scene_drones(w, h):
    im = Image.new("RGB", (w, h), (16, 24, 44))
    d = ImageDraw.Draw(im)
    d.ellipse([w - 52, 10, w - 30, 32], fill=(232, 226, 200))
    for bx, bw_, bh in [(0, 46, 26), (40, 30, 38), (66, 52, 20), (112, 34, 30),
                       (142, 58, 24), (196, 36, 34), (228, 48, 22), (272, 40, 28)]:
        d.rectangle([bx, h - bh, bx + bw_, h], fill=(5, 8, 16))
    for dx, dy, s in [(52, 18, 1.0), (128, 12, 0.8), (206, 22, 1.1), (262, 10, 0.7)]:
        r = 7 * s
        d.line([dx - r, dy - r, dx + r, dy + r], fill=(200, 60, 50), width=2)
        d.line([dx - r, dy + r, dx + r, dy - r], fill=(200, 60, 50), width=2)
        d.ellipse([dx - 3 * s, dy - 3 * s, dx + 3 * s, dy + 3 * s], fill=(220, 220, 220))
    d.line([18, h - 44, 30, h - 70], fill=(120, 130, 145), width=2)
    d.line([30, h - 70, 44, h - 44], fill=(120, 130, 145), width=2)
    d.line([30, h - 70, 30, h - 44], fill=(120, 130, 145), width=2)
    return im


def scene_summit(w, h):
    im = Image.new("RGB", (w, h), (24, 44, 74))
    d = ImageDraw.Draw(im)
    d.pieslice([w // 2 - 95, h - 58, w // 2 + 95, h + 26], 180, 360, fill=(120, 84, 40))
    d.pieslice([w // 2 - 95, h - 58, w // 2 + 95, h + 26], 180, 360, outline=(220, 200, 160), width=2)
    flags = [((117, 201, 235), (245, 245, 245)), ((46, 140, 60), (250, 210, 60)),
             ((245, 245, 245), (60, 90, 170)), ((200, 40, 50), (50, 70, 160))]
    for i, (c1, c2) in enumerate(flags):
        cx = w // 2 - 66 + i * 44
        d.ellipse([cx - 11, 16, cx + 11, 38], fill=c1)
        d.ellipse([cx - 5, 22, cx + 5, 32], fill=c2)
        d.rectangle([cx - 2, 38, cx + 2, h - 40], fill=(200, 190, 170))
    return im


def scene_tents(w, h):
    im = Image.new("RGB", (w, h), (96, 112, 128))
    d = ImageDraw.Draw(im)
    d.rectangle([0, h - 10, w, h], fill=(70, 78, 88))
    for tx, tw_, th, col in [(8, 52, 26, (226, 220, 205)), (52, 40, 20, (198, 190, 175)),
                             (86, 58, 30, (216, 208, 192)), (136, 42, 22, (190, 182, 168))]:
        d.polygon([(tx, h - 10), (tx + tw_ // 2, h - 10 - th), (tx + tw_, h - 10)], fill=col)
        d.polygon([(tx + tw_ // 2 - 6, h - 10), (tx + tw_ // 2, h - 10 - th + 9),
                   (tx + tw_ // 2 + 6, h - 10)], fill=(90, 84, 74))
    for rx in range(6, w, 17):
        d.line([rx, 4, rx - 4, 16], fill=(190, 205, 220), width=1)
    return im


def scene_chess(w, h):
    im = Image.new("RGB", (w, h), (240, 236, 226))
    d = ImageDraw.Draw(im)
    sq = w // 8
    for r in range(3):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([c * sq, r * sq, (c + 1) * sq, (r + 1) * sq], fill=(70, 52, 40))
    for px, col in [(sq * 3, (20, 20, 20)), (sq * 5, (250, 250, 250))]:
        d.polygon([(px + 10, 10), (px + sq // 2, 2), (px + sq - 10, 10)], fill=col)
        d.rectangle([px + 6, 10, px + sq - 6, 15], fill=col)
        d.rectangle([px + 9, 15, px + sq - 9, h - 4], fill=col)
    return im


def scene_f1(w, h):
    im = Image.new("RGB", (w, h), (58, 62, 68))
    d = ImageDraw.Draw(im)
    d.polygon([(0, h), (w // 2, 6), (w // 2 + 34, 6), (w, h)], fill=(40, 42, 46))
    for i in range(5):
        x0 = 8 + i * 8
        d.polygon([(x0, h - 4 - i * 9), (x0 + 16, h - 4 - i * 9),
                   (x0 + 12, h - 12 - i * 9), (x0 + 2, h - 12 - i * 9)],
                  fill=RED if i % 2 == 0 else (245, 245, 245))
        x1 = w - 24 - i * 8
        d.polygon([(x1, h - 4 - i * 9), (x1 + 16, h - 4 - i * 9),
                   (x1 + 14, h - 12 - i * 9), (x1 + 4, h - 12 - i * 9)],
                  fill=(245, 245, 245) if i % 2 == 0 else RED)
    d.ellipse([w - 40, 6, w - 18, 28], fill=(250, 205, 80))
    return im


def scene_rocket(w, h):
    im = Image.new("RGB", (w, h), (240, 160, 70))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 12], fill=(70, 90, 140))
    d.rectangle([0, 12, w, 24], fill=(150, 130, 110))
    cx = w // 2
    d.polygon([(cx - 9, 12), (cx, 2), (cx + 9, 12)], fill=(248, 248, 248))
    d.rectangle([cx - 9, 12, cx + 9, h - 14], fill=(248, 248, 248))
    d.rectangle([cx - 9, 20, cx + 9, 25], fill=(30, 30, 30))
    d.polygon([(cx - 9, h - 14), (cx - 16, h - 4), (cx - 9, h - 4)], fill=RED)
    d.polygon([(cx + 9, h - 14), (cx + 16, h - 4), (cx + 9, h - 4)], fill=RED)
    d.polygon([(cx - 4, h - 4), (cx, h - 1), (cx + 4, h - 4)], fill=(255, 240, 180))
    d.rectangle([cx + 22, 10, cx + 26, h - 4], fill=(90, 90, 90))
    return im


def scene_document(w, h):
    im = Image.new("RGB", (w, h), (238, 230, 214))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 4, w - 30, h - 4], fill=(252, 250, 244), outline=(170, 160, 140))
    for i in range(3):
        d.line([22, 14 + i * 9, w - 42, 14 + i * 9], fill=(150, 150, 150), width=2)
    d.ellipse([w - 58, h - 26, w - 36, h - 6], fill=GOLD, outline=(150, 110, 30), width=2)
    d.line([20, h - 12, 58, h - 12], fill=(60, 60, 120), width=2)
    return im


def scene_mountains(w, h):
    im = Image.new("RGB", (w, h), (196, 220, 235))
    d = ImageDraw.Draw(im)
    d.ellipse([w - 38, 4, w - 18, 24], fill=(250, 210, 90))
    d.polygon([(0, h), (40, 12), (84, h)], fill=(110, 120, 135))
    d.polygon([(30, h), (84, 4), (140, h)], fill=(90, 102, 122))
    d.polygon([(84, 4), (74, 20), (84, 15), (94, 21)], fill=(250, 250, 250))
    d.polygon([(100, h), (150, 16), (w, h)], fill=(118, 128, 142))
    d.rectangle([w - 52, h - 20, w - 14, h - 4], fill=(250, 248, 242), outline=INK)
    d.rectangle([w - 46, h - 16, w - 20, h - 12], fill=RED)
    return im


def scene_maple(w, h):
    im = Image.new("RGB", (w, h), (250, 246, 240))
    d = ImageDraw.Draw(im)
    cx, cy, s = w // 2, h // 2, min(w, h)
    pts = [(0, -0.46), (0.08, -0.28), (0.20, -0.36), (0.17, -0.16), (0.34, -0.14),
           (0.22, -0.02), (0.38, 0.06), (0.16, 0.10), (0.20, 0.26), (0.05, 0.18),
           (0.03, 0.34), (-0.03, 0.34), (-0.05, 0.18), (-0.20, 0.26), (-0.16, 0.10),
           (-0.38, 0.06), (-0.22, -0.02), (-0.34, -0.14), (-0.17, -0.16),
           (-0.20, -0.36), (-0.08, -0.28)]
    d.polygon([(cx + px * s, cy + py * s) for px, py in pts], fill=(205, 40, 45))
    return im


def scene_pitch(w, h):
    im = Image.new("RGB", (w, h), (52, 130, 62))
    d = ImageDraw.Draw(im)
    d.rectangle([w // 2 - 13, 2, w // 2 + 13, h - 2], fill=(214, 190, 140))
    for sx in (w // 2 - 10, w // 2 + 6):
        d.line([sx, 6, sx, 14], fill=(250, 250, 250), width=2)
        d.line([sx, h - 14, sx, h - 6], fill=(250, 250, 250), width=2)
    d.ellipse([w // 2 + 22, h // 2 - 4, w // 2 + 30, h // 2 + 4], fill=(250, 250, 250))
    return im


def scene_stadium(w, h):
    im = Image.new("RGB", (w, h), (40, 110, 55))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 14], fill=(30, 40, 60))
    for fx in (16, w - 22):
        d.line([fx, 14, fx, 30], fill=(220, 220, 220), width=2)
        d.ellipse([fx - 5, 8, fx + 7, 18], fill=(255, 250, 200))
    d.rectangle([w // 2 - 30, 4, w // 2 + 30, 16], fill=(15, 15, 20))
    f = font(9, bold=True)
    s = "357/8"
    d.text((w // 2 - text_w(d, s, f) / 2, 5), s, font=f, fill=(250, 220, 90))
    d.ellipse([w // 2 - 26, h - 16, w // 2 + 26, h - 4], outline=(240, 240, 240), width=2)
    return im


def scene_chart_down(w, h):
    im = Image.new("RGB", (w, h), (18, 26, 40))
    d = ImageDraw.Draw(im)
    pts = [(10, 8), (40, 14), (70, 12), (100, 24), (130, 22), (160, 34), (w - 12, 40)]
    d.line(pts, fill=RED, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(250, 120, 110))
    return im


# ---------------------------------------------------------------- cards

def hero_card(img, x, y, w, h, num, scene, tag, region, accent, headline,
              body, why, sources, chip_label, chip_bg):
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=BORDER)
    img.paste(scene(w, 88), (x, y))
    badge(d, x + 8, y + 8, num)
    pill(d, x + w - 8, y + 8, tag, font(10, bold=True), NAVY, CREAM)
    tx = x + 11
    tw_ = w - 22
    d.text((tx, y + 94), region, font=font(11, bold=True), fill=accent)
    yy = block(d, tx, y + 110, headline, font(19, bold=True), INK, tw_, 22, 3,
               "hero%d headline" % num)
    yy = block(d, tx, yy + 3, body, font(11), (40, 46, 58), tw_, 14, 3,
               "hero%d body" % num)
    why_lines = wrap(d, "WHY IT MATTERS — " + why, font(10), tw_)
    if len(why_lines) > 2:
        WARNINGS.append("hero%d why: %d lines" % (num, len(why_lines)))
    for i, ln in enumerate(why_lines[:2]):
        d.text((tx, y + h - 48 + i * 13), ln, font=font(10),
               fill=(120, 40, 40) if i == 0 else (70, 60, 55))
    chip_left = chip(d, x + w - 11, y + h - 21, chip_label, chip_bg)
    for sz in (10, 9, 8):
        if text_w(d, sources, font(sz, bold=True)) <= chip_left - tx - 8:
            break
    else:
        WARNINGS.append("hero%d sources too wide" % num)
    d.text((tx, y + h - 20), sources, font=font(sz, bold=True), fill=GREY)


def small_card(img, x, y, w, h, num, scene, tag, region, accent, headline,
               body, sources, chip_label, chip_bg):
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=BORDER)
    img.paste(scene(w, 46), (x, y))
    badge(d, x + 5, y + 5, num)
    pill(d, x + w - 5, y + 5, tag, font(9, bold=True), NAVY, CREAM)
    tx = x + 7
    tw_ = w - 14
    d.text((tx, y + 50), region, font=font(9, bold=True), fill=accent)
    yy = block(d, tx, y + 62, headline, font(13, bold=True), INK, tw_, 15, 3,
               "card%d headline" % num)
    block(d, tx, yy + 1, body, font(9), (40, 46, 58), tw_, 11, 3,
          "card%d body" % num)
    chip_left = chip(d, x + w - 7, y + h - 15, chip_label, chip_bg)
    for sz in (8, 7, 6):
        if text_w(d, sources, font(sz, bold=True)) <= chip_left - tx - 6:
            break
    else:
        WARNINGS.append("card%d sources too wide" % num)
    d.text((tx, y + h - 14), sources, font=font(sz, bold=True), fill=GREY)


# ---------------------------------------------------------------- map
# Coarse equirectangular land segments: row -> list of (col_start, col_end)
# on an 84-col grid (lon -180..180). Schematic dotted world map.
MAP_ROWS = [
    [(3, 24), (32, 35), (45, 60), (66, 80)],
    [(3, 27), (33, 36), (44, 81)],
    [(2, 29), (33, 36), (44, 82)],
    [(3, 29), (45, 82)],
    [(4, 28), (42, 81)],
    [(5, 28), (41, 80)],
    [(6, 27), (40, 79)],
    [(7, 26), (40, 78)],
    [(8, 26), (40, 77)],
    [(9, 25), (40, 45), (47, 75)],
    [(9, 24), (39, 54), (55, 73)],
    [(10, 23), (39, 54), (55, 71)],
    [(10, 22), (12, 19), (38, 54), (56, 70)],
    [(12, 19), (38, 53), (58, 62), (63, 68)],
    [(13, 18), (37, 52), (58, 61), (63, 67)],
    [(14, 17), (37, 52), (59, 61), (64, 67), (68, 71)],
    [(17, 21), (37, 51), (64, 73)],
    [(18, 24), (37, 51), (64, 74)],
    [(19, 26), (38, 50), (65, 73)],
    [(19, 27), (38, 49), (66, 72)],
    [(20, 27), (39, 49), (67, 71)],
    [(20, 28), (39, 48)],
    [(21, 28), (40, 48), (51, 51), (68, 77)],
    [(21, 28), (40, 48), (51, 51), (68, 78)],
    [(22, 27), (41, 47), (51, 51), (68, 78)],
    [(22, 27), (42, 47), (68, 77)],
    [(22, 26), (43, 48), (69, 76)],
    [(22, 25), (44, 47), (70, 74), (81, 82)],
    [(22, 25), (80, 81)],
    [(22, 24)],
    [(22, 24)],
    [(22, 23)],
    [(22, 23)],
]
MAP_LATS = [74, 70, 66, 62, 58, 54, 50, 46, 42, 38, 34, 30, 26, 22, 18, 14,
            10, 6, 2, -2, -6, -10, -14, -18, -22, -26, -30, -34, -38, -42,
            -46, -50, -54]

PINS = {  # num: (lon, lat, dx, dy) — dx/dy nudge the drawn circle in px
    1: (-98, 39, 0, 0), 2: (30.5, 50.4, 2, -2), 3: (-56, -34.9, 0, 0),
    4: (34.3, 31.4, 3, 3), 5: (6.1, 46.2, -4, 4), 6: (54.4, 24.5, 2, 0),
    7: (-80.6, 28.5, 4, 3), 8: (-77, 38.8, 6, -3), 9: (77.6, 34.2, -3, -3),
    10: (-75.7, 45.4, 5, -4), 11: (85.3, 27.7, 4, 4), 12: (25.6, -33.9, 0, 0),
    13: (-122, 37.7, -2, 1),
}


def draw_map(img, mx, my, mw, mh):
    d = ImageDraw.Draw(img)
    rows = len(MAP_ROWS)
    for ri, segs in enumerate(MAP_ROWS):
        cy = my + (ri + 0.5) * mh / rows
        for c0, c1 in segs:
            for c in range(c0, c1 + 1):
                cx = mx + (c + 0.5) * mw / 84
                d.ellipse([cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3],
                          fill=(110, 118, 130))
    for num, (lon, lat, dx, dy) in PINS.items():
        px = mx + (lon + 180) / 360 * mw + dx
        py = my + (78 - lat) / 140 * mh + dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=NAVY,
                  outline=(255, 255, 255), width=1)
        s = str(num)
        f = font(8, bold=True)
        d.text((px - text_w(d, s, f) / 2, py - 4), s, font=f,
               fill=(255, 255, 255))


# ---------------------------------------------------------------- build

def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # --- masthead
    d.rectangle([0, 0, W, 114], fill=NAVY)
    d.text((16, 8), "THE WORLD IN ONE DAY", font=font(16, bold=True), fill=CREAM)
    meta = "33 SOURCED STORIES · 13 DRAWN SCENES · 20 IN BRIEF · ALL TIMES UTC"
    d.text((W - 16 - text_w(d, meta, font(11, bold=True)), 11), meta,
           font=font(11, bold=True), fill=(170, 185, 205))
    d.text((14, 28), "Friday 4 December 2026", font=font(52, bold=True),
           fill=(255, 255, 255))
    strap = ("Payrolls fall 6,000 in a 96,000 miss · Kyiv mourns 13 as drones "
             "hit the grid · Milei takes the Mercosur chair")
    block(d, 16, 92, strap, font(13), (205, 215, 230), W - 32, 16, 1, "strap")

    # --- the day in numbers
    d.rectangle([0, 114, W, 166], fill=(238, 228, 205))
    d.line([0, 165, W, 165], fill=BORDER, width=1)
    d.text((16, 124), "FRIDAY", font=font(14, bold=True), fill=RED)
    d.text((16, 141), "IN NUMBERS", font=font(14, bold=True), fill=INK)
    stats = [
        ("-6,000", "1", "US payrolls vs +90K expected"),
        ("71>44", "2", "drones launched vs downed"),
        ("69TH", "3", "Mercosur summit, Montevideo"),
        ("63", "8", "pardons signed on Friday"),
        ("71.85%", "9", "Ladakh council-poll turnout"),
        ("122", "11", "Steenkamp century, Namibia"),
    ]
    sx = 116
    for val, sup, cap in stats:
        f = font(25, bold=True)
        disp = val.replace(">", "→").replace("-", "−")
        d.text((sx, 118), disp, font=f, fill=INK)
        vw = text_w(d, disp, f)
        d.text((sx + vw + 2, 119), sup, font=font(13, bold=True), fill=RED)
        block(d, sx, 147, cap, font(9), GREY, 148, 11, 1, "stat cap " + val)
        sx += 152

    # --- heroes
    hy, hh, hw = 174, 276, 326
    hero_card(img, 12, hy, hw, hh, 1, scene_bars, "-6,000 JOBS",
              "USA · ECONOMY", RED,
              "US payrolls fall 6,000 in November — a 96,000 miss against forecasts",
              "First negative print of the year. Sep–Oct revised down 78,000; "
              "the three-month average is now +47K. Nasdaq opened -1.3%.",
              "Last big reading before the Fed's 9 Dec call — a hike is still "
              "expected, but the FOMC split deepens.",
              "BLS · REUTERS", "OFFICIAL", CHIP_OFFICIAL)
    hero_card(img, 349, hy, hw, hh, 2, scene_drones, "71 DRONES",
              "UKRAINE · WAR", RED,
              "Kyiv mourns 13 dead as a fresh drone wave knocks out the power grid",
              "A day of mourning for the 13 killed in the capital on 2–3 Dec. "
              "Overnight: 71 drones launched, 44 downed, hits at 12 sites.",
              "The grid is the target as winter bites; Kyiv is putting F-16s "
              "onto the jet-powered Shaheds.",
              "UKRINFORM · AIR FORCE", "OFFICIAL", CHIP_OFFICIAL)
    hero_card(img, 686, hy, hw, hh, 3, scene_summit, "69TH SUMMIT",
              "SOUTH AMERICA · TRADE", TEAL,
              "Milei takes the Mercosur chair as Brazil threatens to go solo",
              "Uruguay's Orsi hands the rotating presidency to Argentina's "
              "Milei, chairing for a second time. No bilateral was scheduled.",
              "The bloc's giants pull apart over outside deals; the two "
              "capitals have no ambassadors exchanged.",
              "REUTERS · CLARÍN / EFE", "REPORTED", CHIP_REPORTED)

    # --- small cards, row A (4-8) and row B (9-13)
    cw, chh = 193, 146
    xs = [12, 213, 414, 615, 816]
    row_a = [
        (4, scene_tents, "1.4M IN TENTS", "GAZA · HUMANITARIAN", RED,
         "UN chief: lift Gaza's aid barriers as storms batter tent camps",
         "Storms Tue–Wed flooded 20,000 tents and killed a boy of five.",
         "AFP · UN", "OFFICIAL", CHIP_OFFICIAL),
        (5, scene_chess, "DRAWN · 5.5-3.5", "SWITZERLAND · CHESS", (90, 70, 40),
         "Sindarov lets a win slip as Game 9 is drawn in 41 moves",
         "A move-32 blunder in time trouble cost Sindarov the win.",
         "CHESS.COM · FIDE", "CONFIRMED", CHIP_CONFIRMED),
        (6, scene_f1, "TIED 456-456", "ABU DHABI · FORMULA 1", (150, 60, 30),
         "Norris tops FP2 as McLaren and Red Bull duel for third",
         "Verstappen led FP1; Norris answered 1:25.178. Qualifying Sat.",
         "REUTERS · THE RACE", "REPORTED", CHIP_REPORTED),
        (7, scene_rocket, "15TH FLIGHT", "USA · SPACE", TEAL,
         "Falcon 9 puts Canada's CHORUS radar pair in orbit",
         "Liftoff 12:55 UTC; booster B1090 landed on its 15th flight.",
         "FLORIDA TODAY · SPACEX", "CONFIRMED", CHIP_CONFIRMED),
        (8, scene_document, "63 PARDONS", "USA · POLITICS", (60, 60, 130),
         "Trump signs 63 pardons and a permitting law on Friday",
         "Biggest clemency day since the Jan 6 pardons.",
         "WHITE HOUSE · ABC NEWS", "OFFICIAL", CHIP_OFFICIAL),
    ]
    row_b = [
        (9, scene_mountains, "71.85% TURNOUT", "INDIA · ELECTIONS", (40, 90, 140),
         "Ladakh votes in first joint polls for all eight councils",
         "182,216 voters, 266 candidates, 100 seats. Counting is on 6 Dec.",
         "DIPR LADAKH · NATIONPRESS", "OFFICIAL", CHIP_OFFICIAL),
        (10, scene_maple, "+23,900 JOBS", "CANADA · ECONOMY", (180, 40, 45),
         "Canada adds 23,900 jobs as jobless rate falls to 6.4%",
         "First monthly gain since July; full-time work rose 47,000.",
         "STATCAN · REUTERS", "OFFICIAL", CHIP_OFFICIAL),
        (11, scene_pitch, "ITALY'S 1ST ODI WIN", "NEPAL · CRICKET", GREEN,
         "Italy win their first-ever ODI as Namibia rout Uganda",
         "Italy chased 158/3 in Kirtipur; Steenkamp's 122 powered Namibia.",
         "ICC · IANS", "REPORTED", CHIP_REPORTED),
        (12, scene_stadium, "WON BY 123 RUNS", "SOUTH AFRICA · CRICKET", GREEN,
         "Stubbs and Pretorius hundreds sink Bangladesh",
         "From 57/4, a 237 stand posted 357/8; SA take the series 2–0.",
         "REUTERS · ESPNCRICINFO", "CONFIRMED", CHIP_CONFIRMED),
        (13, scene_chart_down, "-20% VS TARGET", "USA · TECH / AI", (90, 60, 140),
         "OpenAI revenue miss knocks the AI trade on Wall Street",
         "Annualised revenue near $50bn, ~20% under target; Nvidia slid ~4%.",
         "WSJ · MARKET WIRES", "REPORTED", CHIP_REPORTED),
    ]
    for i, c in enumerate(row_a):
        small_card(img, xs[i], 458, cw, chh, *c)
    for i, c in enumerate(row_b):
        small_card(img, xs[i], 612, cw, chh, *c)

    # --- timeline
    d.text((12, 768), "TIMELINE (UTC)", font=font(11, bold=True), fill=INK)
    tl = ("03:30 Qualifier opens · 08:00 Air Force bulletin: 44 of 71 downed · "
          "09:30 FP1: Verstappen · 12:55 CHORUS liftoff · 13:30 US jobs -6K, "
          "Canada +23.9K · 14:00 Game 9 begins · 15:00 Michigan sentiment 55.7 · "
          "Sundown: Hanukkah begins · 20:17 NROL-132 held")
    block(d, 128, 766, tl, font(10), (40, 46, 58), W - 140, 13, 2, "timeline")

    # --- map + also briefs
    d.text((12, 796), "THE DAY ON THE MAP — PINS 1–13", font=font(10, bold=True),
           fill=INK)
    draw_map(img, 12, 812, 250, 100)
    d.text((12, 914), "Pins match the numbered stories above.",
           font=font(8), fill=GREY)
    d.text((282, 796), "ALSO ON FRIDAY — 20 MORE STORIES, ALL SOURCED",
           font=font(11, bold=True), fill=INK)
    briefs = [
        ("AI ACCORD", "White House sets the clock: auditor hired by 31 Dec", "REUTERS"),
        ("CONSUMERS", "Michigan sentiment jumps to 55.7, a 10-month high", "REUTERS"),
        ("WOODS", "Round 2 done: 75 for +8, still last of 20 in Nassau", "AP"),
        ("ILT20", "Vipers beat Warriorz by 14 runs in Sharjah", "ESPNCRICINFO"),
        ("FIJI", "Constitution vote put off to 14–18 Dec sittings", "LISTINGS"),
        ("HANUKKAH", "First candle lit at sundown, menorahs worldwide", "LISTINGS"),
        ("CINEMA", "\"Violent Night 2\" opens in US cinemas", "CHRONOPIN"),
        ("RETREAT", "PM Wong in Ipoh for the 13th leaders' retreat", "CNA"),
        ("PHILIPPINES", "Debt hits P19.95tn at end-October", "TREASURY"),
        ("VENEZUELA", "December pardons promised, no names given", "FORO PENAL"),
        ("EU", "Budget deal missed; €45bn Ukraine loan to Dec summit", "EUALIVE"),
        ("INDIA", "Bank staff back to normal after Thursday's strike (3 Dec)", "ECON. TIMES"),
        ("EPSTEIN", "Files bill clears Senate; victims may sue (3 Dec)", "REUTERS"),
        ("KIM JONG UN", "China visit confirmed over (3 Dec)", "AJP"),
        ("PAPUA", "300 more police flown into Jayapura (3 Dec)", "REUTERS"),
        ("MLS", "League switches to five divisions for 2027–28 (3 Dec)", "MLS"),
        ("AUSTRALIA", "October trade surplus A$1.538bn (3 Dec)", "ABS"),
        ("SOUTH AFRICA", "Current account back to 0.0% of GDP (3 Dec)", "SARB"),
        ("BOTSWANA", "Central bank holds rates at 5.50% (3 Dec)", "B. OF BOTSWANA"),
        ("KOREA", "Crypto cross-border reporting rules bite (3 Dec)", "YONHAP"),
    ]
    col_x = [282, 652]
    col_w = 356
    for i, (lead, txt, outlet) in enumerate(briefs):
        cx = col_x[i // 10]
        by = 812 + (i % 10) * 11
        d.text((cx, by), lead, font=font(8, bold=True), fill=INK)
        lw = text_w(d, lead, font(8, bold=True))
        body = " " + txt
        bf = font(8)
        avail = col_w - lw - text_w(d, outlet, font(8, bold=True)) - 8
        if text_w(d, body, bf) > avail:
            WARNINGS.append("brief %s too wide" % lead)
        d.text((cx + lw, by), body, font=bf, fill=(40, 46, 58))
        d.text((cx + col_w - text_w(d, outlet, font(8, bold=True)), by),
               outlet, font=font(8, bold=True), fill=GREY)

    # --- results box
    d.rectangle([12, 926, 1012, 962], fill=NAVY)
    d.text((24, 932), "RESULTS IN", font=font(12, bold=True), fill=GOLD)
    res = ("Game 9 drawn — Sindarov leads 5.5–3.5 · South Africa beat "
           "Bangladesh by 123 runs · Football: Bayern 1–0 Paderborn · Bologna "
           "1–0 Roma · Toulouse 0–2 PSG · Alavés 2–2 Espanyol · Sporting 3–2 "
           "Marítimo · Sheff Utd 1–1 West Ham · ILT20: Vipers by 14 runs · "
           "NROL-132 held — new NET Sat 19:48 UTC")
    block(d, 116, 931, res, font(10), CREAM, 884, 13, 2, "results")

    # --- excluded strip
    exc = ("EXCLUDED — NOT 4 DEC: Fiji vote (14–18 Dec) · Chess Game 10 "
           "(6 Dec) · WBBL final (5 Dec) · Big 12 final (5 Dec) · Gambia "
           "election (5 Dec) · F1 qualifying (5 Dec) · Ladakh count (6 Dec) · "
           "Kyiv 8-killed strike (2 Dec) · Gaza tent floods first reported "
           "(2 Dec) · India bank strike (3 Dec) · Claims 181K + Challenger "
           "75,321 (3 Dec) · ADP +76K (2 Dec) · Brazil GDP (2 Dec) · Japan "
           "PMI (3 Dec)")
    block(d, 12, 968, exc, font(9), (120, 40, 40), W - 24, 12, 2, "excluded")

    # --- footer
    d.line([12, 994, 1012, 994], fill=BORDER, width=1)
    d.text((12, 999),
           "All 33 stories happened or were first reported on Friday "
           "4 December 2026 (any time zone); briefs from earlier days carry "
           "their date. Scenes are drawn editorial artwork, not photographs.",
           font=font(9), fill=GREY)
    wires = "WIRES: REUTERS · AP · AFP · BLS · STATCAN · UKRINFORM"
    d.text((W - 12 - text_w(d, wires, font(9, bold=True)), 1011), wires,
           font=font(9, bold=True), fill=GREY)

    img.save(OUT, optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print("wrote", path, os.path.getsize(path), "bytes")
    for w_ in WARNINGS:
        print("WARN:", w_)
    print("warnings:", len(WARNINGS))
