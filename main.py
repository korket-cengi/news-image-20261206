#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Sunday 6 December 2026.

A single-file, dependency-free newspaper front page rendered to a
1024x1024 PNG with only the Python standard library.  Every glyph is
drawn from a small 5x7 bitmap font defined below, so the picture is
fully deterministic: the same run always writes the same bytes.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# Each glyph is seven rows of five bits, written as strings of 0 and 1.
# Row 0 is the top of the glyph.  Bit 1 paints, bit 0 stays blank.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00000", "00100", "00100", "01000", "00000", "00000", "00000"),
    '"': ("00000", "01010", "01010", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

_CLEAN = {"\u2014": "-", "\u2013": "-", "\u2019": "'", "\u201c": '"',
          "\u201d": '"', "\u00b7": "\u2022", "\u00d7": "X"}

# ------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (18, 18, 18)
NAVY = (16, 32, 64)
NAVY_LT = (38, 62, 104)
RED = (178, 34, 34)
GREY = (105, 105, 100)
LIGHT = (255, 255, 255)
SKY = (214, 228, 240)
SAND = (232, 222, 200)
MUTED = (120, 116, 108)


# -------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with tiny shape helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def fill(self, x, y, w, h, c):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.fill(cx - half, yy, half * 2 + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            rr = r - k
            for a in range(360):
                x = cx + int(rr * math.cos(math.radians(a)))
                y = cy + int(rr * math.sin(math.radians(a)))
                self.put(x, y, c)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)
            raw += self.buf[yy * stride:(yy + 1) * stride]

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))

    def save(self, path):
        with open(path, "wb") as fh:
            fh.write(self.png_bytes())


# ------------------------------------------------------------ text art
def clean(text):
    """Normalise to the glyphs the font actually owns."""
    out = []
    for ch in text.upper():
        out.append(_CLEAN.get(ch, ch))
    return "".join(out)


def glyph_rows(ch):
    return FONT.get(ch, FONT["?"] if "?" in FONT else FONT[" "])


def text_w(text, scale):
    return len(clean(text)) * 6 * scale - scale


def draw_glyph(cv, ch, x, y, scale, colour):
    rows = glyph_rows(ch)
    for r, bits in enumerate(rows):
        for col, bit in enumerate(bits):
            if bit == "1":
                cv.fill(x + col * scale, y + r * scale, scale, scale, colour)


def draw_text(cv, text, x, y, scale, colour):
    """Draw one line; returns the x just past the last glyph."""
    cx = x
    for ch in clean(text):
        draw_glyph(cv, ch, cx, y, scale, colour)
        cx += 6 * scale
    return cx


def draw_centred(cv, text, cx, y, scale, colour):
    draw_text(cv, text, cx - text_w(text, scale) // 2, y, scale, colour)


def wrap_lines(text, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = clean(text).split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, text, x, y, max_w, scale, colour, gap=4):
    """Draw wrapped text; returns the y just below the last line."""
    yy = y
    for line in wrap_lines(text, max_w, scale):
        draw_text(cv, line, x, yy, scale, colour)
        yy += 7 * scale + gap
    return yy


def draw_centred_block(cv, text, cx, y, max_w, scale, colour, gap=4):
    yy = y
    for line in wrap_lines(text, max_w, scale):
        draw_text(cv, line, cx - text_w(line, scale) // 2, yy, scale, colour)
        yy += 7 * scale + gap
    return yy


def rule(cv, x, y, w, colour, t=2):
    cv.fill(x, y, w, t, colour)


def panel(cv, x, y, w, h, fill, border=None, t=1):
    cv.fill(x, y, w, h, fill)
    if border is not None:
        cv.frame(x, y, w, h, border, t)


def kicker(cv, text, x, y, scale, colour):
    return draw_text(cv, text, x, y, scale, colour)


def source_line(cv, text, x, y, scale=1):
    return draw_text(cv, text, x, y, scale, GREY)


# ------------------------------------------------------------ the page
MARGIN = 36
CW = W - 2 * MARGIN  # 952

GRID = [
    ("UKRAINE - CIA", "PUTIN 'UNLIKELY TO TALK' UNTIL SPRING",
     "SOURCE: CIA - 5 DEC 2026"),
    ("WASHINGTON - DEFENCE", "HEGSETH SEEKS $1.5 TRILLION BUDGET",
     "SOURCE: AP - 5 DEC 2026"),
    ("CHINA - FUJIAN", "TUNNEL FIRE IN FUJIAN KILLS 26",
     "SOURCE: AP - 6 DEC 2026"),
    ("CHIPS - ARIZONA", "TSMC OPENS FIFTH FAB IN ARIZONA",
     "SOURCE: REUTERS - 5 DEC 2026"),
    ("MARKETS - NVIDIA", "NVIDIA LATE WITH 10-Q AS SHARES FALL 7%",
     "SOURCE: REUTERS - 6 DEC 2026"),
    ("WELLINGTON - POLITICS", "LABOUR WINS NEW ZEALAND RECOUNT",
     "SOURCE: RNZ - 6 DEC 2026"),
    ("BRASILIA - BRAZIL", "BOLSONARO LEAVES HOSPITAL",
     "SOURCE: AP - 6 DEC 2026"),
    ("BANJUL - ELECTION", "BARROW LEADS EARLY GAMBIA COUNT",
     "SOURCE: REUTERS - 6 DEC 2026"),
    ("SYDNEY - REMEMBRANCE", "BONDI BEACH MARKS ONE YEAR ON",
     "SOURCE: ABC - 6 DEC 2026"),
    ("SPACE - BEIJING", "CHINA TESTS SATELLITE WEAPON",
     "SOURCE: REUTERS - 5 DEC 2026"),
    ("AUSTRALIA - NSW", "SHARK KILLS SURFER IN NEW SOUTH WALES",
     "SOURCE: ABC - 6 DEC 2026"),
    ("LONDON - SECURITY", "UK SPY CHIEF WARNS OF RUSSIAN AI LIES",
     "SOURCE: BBC - 5 DEC 2026"),
]

# (number, label, x, y) for the map dots
DOTS = [
    (1, "FORT HOOD", 205, 526),
    (2, "ARIZONA", 165, 541),
    (3, "BRASILIA", 292, 546),
    (4, "MOSCOW", 518, 511),
    (5, "BANJUL", 490, 528),
    (6, "REKO DIQ", 665, 531),
    (7, "FUJIAN", 770, 531),
    (8, "WELLINGTON", 855, 554),
]


def draw_masthead(cv):
    draw_centred(cv, "THE WORLD IN ONE DAY", W // 2, 24, 7, INK)
    draw_centred(cv, "SUNDAY, 6 DECEMBER 2026  -  12 STORIES  -  6 CONTINENTS",
                 W // 2, 84, 2, GREY)
    rule(cv, MARGIN, 108, CW, INK, 3)
    rule(cv, MARGIN, 114, CW, INK, 1)


def draw_hero(cv):
    panel(cv, MARGIN, 122, CW, 206, NAVY)
    cv.fill(MARGIN, 122, CW, 6, RED)
    cv.fill(MARGIN + 24, 142, 12, 12, RED)
    draw_text(cv, "LEAD STORY - FORT HOOD, TEXAS", MARGIN + 44, 142, 2, LIGHT)
    draw_text(cv, "FIRST U.S. MILITARY EXECUTION", MARGIN + 24, 166, 4, LIGHT)
    draw_text(cv, "SINCE 1961", MARGIN + 24, 200, 4, LIGHT)
    draw_block(cv, "NIDAL HASAN WAS EXECUTED ON SATURDAY 5 DECEMBER, "
                   "PRONOUNCED DEAD AT 1.17 P.M. CT. THE FIRST U.S. "
                   "MILITARY EXECUTION IN 65 YEARS.",
               MARGIN + 24, 240, 900, 2, (205, 210, 220), gap=4)
    draw_text(cv, "SOURCES: CNN - AP - THE WALL STREET JOURNAL - 5-6 DEC 2026",
              MARGIN + 24, 300, 2, (160, 170, 185))


def draw_second(cv):
    panel(cv, MARGIN, 342, CW, 104, LIGHT, border=GREY, t=1)
    cv.fill(MARGIN, 342, 10, 104, RED)
    draw_text(cv, "SECOND STORY - REKO DIQ MINE, BALOCHISTAN",
              MARGIN + 26, 356, 2, RED)
    draw_text(cv, "8 HOSTAGES AND 7 ATTACKERS KILLED",
              MARGIN + 26, 378, 3, INK)
    draw_text(cv, "GUNMEN STORMED THE COPPER AND GOLD MINE IN PAKISTAN.",
              MARGIN + 26, 408, 2, INK)
    source_line(cv, "SOURCES: CNN, REUTERS - 6 DEC 2026", MARGIN + 26, 430, 1)


def draw_map(cv):
    panel(cv, MARGIN, 460, CW, 132, SKY, border=NAVY_LT, t=1)
    draw_centred(cv, "THE DAY ON THE MAP - 8 STORIES, 6 CONTINENTS",
                 W // 2, 470, 2, NAVY)
    land = [(195, 530, 36), (238, 536, 28), (165, 548, 22),
            (288, 546, 17), (298, 558, 11),
            (503, 511, 17), (524, 515, 13),
            (510, 536, 24), (520, 552, 16),
            (638, 518, 36), (702, 527, 30), (758, 535, 24),
            (848, 552, 15)]
    for (x, y, r) in land:
        cv.disc(x, y, r, SAND)
    for (num, _label, x, y) in DOTS:
        cv.disc(x, y, 10, RED)
        cv.ring(x, y, 10, LIGHT, 1)
        draw_text(cv, str(num), x - 2, y - 3, 1, LIGHT)
    legend = "  ".join("%d %s" % (n, lab) for (n, lab, _x, _y) in DOTS)
    draw_centred(cv, legend, W // 2, 574, 1, NAVY)


def draw_grid(cv):
    cw, ch, gap = 304, 84, 20
    for i, (kick, head, src) in enumerate(GRID):
        row, col = divmod(i, 3)
        x = MARGIN + col * (cw + gap)
        y = 606 + row * (ch + 12)
        panel(cv, x, y, cw, ch, LIGHT, border=GREY, t=1)
        draw_text(cv, kick, x + 12, y + 10, 1, RED)
        draw_block(cv, head, x + 12, y + 26, cw - 24, 2, INK, gap=2)
        draw_text(cv, src, x + 12, y + ch - 16, 1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_hero(cv)
    draw_second(cv)
    draw_map(cv)
    draw_grid(cv)
    draw_centred(cv, "ALL STORIES NAMED WITH SOURCE AND DATE - RENDERED 6 DECEMBER 2026",
                 W // 2, 992, 1, MUTED)
    return cv


def main():
    cv = build()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    cv.save(path)
    print("wrote %s 1024x1024" % path)


if __name__ == "__main__":
    main()
