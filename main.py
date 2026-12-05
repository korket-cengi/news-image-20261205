#!/usr/bin/env python3
"""News-image 20261205: draw a one-page newspaper of Saturday 5 December 2026.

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

# ---------------------------------------------------------------- layout
def draw_flag(cv, x, y, w, h):
    sh = h // 13
    for i in range(13):
        cv.rect(x, y + i * sh, w, sh, (178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    cv.rect(x, y, w * 2 // 5, sh * 7, (60, 59, 110))
    for r in range(4):
        for c in range(5):
            cv.rect(x + 4 + c * 8, y + 3 + r * 6, 2, 2, (255, 255, 255))

def draw_jet(cv, x, y, s):
    # Simple F-16 side view, drawn from polygons; s = scale unit (px).
    body = [(x, y), (x + 150 * s // 10, y - 4 * s // 10),
            (x + 210 * s // 10, y + 2 * s // 10), (x + 150 * s // 10, y + 8 * s // 10),
            (x, y + 6 * s // 10)]
    cv.poly(body, INK)
    cv.poly([(x + 95 * s // 10, y + 4 * s // 10), (x + 130 * s // 10, y + 34 * s // 10),
             (x + 105 * s // 10, y + 34 * s // 10), (x + 80 * s // 10, y + 6 * s // 10)], INK)
    cv.poly([(x + 150 * s // 10, y - 4 * s // 10), (x + 165 * s // 10, y - 26 * s // 10),
             (x + 175 * s // 10, y - 26 * s // 10), (x + 168 * s // 10, y - 2 * s // 10)], INK)
    cv.poly([(x + 196 * s // 10, y + 2 * s // 10), (x + 214 * s // 10, y + 2 * s // 10),
             (x + 210 * s // 10, y + 8 * s // 10), (x + 200 * s // 10, y + 8 * s // 10)], INK)
    cv.ellipse(x + 205 * s // 10, y + 4 * s // 10, 5 * s // 10, 3 * s // 10, (255, 255, 255))

def draw_map(cv, x, y, w, h):
    """Stylised world map: continent blobs in slate blue, numbered story dots."""
    cv.rect(x, y, w, h, (226, 234, 240))
    cv.box(x, y, w, h, INK, 1)
    land = (58, 92, 122)
    # North America
    cv.ellipse(x + 95, y + 28, 62, 22, land)
    cv.ellipse(x + 150, y + 44, 34, 16, land)
    cv.poly([(x + 150, y + 52), (x + 172, y + 52), (x + 158, y + 78), (x + 146, y + 78)], land)
    # Greenland
    cv.ellipse(x + 205, y + 14, 14, 8, land)
    # South America
    cv.ellipse(x + 168, y + 88, 26, 26, land)
    cv.poly([(x + 148, y + 96), (x + 188, y + 96), (x + 172, y + 122), (x + 162, y + 122)], land)
    # Europe
    cv.ellipse(x + 415, y + 26, 26, 14, land)
    # Africa
    cv.poly([(x + 400, y + 48), (x + 450, y + 48), (x + 442, y + 96), (x + 420, y + 100),
             (x + 408, y + 74)], land)
    # Asia
    cv.ellipse(x + 560, y + 30, 105, 24, land)
    cv.ellipse(x + 640, y + 52, 46, 18, land)
    cv.poly([(x + 620, y + 52), (x + 648, y + 52), (x + 640, y + 82), (x + 626, y + 82)], land)
    # Oceania
    cv.ellipse(x + 700, y + 96, 30, 12, land)
    dots = [  # (label, px, py, name)
        ('1', x + 600, y + 56, 'HORMUZ'),
        ('2', x + 108, y + 52, 'FORT HOOD'),
        ('3', x + 404, y + 66, 'GAMBIA'),
        ('4', x + 560, y + 62, 'RIYADH'),
        ('5', x + 628, y + 46, 'PAKISTAN'),
        ('6', x + 428, y + 40, 'TUNISIA'),
        ('7', x + 606, y + 78, 'INDIA'),
        ('8', x + 716, y + 88, 'PAPUA'),
    ]
    for lab, dx, dy, _nm in dots:
        cv.ellipse(dx, dy, 9, 9, RED)
        cv.box(dx - 9, dy - 9, 19, 19, (255, 255, 255), 1)
        cv.text(lab, dx - 3, dy - 7, 2, (255, 255, 255), bold=True)

STORIES = [
    ('AFRICA', 'GAMBIA VOTES',
     'Barrow seeks a third term as 1.1 million voters cast marble ballots.'),
    ('MIDDLE EAST', 'RIYADH MISSILE DOWNED',
     'Saudi coalition says it intercepted a Houthi missile fired toward Riyadh.'),
    ('ASIA', 'REKO DIQ HOSTAGES',
     "Militants seize hostages at Barrick's copper-gold mine camp in Pakistan."),
    ('AFRICA', 'BOAT SINKS OFF TUNISIA',
     'At least 23 African migrants die as their boat sinks in the Mediterranean.'),
    ('ECONOMY', 'INDIA RAISES RATES',
     'Reserve Bank lifts the repo rate by 50 points to 6% to tame inflation.'),
    ('TECHNOLOGY', 'AI PRINCIPLES',
     'King Charles III and tech leaders unveil principles on AI risks.'),
    ('ASIA', 'PAPUA TOLL 62',
     'Death toll rises to 62 in unrest after an independence anniversary.'),
    ('SPORT', 'CHESS: DRAW IN GAME 9',
     'Gukesh draws with Sindarov, who leads the world title match by two.'),
    ('TECHNOLOGY', 'TESLA FSD IN CHINA',
     'Tesla launches Full Self-Driving in China as a Level 2 driver aid.'),
    ('DIPLOMACY', 'IRAN DIALOGUE',
     'Vance meets Qatari and Emirati officials; Tehran says it is ready to talk.'),
    ('MIDDLE EAST', 'LEBANON BLAST',
     'Grenade attack injures three soldiers amid Hezbollah protests.'),
    ('UNITED STATES', 'BOLTON JAILED',
     'Ex-Trump adviser John Bolton gets six months over classified notes.'),
]

def build():
    cv = Canvas(W, H, PAPER)
    cv.box(8, 8, W - 16, H - 16, INK, 3)
    cv.box(14, 14, W - 28, H - 28, INK, 1)

    # ---- masthead ----
    cv.text_c('THE WORLD IN ONE DAY', W // 2, 22, 6, INK, bold=True)
    cv.hline(24, 70, W - 48, RED, 4)
    cv.text_c('SATURDAY, 5 DECEMBER 2026', W // 2, 80, 3, RED, bold=True)
    cv.text('No. 339', 26, 84, 2, GRAY)
    cv.text('ONE DAY - ONE PAGE', W - 26 - cv.text_w('ONE DAY - ONE PAGE', 2), 84, 2, GRAY)
    cv.hline(24, 112, W - 48, INK, 2)

    # ---- lead story ----
    lx, lw = 24, 620
    cv.text('LEAD STORY - MIDDLE EAST', lx, 132, 2, RED, bold=True)
    cv.text('F-16 DOWN OVER THE', lx, 154, 4, INK, bold=True)
    cv.text('STRAIT OF HORMUZ', lx, 190, 4, INK, bold=True)
    cv.para('Pilot rescued by a U.S. drone boat after the jet goes down '
            'near the strait. Iran claims a missile hit; Washington says '
            'the cause is not yet known.', lx, 228, lw, 2, INK)
    # illustration: sky, sea, jet
    ix, iy, iw, ih = lx, 284, lw, 68
    cv.rect(ix, iy, iw, ih, SKY)
    cv.ellipse(ix + iw - 70, iy + 16, 14, 14, (255, 214, 90))
    cv.rect(ix, iy + 38, iw, ih - 38, SEA)
    for wx in range(ix + 8, ix + iw - 8, 46):
        cv.line(wx, iy + 48, wx + 22, iy + 48, (255, 255, 255), 2)
        cv.line(wx + 10, iy + 58, wx + 32, iy + 58, (255, 255, 255), 2)
    draw_jet(cv, ix + 180, iy + 14, 10)

    # ---- Fort Hood box (right) ----
    bx, bw = 664, 336
    cv.box(bx, 124, bw, 228, INK, 2)
    cv.rect(bx + 2, 126, bw - 4, 30, INK)
    cv.text_c('UNITED STATES', bx + bw // 2, 132, 2, (255, 255, 255), bold=True)
    cv.text('FIRING SQUAD', bx + 14, 166, 3, INK, bold=True)
    cv.text('AT FORT HOOD', bx + 14, 192, 3, INK, bold=True)
    cv.para('First U.S. military execution in 65 years. Nidal Hasan, who '
            'killed 13 in 2009, dies at 1 p.m. today.', bx + 14, 222, bw - 28, 2, INK)
    draw_flag(cv, bx + 14, 318, 72, 28)
    cv.text('1 P.M. CT TODAY', bx + 98, 326, 2, RED, bold=True)

    # ---- map strip ----
    my = 358
    cv.text('THE DAY ON THE MAP', 24, my, 2, RED, bold=True)
    cv.text('8 STORIES, 6 CONTINENTS', W - 24 - cv.text_w('8 STORIES, 6 CONTINENTS', 2),
            my, 2, GRAY)
    draw_map(cv, 24, my + 20, W - 48, 128)
    cv.text('1 HORMUZ 2 FORT HOOD 3 GAMBIA 4 RIYADH 5 PAKISTAN 6 TUNISIA '
            '7 INDIA 8 PAPUA', 24, my + 154, 2, GRAY)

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
        cv.text(head, x, y + 15, 2, INK, bold=True)
        cv.para(body, x, y + 31, colw, 2, INK, lh=16)
        if row < 5:
            cv.hline(x, y + 57, colw, LIGHT, 1)

    # ---- also strip + footer ----
    ay = gy + 6 * 62 + 2
    cv.hline(24, ay, W - 48, INK, 2)
    cv.text('ALSO TODAY: ', 24, ay + 10, 2, RED, bold=True)
    ax = 24 + cv.text_w('ALSO TODAY: ', 2)
    cv.para('Sarov blast kills five at a Russian nuclear arms centre; no '
            'radiation leak. Trump: Putin unlikely at the Florida G20.',
            ax, ay + 10, W - 48 - ax, 2, INK)
    fy = ay + 48
    cv.hline(24, fy, W - 48, INK, 2)
    cv.text_c('ALL EVENTS OF SATURDAY, 5 DECEMBER 2026  -  SOURCES: REUTERS, AP, CNN, BBC',
              W // 2, fy + 10, 2, INK, bold=True)
    cv.text_c('WORLD SOIL DAY  -  INTERNATIONAL VOLUNTEER DAY',
              W // 2, fy + 30, 2, GRAY)
    return cv

def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, 'entry.png'), build())

if __name__ == '__main__':
    main()
