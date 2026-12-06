#!/usr/bin/env python3
"""News-image 20261206: draw a one-page newspaper of Sunday 6 December 2026.

Pure Python 3.13 standard library, no network, no downloaded assets: every pixel
(including every letter, from the 5x7 bitmap font below) is drawn by this program,
so both runs write byte-identical output.
Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (25, 25, 25)
RED = (167, 29, 29)
BLUE = (29, 78, 137)
SKY = (178, 208, 226)
SEA = (46, 96, 140)
GRAY = (107, 98, 87)
LIGHT = (233, 226, 210)
GOLD = (176, 141, 58)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits (bit 4 = leftmost pixel). Written by hand for this
# entry; lowercase sits on the same 7-row grid (descenders drawn inside it).
F = {}
def _g(ch, rows):
    F[ch] = [int(r, 2) if isinstance(r, str) else r for r in rows]

_g(' ', ['00000'] * 7)
_g('A', ['01110', '10001', '10001', '11111', '10001', '10001', '10001'])
_g('B', ['11110', '10001', '10001', '11110', '10001', '10001', '11110'])
_g('C', ['01110', '10001', '10000', '10000', '10000', '10001', '01110'])
_g('D', ['11110', '10001', '10001', '10001', '10001', '10001', '11110'])
_g('E', ['11111', '10000', '10000', '11110', '10000', '10000', '11111'])
_g('F', ['11111', '10000', '10000', '11110', '10000', '10000', '10000'])
_g('G', ['01110', '10001', '10000', '10111', '10001', '10001', '01111'])
_g('H', ['10001', '10001', '10001', '11111', '10001', '10001', '10001'])
_g('I', ['01110', '00100', '00100', '00100', '00100', '00100', '01110'])
_g('J', ['00111', '00010', '00010', '00010', '00010', '10010', '01100'])
_g('K', ['10001', '10010', '10100', '11000', '10100', '10010', '10001'])
_g('L', ['10000', '10000', '10000', '10000', '10000', '10000', '11111'])
_g('M', ['10001', '11011', '10101', '10101', '10001', '10001', '10001'])
_g('N', ['10001', '11001', '10101', '10011', '10001', '10001', '10001'])
_g('O', ['01110', '10001', '10001', '10001', '10001', '10001', '01110'])
_g('P', ['11110', '10001', '10001', '11110', '10000', '10000', '10000'])
_g('Q', ['01110', '10001', '10001', '10001', '10101', '10010', '01101'])
_g('R', ['11110', '10001', '10001', '11110', '10100', '10010', '10001'])
_g('S', ['01111', '10000', '10000', '01110', '00001', '00001', '11110'])
_g('T', ['11111', '00100', '00100', '00100', '00100', '00100', '00100'])
_g('U', ['10001', '10001', '10001', '10001', '10001', '10001', '01110'])
_g('V', ['10001', '10001', '10001', '10001', '10001', '01010', '00100'])
_g('W', ['10001', '10001', '10001', '10101', '10101', '11011', '10001'])
_g('X', ['10001', '10001', '01010', '00100', '01010', '10001', '10001'])
_g('Y', ['10001', '10001', '01010', '00100', '00100', '00100', '00100'])
_g('Z', ['11111', '00001', '00010', '00100', '01000', '10000', '11111'])
_g('a', ['00000', '00000', '01110', '00001', '01111', '10001', '01111'])
_g('b', ['10000', '10000', '11110', '10001', '10001', '10001', '11110'])
_g('c', ['00000', '00000', '01110', '10000', '10000', '10001', '01110'])
_g('d', ['00001', '00001', '01111', '10001', '10001', '10001', '01111'])
_g('e', ['00000', '00000', '01110', '10001', '11111', '10000', '01110'])
_g('f', ['00110', '01001', '01000', '11110', '01000', '01000', '01000'])
_g('g', ['00000', '01111', '10001', '10001', '01111', '00001', '01110'])
_g('h', ['10000', '10000', '11110', '10001', '10001', '10001', '10001'])
_g('i', ['00100', '00000', '01100', '00100', '00100', '00100', '01110'])
_g('j', ['00010', '00000', '00110', '00010', '00010', '00010', '01100'])
_g('k', ['10000', '10000', '10010', '10100', '11000', '10100', '10010'])
_g('l', ['01100', '00100', '00100', '00100', '00100', '00100', '01110'])
_g('m', ['00000', '00000', '11010', '10101', '10101', '10101', '10101'])
_g('n', ['00000', '00000', '11110', '10001', '10001', '10001', '10001'])
_g('o', ['00000', '00000', '01110', '10001', '10001', '10001', '01110'])
_g('p', ['00000', '00000', '11110', '10001', '10001', '11110', '10000'])
_g('q', ['00000', '00000', '01111', '10001', '10001', '01111', '00001'])
_g('r', ['00000', '00000', '10110', '11001', '10000', '10000', '10000'])
_g('s', ['00000', '00000', '01111', '10000', '01110', '00001', '11110'])
_g('t', ['01000', '01000', '11100', '01000', '01000', '01000', '00110'])
_g('u', ['00000', '00000', '10001', '10001', '10001', '10011', '01101'])
_g('v', ['00000', '00000', '10001', '10001', '10001', '01010', '00100'])
_g('w', ['00000', '00000', '10001', '10101', '10101', '10101', '01010'])
_g('x', ['00000', '00000', '10001', '01010', '00100', '01010', '10001'])
_g('y', ['00000', '00000', '10001', '10001', '01111', '00001', '01110'])
_g('z', ['00000', '00000', '11111', '00010', '00100', '01000', '11111'])
_g('0', ['01110', '10001', '10011', '10101', '11001', '10001', '01110'])
_g('1', ['00100', '01100', '00100', '00100', '00100', '00100', '01110'])
_g('2', ['01110', '10001', '00001', '00110', '01000', '10000', '11111'])
_g('3', ['11110', '00001', '00001', '01110', '00001', '00001', '11110'])
_g('4', ['00010', '00110', '01010', '10010', '11111', '00010', '00010'])
_g('5', ['11111', '10000', '11110', '00001', '00001', '10001', '01110'])
_g('6', ['00110', '01000', '10000', '11110', '10001', '10001', '01110'])
_g('7', ['11111', '00001', '00010', '00100', '01000', '01000', '01000'])
_g('8', ['01110', '10001', '10001', '01110', '10001', '10001', '01110'])
_g('9', ['01110', '10001', '10001', '01111', '00001', '00010', '01100'])
_g('.', ['00000', '00000', '00000', '00000', '00000', '01100', '01100'])
_g(',', ['00000', '00000', '00000', '00000', '01100', '00100', '01000'])
_g(':', ['00000', '01100', '01100', '00000', '01100', '01100', '00000'])
_g(';', ['00000', '01100', '01100', '00000', '01100', '00100', '01000'])
_g('!', ['00100', '00100', '00100', '00100', '00100', '00000', '00100'])
_g('?', ['01110', '10001', '00001', '00110', '00100', '00000', '00100'])
_g("'", ['00100', '00100', '01000', '00000', '00000', '00000', '00000'])
_g('"', ['01010', '01010', '00000', '00000', '00000', '00000', '00000'])
_g('-', ['00000', '00000', '00000', '01110', '00000', '00000', '00000'])
_g('(', ['00010', '00100', '01000', '01000', '01000', '00100', '00010'])
_g(')', ['01000', '00100', '00010', '00010', '00010', '00100', '01000'])
_g('/', ['00001', '00010', '00010', '00100', '01000', '01000', '10000'])
_g('%', ['11001', '11010', '00010', '00100', '01000', '01011', '10011'])
_g('$', ['00100', '01111', '10100', '01110', '00101', '11110', '00100'])
_g('&', ['01100', '10010', '10100', '01000', '10101', '10010', '01101'])
_g('+', ['00000', '00100', '00100', '11111', '00100', '00100', '00000'])
_g('=', ['00000', '00000', '11111', '00000', '11111', '00000', '00000'])
_g('*', ['00000', '10101', '01110', '10101', '00000', '00000', '00000'])
_g('#', ['01010', '01010', '11111', '01010', '11111', '01010', '01010'])
_g('_', ['00000', '00000', '00000', '00000', '00000', '00000', '11111'])
_g('@', ['01110', '10001', '10111', '10101', '10110', '10000', '01110'])
_g('~', ['00000', '00000', '01001', '10110', '00000', '00000', '00000'])

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px[base:base + 3] = bytes(c)
                base += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def box(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        r = t // 2
        while True:
            self.rect(x - r, y - r, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.rect(cx - dx, yy, dx * 2 + 1, 1, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    # ---- text ----
    def text_w(self, s, sc):
        return len(s) * 6 * sc - sc

    def text(self, s, x, y, sc, c, bold=False):
        dx = max(1, sc // 2) if bold else 0
        for ox in ((0, dx) if bold else (0,)):
            cx = x + ox
            for ch in s:
                g = F.get(ch)
                if g:
                    for r in range(7):
                        row = g[r]
                        for col in range(5):
                            if row >> (4 - col) & 1:
                                self.rect(cx + col * sc, y + r * sc, sc, sc, c)
                cx += 6 * sc
        return x + self.text_w(s, sc)

    def text_c(self, s, cx, y, sc, c, bold=False):
        return self.text(s, cx - self.text_w(s, sc) // 2, y, sc, c, bold)

    def wrap(self, s, maxw, sc):
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if self.text_w(t, sc) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, s, x, y, maxw, sc, c, lh=None, bold=False):
        lh = lh or int(9 * sc)
        for ln in self.wrap(s, maxw, sc):
            self.text(ln, x, y, sc, c, bold)
            y += lh
        return y

# ---------------------------------------------------------------- PNG writer
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        return out + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)

# ---------------------------------------------------------------- scenes
def draw_flag(cv, x, y, w, h):
    sh = h // 13
    for i in range(13):
        cv.rect(x, y + i * sh, w, sh, (178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    cv.rect(x, y, w * 2 // 5, sh * 7, (60, 59, 110))
    for r in range(4):
        for c in range(5):
            cv.rect(x + 4 + c * 8, y + 3 + r * 6, 2, 2, (255, 255, 255))

def draw_scales(cv, x, y, s):
    """Scales of justice: pillar, beam, two pans. s = unit px."""
    cv.rect(x + 4 * s, y, 2 * s, 12 * s, INK)          # pillar
    cv.rect(x + 2 * s, y + 12 * s, 6 * s, 2 * s, INK)  # base
    cv.rect(x, y + 1 * s, 10 * s, 2 * s, INK)          # beam
    cv.ellipse(x + 5 * s - s, y, s, s, GOLD)           # finial
    for cx in (x, x + 8 * s):
        cv.line(cx + s, y + 3 * s, cx, y + 8 * s, INK, 1)
        cv.line(cx + s, y + 3 * s, cx + 2 * s, y + 8 * s, INK, 1)
        cv.ellipse(cx + s, y + 8 * s, 3 * s, s, GOLD)

def draw_mine(cv, x, y, w, h):
    """Mountain with a mine entrance and a winding road."""
    cv.rect(x, y, w, h, (214, 196, 168))
    cv.poly([(x, y + h), (x + w // 3, y + 8), (x + 2 * w // 3, y + h)], (120, 96, 70))
    cv.poly([(x + w // 3, y + 8), (x + w // 2, y + 30), (x + w // 4 + 20, y + h)], (146, 120, 88))
    cv.ellipse(x + w - 18, y + 12, 12, 12, (255, 214, 90))
    cv.rect(x + w // 2 - 14, y + h - 26, 28, 26, (40, 32, 24))
    cv.ellipse(x + w // 2, y + h - 26, 14, 8, (40, 32, 24))
    cv.line(x + 6, y + h - 8, x + w // 2 - 14, y + h - 12, (255, 255, 255), 2)

def draw_map(cv, x, y, w, h):
    """Stylised world map: continent blobs in slate blue, numbered story dots."""
    cv.rect(x, y, w, h, (226, 234, 240))
    cv.box(x, y, w, h, INK, 1)
    land = (58, 92, 122)
    cv.ellipse(x + 95, y + 28, 62, 22, land)
    cv.ellipse(x + 150, y + 44, 34, 16, land)
    cv.poly([(x + 150, y + 52), (x + 172, y + 52), (x + 158, y + 78), (x + 146, y + 78)], land)
    cv.ellipse(x + 205, y + 14, 14, 8, land)
    cv.ellipse(x + 168, y + 88, 26, 26, land)
    cv.poly([(x + 148, y + 96), (x + 188, y + 96), (x + 172, y + 122), (x + 162, y + 122)], land)
    cv.ellipse(x + 415, y + 26, 26, 14, land)
    cv.poly([(x + 400, y + 48), (x + 450, y + 48), (x + 442, y + 96), (x + 420, y + 100),
             (x + 408, y + 74)], land)
    cv.ellipse(x + 560, y + 30, 105, 24, land)
    cv.ellipse(x + 640, y + 52, 46, 18, land)
    cv.poly([(x + 620, y + 52), (x + 648, y + 52), (x + 640, y + 82), (x + 626, y + 82)], land)
    cv.ellipse(x + 700, y + 96, 30, 12, land)
    dots = [
        ('1', x + 145, y + 55, 'FORT HOOD'),
        ('2', x + 606, y + 62, 'REKO DIQ'),
        ('3', x + 420, y + 70, 'GAMBIA'),
        ('4', x + 628, y + 46, 'FUJIAN'),
        ('5', x + 92, y + 40, 'ARIZONA'),
        ('6', x + 700, y + 96, 'SYDNEY'),
        ('7', x + 170, y + 92, 'BRASILIA'),
        ('8', x + 415, y + 26, 'LONDON'),
    ]
    for lab, dx, dy, _nm in dots:
        cv.ellipse(dx, dy, 9, 9, RED)
        cv.box(dx - 9, dy - 9, 19, 19, (255, 255, 255), 1)
        cv.text(lab, dx - 3, dy - 7, 2, (255, 255, 255), bold=True)

# kicker carries region + source + date; body wraps to at most 2 lines.
STORIES = [
    ('UKRAINE - REUTERS, 6 DEC', 'PUTIN "UNLIKELY TO TALK"',
     'CIA chief Ratcliffe: Putin unlikely to weigh a Ukraine deal until spring.'),
    ('DEFENCE - REUTERS, 6 DEC', 'HEGSETH SEEKS $1.5 TRILLION',
     'Hegseth asks Congress for a $1.5 trillion Pentagon budget for 2027.'),
    ('CHINA - CCTV VIA REUTERS, 5 DEC', 'FUJIAN TUNNEL FIRE KILLS 26',
     'A truck fire in the Jikeng tunnel in Fujian kills 26 people on Friday.'),
    ('TECHNOLOGY - REUTERS, 5 DEC', "TSMC'S FIFTH ARIZONA FAB",
     'TSMC breaks ground on a fifth Phoenix fab; $100bn more is announced.'),
    ('MARKETS - WSJ, 5 DEC', 'NVIDIA DELAYS ITS 10-Q',
     'Nvidia misses its quarterly filing deadline; shares fall more than 7%.'),
    ('NEW ZEALAND - REUTERS, 6 DEC', 'LABOUR WINS RECOUNT',
     'Labour wins a second recount in Wairarapa, a setback for National.'),
    ('BRAZIL - REUTERS, 6 DEC', 'BOLSONARO LEAVES HOSPITAL',
     'Bolsonaro, 71, leaves hospital in Brasilia, still under house arrest.'),
    ('AFRICA - REUTERS, AP, 6 DEC', 'GAMBIA COUNTS THE VOTES',
     'Barrow leads early in the count; the result is expected Sunday night.'),
    ('AUSTRALIA - REUTERS, 6 DEC', 'BONDI MARKS ONE YEAR',
     'About 15,000 gather at Bondi Beach a year after the attack killed 15.'),
    ('SPACE - REUTERS, 5 DEC', "CHINA'S ORBIT WEAPON TEST",
     "Admiral Paparo calls China's October satellite weapon test 'brazen'."),
    ('AUSTRALIA - REUTERS, 6 DEC', 'SHARK KILLS SURFER',
     'A man dies in a shark attack while surfing in New South Wales.'),
    ('BRITAIN - REUTERS, 6 DEC', 'SPY CHIEF WARNS ON AI LIES',
     'UK spy chief warns of AI-boosted Russian disinformation next year.'),
]

def build():
    cv = Canvas(W, H, PAPER)
    cv.box(8, 8, W - 16, H - 16, INK, 3)
    cv.box(14, 14, W - 28, H - 28, INK, 1)

    # ---- masthead ----
    cv.text_c('THE WORLD IN ONE DAY', W // 2, 22, 6, INK, bold=True)
    cv.hline(24, 70, W - 48, RED, 4)
    cv.text_c('SUNDAY, 6 DECEMBER 2026', W // 2, 80, 3, RED, bold=True)
    cv.text('No. 340', 26, 84, 2, GRAY)
    cv.text('ONE DAY - ONE PAGE', W - 26 - cv.text_w('ONE DAY - ONE PAGE', 2), 84, 2, GRAY)
    cv.hline(24, 112, W - 48, INK, 2)

    # ---- lead story ----
    lx, lw = 24, 620
    cv.text('LEAD STORY - UNITED STATES', lx, 132, 2, RED, bold=True)
    cv.text('FIRING SQUAD AT', lx, 154, 4, INK, bold=True)
    cv.text('FORT HOOD', lx, 190, 4, INK, bold=True)
    cv.para('Nidal Hasan, who killed 13 soldiers in 2009, is executed by a '
            'firing squad at Fort Hood, Texas, on Saturday 5 December. '
            'The first U.S. military execution since 1961. '
            '(CNN, AP, WSJ - 5-6 Dec 2026)', lx, 228, lw, 2, INK)
    # illustration: courthouse band with flag and scales of justice
    ix, iy, iw, ih = lx, 300, lw, 52
    cv.rect(ix, iy, iw, ih, (233, 226, 210))
    cv.box(ix, iy, iw, ih, INK, 1)
    draw_flag(cv, ix + 14, iy + 8, 84, 36)
    cv.line(ix + 110, iy + 8, ix + 110, iy + ih - 8, INK, 1)
    draw_scales(cv, ix + 250, iy + 6, 3)
    cv.text('JUSTICE, 65 YEARS ON', ix + 360, iy + 12, 2, INK, bold=True)
    cv.text('FIRST BY FIRING SQUAD', ix + 360, iy + 30, 2, GRAY)

    # ---- Reko Diq box (right) ----
    bx, bw = 664, 336
    cv.box(bx, 124, bw, 228, INK, 2)
    cv.rect(bx + 2, 126, bw - 4, 30, INK)
    cv.text_c('PAKISTAN', bx + bw // 2, 132, 2, (255, 255, 255), bold=True)
    cv.text('8 HOSTAGES DEAD,', bx + 14, 166, 3, INK, bold=True)
    cv.text('7 GUNMEN KILLED', bx + 14, 192, 3, INK, bold=True)
    cv.para('Militants storm the Reko Diq mine camp. Eight hostages die and '
            'all seven gunmen are killed. (CNN, Reuters, 6 Dec)',
            bx + 14, 222, bw - 28, 2, INK)
    draw_mine(cv, bx + 14, 314, bw - 28, 30)

    # ---- map strip ----
    my = 358
    cv.text('THE DAY ON THE MAP', 24, my, 2, RED, bold=True)
    cv.text('8 STORIES, 6 CONTINENTS', W - 24 - cv.text_w('8 STORIES, 6 CONTINENTS', 2),
            my, 2, GRAY)
    draw_map(cv, 24, my + 20, W - 48, 128)
    cv.text('1 FORT HOOD 2 REKO DIQ 3 GAMBIA 4 FUJIAN 5 ARIZONA 6 SYDNEY '
            '7 BRASILIA 8 LONDON', 24, my + 154, 2, GRAY)

    # ---- story grid ----
    gy = 536
    cv.hline(24, gy - 6, W - 48, INK, 2)
    colw, gap = 472, 32
    for i, (kick, head, body) in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x = 24 + col * (colw + gap)
        y = gy + row * 62
        cv.text(kick, x, y, 2, RED, bold=True)
        cv.text(head, x, y + 14, 2, INK, bold=True)
        cv.para(body, x, y + 29, colw, 2, INK, lh=15)
        if row < 5:
            cv.hline(x, y + 59, colw, LIGHT, 1)

    # ---- also strip + footer ----
    ay = gy + 6 * 62 + 2
    cv.hline(24, ay, W - 48, INK, 2)
    cv.text('ALSO TODAY: ', 24, ay + 10, 2, RED, bold=True)
    ax = 24 + cv.text_w('ALSO TODAY: ', 2)
    cv.para('Haaser takes his first World Cup super-G win at Beaver Creek. '
            'U.S. probes whether friendly fire downed its F-16 off Iran.',
            ax, ay + 10, W - 48 - ax, 2, INK)
    fy = ay + 48
    cv.hline(24, fy, W - 48, INK, 2)
    cv.text_c('SUNDAY, 6 DECEMBER 2026 - SOURCES: REUTERS, AP, CNN, WSJ, BBC, CCTV',
              W // 2, fy + 10, 2, INK, bold=True)
    cv.text_c('SECOND SUNDAY OF ADVENT  -  ST NICHOLAS DAY',
              W // 2, fy + 30, 2, GRAY)
    return cv

def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, 'entry.png'), build())

if __name__ == '__main__':
    main()
