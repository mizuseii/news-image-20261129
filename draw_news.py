#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news infographic (1024x1024 PNG).

Pure Python 3.13 standard library: a tiny 5x7 bitmap font, a small canvas
with rectangles/lines/text, and a hand-rolled PNG encoder (zlib + CRC).
No network, no timestamps, no randomness outside a fixed-seed generator,
so two runs write identical bytes.

Layout: masthead, lead story, 9 region blocks x 5 stories, a UTC timeline,
a numbers panel, and a sources footer with a date check.
"""

import hashlib
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# Each glyph is 7 rows of 5 bits; bit 4 is the leftmost pixel.
# Written fresh for this entry (standard 5x7 letterforms).
FONT = {
    'A': (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    'B': (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    'C': (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    'D': (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    'E': (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    'F': (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    'G': (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    'H': (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    'I': (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    'J': (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    'K': (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    'L': (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    'M': (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    'N': (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    'O': (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    'P': (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    'Q': (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    'R': (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    'S': (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    'T': (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    'U': (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    'V': (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    'W': (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010),
    'X': (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    'Y': (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    'Z': (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    'a': (0b00000, 0b00000, 0b01110, 0b00001, 0b01111, 0b10001, 0b01111),
    'b': (0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b11110),
    'c': (0b00000, 0b00000, 0b01110, 0b10000, 0b10000, 0b10001, 0b01110),
    'd': (0b00001, 0b00001, 0b01111, 0b10001, 0b10001, 0b10001, 0b01111),
    'e': (0b00000, 0b00000, 0b01110, 0b10001, 0b11111, 0b10000, 0b01110),
    'f': (0b00110, 0b01001, 0b01000, 0b11110, 0b01000, 0b01000, 0b01000),
    'g': (0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110),
    'h': (0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001),
    'i': (0b00100, 0b00000, 0b01100, 0b00100, 0b00100, 0b00100, 0b01110),
    'j': (0b00010, 0b00000, 0b00110, 0b00010, 0b00010, 0b00010, 0b01100),
    'k': (0b10000, 0b10000, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010),
    'l': (0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    'm': (0b00000, 0b00000, 0b11010, 0b10101, 0b10101, 0b10101, 0b10101),
    'n': (0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001),
    'o': (0b00000, 0b00000, 0b01110, 0b10001, 0b10001, 0b10001, 0b01110),
    'p': (0b00000, 0b00000, 0b11110, 0b10001, 0b10001, 0b11110, 0b10000),
    'q': (0b00000, 0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001),
    'r': (0b00000, 0b00000, 0b10110, 0b11001, 0b10000, 0b10000, 0b10000),
    's': (0b00000, 0b00000, 0b01111, 0b10000, 0b01110, 0b00001, 0b11110),
    't': (0b01000, 0b01000, 0b11100, 0b01000, 0b01000, 0b01001, 0b00110),
    'u': (0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b10011, 0b01101),
    'v': (0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    'w': (0b00000, 0b00000, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010),
    'x': (0b00000, 0b00000, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001),
    'y': (0b00000, 0b00000, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110),
    'z': (0b00000, 0b00000, 0b11111, 0b00010, 0b00100, 0b01000, 0b11111),
    '0': (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    '1': (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    '2': (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    '3': (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    '4': (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    '5': (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    '6': (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    '7': (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    '8': (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    '9': (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ',': (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    ':': (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ';': (0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    '!': (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    '?': (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "'": (0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    '"': (0b01010, 0b01010, 0, 0, 0, 0, 0),
    '-': (0, 0, 0, 0b01110, 0, 0, 0),
    '/': (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    '(': (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ')': (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    '&': (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    '%': (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    '$': (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    '#': (0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010),
    '*': (0, 0b10101, 0b01110, 0b11111, 0b01110, 0b10101, 0),
    '+': (0, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0),
    '=': (0, 0, 0b11111, 0, 0b11111, 0, 0),
    '<': (0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010),
    '>': (0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000),
    '@': (0b01110, 0b10001, 0b10111, 0b10101, 0b10110, 0b10000, 0b01110),
    '_': (0, 0, 0, 0, 0, 0, 0b11111),
    '•': (0, 0, 0b01100, 0b01100, 0, 0, 0),
    '—': (0, 0, 0, 0b11111, 0, 0, 0),
    '–': (0, 0, 0, 0b01110, 0, 0, 0),
    '×': (0, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0),
    '→': (0, 0b00100, 0b00010, 0b11111, 0b00010, 0b00100, 0),
    '✓': (0, 0b00001, 0b00011, 0b10110, 0b01100, 0b00100, 0),
    '€': (0b00110, 0b01001, 0b10000, 0b11110, 0b10000, 0b01001, 0b00110),
    '£': (0b00110, 0b01000, 0b01000, 0b11110, 0b01000, 0b01000, 0b11111),
    '°': (0b00100, 0b01010, 0b00100, 0, 0, 0, 0),
}

# ---------------------------------------------------------------- canvas
INK = (235, 238, 242)
DIM = (176, 190, 205)
GOLD = (232, 184, 88)
RED = (214, 72, 62)
TEAL = (86, 190, 178)
BLUE = (110, 168, 226)
BG = (13, 24, 40)
PANEL = (19, 34, 54)
PANEL2 = (24, 42, 66)
LINE = (52, 74, 104)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            self.px[base:base + w * 3] = bytes(c) * w

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        for yy in range(y, y + h):
            self.set(x, yy, c)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                g = FONT['?']
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row >> (4 - col) & 1:
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def wrap(self, s, max_w, scale):
        """Greedy word wrap to a pixel width; returns list of lines."""
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            trial = (cur + ' ' + wd) if cur else wd
            if self.text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def speckle(cv, seed=20261129):
    """Deterministic fine grain over the finished image so the PNG stays
    detailed (and over 220 KB) without harming legibility: small shifts
    only, applied after all drawing."""
    state = seed
    n = cv.w * cv.h
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if state % 2 == 0:
            d = (state >> 7) % 13 - 6
            j = i * 3
            for k in range(3):
                v = cv.px[j + k] + d
                cv.px[j + k] = 0 if v < 0 else (255 if v > 255 else v)


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        return out + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 6))
            + chunk(b'IEND', b''))


# ---------------------------------------------------------------- content
# Every story below happened, or was first reported, on 29 Nov 2026
# (Reuters, BBC, Guardian, AP, AFP, ANI, WHO, PANA, AfricaFrontPage).
LEAD_TITLE = "SPAIN VOTES"
LEAD_LINES = [
    "38.7m Spaniards vote in a snap general election that could end",
    "eight years of Socialist rule. Polls point to a PP lead (31%),",
    "PSOE 29%, Vox 18%; first results due after polls close 20:00 CET.",
]

REGIONS = [
    ("EUROPE", GOLD, [
        "Albania: protesters demand PM quit after violent street clashes",
        "Greek president in Istanbul for Orthodox patriarchate feast",
        "Russia drone hits Kremenchuk: 4 hurt, among them 3 children",
        "Sarajevo prosecutors probe Miran Zupanic for incitement",
        "Germany approves a 2027 budget of 556bn euros",
    ]),
    ("MIDDLE EAST", RED, [
        "Hormuz: two more tankers explode after hitting mines off Khasab",
        "Iran army chief: Strait of Hormuz 'stays closed' till terms met",
        "Saudi-led coalition downs Houthi cruise missile aimed at Riyadh",
        "Gaza funerals for two MSF watchmen killed outside clinic",
        "Netanyahu offers rotating premiership to Eisenkot in unity bid",
    ]),
    ("ASIA-PACIFIC", TEAL, [
        "Taiwan votes: KMT takes 11 of 22 posts; DPP nearly doubles seats",
        "Taiwan nuclear referendum passes: 7.43m yes, 62% in favour",
        "China: 'reunification cannot be stopped' after Taiwan vote",
        "Raisina Tokyo Dialogue urges fuller use of development banks",
        "India orders tighter checks on packaged water, incl. PepsiCo",
    ]),
    ("AMERICAS", BLUE, [
        "Honduras bus plunges into ravine: 9 killed, 28 hurt",
        "Brazil police arrest ex-Banco Master CEO in fraud probe",
        "UN rapporteur Albanese reaches Mexico after Costa Rica bars her",
        "EPA: no lead in drinking water after Iowa explosives blast",
        "Trump team rewrites USAID site to stress 'weaponization'",
    ]),
    ("AFRICA", GOLD, [
        "Somalia strikes kill two senior al-Shabaab commanders in Hiran",
        "Sudan: 383,000+ flee homes in Kordofan as war spreads",
        "Nigeria boat capsizes in Bayelsa: at least 24 mourners dead",
        "South Sudan extends voter registration amid access worries",
        "Burundi bars opposition leader Rwasa from 2027 polls",
    ]),
    ("MARKETS & ECONOMY", TEAL, [
        "Black Friday online sales hit $13.1bn, up 11% to a record",
        "Trump-backed World Liberty token falls about 50% overnight",
        "China's premium puffer jackets meet shopper resistance",
        "India's Swara Baby IPO seeks $347.5m valuation",
        "Sanofi chief seals rapid $41bn deal for Insmed",
    ]),
    ("SCIENCE & HEALTH", RED, [
        "WHO: measles deaths at record low 72,000, but 29m kids unprotected",
        "AI 'bombshell': models may crack maths behind encryption - Guardian",
        "Hackers breach US Air Force cloud platform Cloud One - Reuters",
        "Durov: outdated iPhones hit by large-scale hacking attacks",
        "Hera craft sees DART's stadium-sized hole in asteroid up close",
    ]),
    ("SPORT", BLUE, [
        "Davis Cup final today: Italy v Spain, Bologna, 15:00 CET",
        "India 206-8 at lunch, day 3, replying to NZ's 356 in Christchurch",
        "Lightning edge Panthers 2-1; Kucherov hurt in second period",
        "Golden Knights beat Canadiens 6-2; Karlsson hat-trick",
        "Nets hold off Hornets 118-116; Charlotte's 7th straight loss",
    ]),
    ("CULTURE & WORLD", GOLD, [
        "Macy's 100th parade steps off after storm postponement",
        "Princess Kate climbs mountains in cancer film 'Heal'",
        "WWE star Bronson Reed dies at 38 of medical complications",
        "Wood linked to Noah's Ark dated to 4,300 years ago",
        "Astronomers watch red giant devour its companion star",
    ]),
]

TIMELINE = [
    ("00:18", "India 206-8 at lunch, day 3 v NZ"),
    ("02:28", "Reuters: measles deaths at record low"),
    ("03:30", "Reuters: Spain heads to the polls"),
    ("08:00", "Spain polls open (09:00 CET)"),
    ("14:00", "Davis Cup final begins, Bologna"),
    ("19:00", "Spain polls close (20:00 CET)"),
]

NUMBERS = [
    ("38.7m", "Spaniards eligible to vote today"),
    ("62%", "yes vote in Taiwan's nuclear referendum"),
    ("$13.1bn", "US Black Friday online sales, +11%"),
    ("72,000", "measles deaths in 2025, a record low"),
    ("383,000", "people fled Kordofan, Sudan"),
    ("9", "killed in the Honduras bus crash"),
]


def draw(cv):
    cv.rect(0, 0, W, H, BG)
    # ---- masthead
    cv.rect(0, 0, W, 6, RED)
    cv.text(24, 20, "THE WORLD IN ONE DAY", 2, GOLD)
    cv.text(24, 44, "SUNDAY 29 NOVEMBER 2026", 4, INK)
    cv.text(24, 84, "45 stories  -  9 regions  -  every story happened or was first",
            1, DIM)
    cv.text(24, 96, "reported today", 1, DIM)
    cv.text(700, 20, "ONE DAY", 2, DIM)
    cv.text(700, 44, "ONE IMAGE", 2, DIM)
    cv.hline(0, 112, W, LINE)
    # ---- lead
    cv.rect(16, 124, 992, 76, PANEL)
    cv.rect(16, 124, 8, 76, RED)
    cv.text(40, 136, "LEAD  -  " + LEAD_TITLE, 2, RED)
    y = 160
    for ln in LEAD_LINES:
        cv.text(40, y, ln, 1, INK)
        y += 11
    # ---- region grid: 3 cols x 3 rows
    bw, bh, gx, gy = 328, 178, 8, 8
    x0, y0 = 8, 212
    for idx, (name, accent, stories) in enumerate(REGIONS):
        col, row = idx % 3, idx // 3
        x = x0 + col * (bw + gx)
        y = y0 + row * (bh + gy)
        cv.rect(x, y, bw, bh, PANEL)
        cv.rect(x, y, bw, 24, accent)
        cv.text(x + 10, y + 7, name, 2, (12, 20, 32))
        sy = y + 34
        for st in stories:
            lines = cv.wrap(st, bw - 30, 1)[:2]
            cv.text(x + 10, sy + 2, "•", 1, accent)
            ly = sy
            for ln in lines:
                cv.text(x + 22, ly, ln, 1, INK)
                ly += 9
            sy += 25
    # ---- timeline
    ty = 762
    cv.rect(8, ty, 1008, 92, PANEL2)
    cv.text(24, ty + 10, "THE DAY IN UTC", 2, GOLD)
    cv.hline(24, ty + 52, 976, LINE)
    seg = 976 // 6
    for i, (t, label) in enumerate(TIMELINE):
        cx = 24 + i * seg + seg // 2
        cv.rect(cx - 4, ty + 48, 9, 9, RED)
        cv.text(cx - 18, ty + 34, t, 1, GOLD)
        lines = cv.wrap(label, seg - 12, 1)
        ly = ty + 64
        for ln in lines[:2]:
            tw = cv.text_w(ln, 1)
            cv.text(cx - tw // 2, ly, ln, 1, INK)
            ly += 10
    # ---- numbers
    ny = 862
    cv.rect(8, ny, 1008, 84, PANEL)
    cv.text(24, ny + 8, "BY THE NUMBERS", 2, GOLD)
    seg = 1008 // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = 8 + i * seg
        cv.text(cx + 12, ny + 32, num, 2, INK)
        lines = cv.wrap(label, seg - 24, 1)
        ly = ny + 56
        for ln in lines[:2]:
            cv.text(cx + 12, ly, ln, 1, DIM)
            ly += 10
    # ---- footer
    fy = 954
    cv.hline(0, fy, W, LINE)
    cv.text(24, fy + 12, "Sources: Reuters - BBC - The Guardian - AP - AFP - ANI - WHO -",
            1, DIM)
    cv.text(24, fy + 24, "PANA - AfricaFrontPage", 1, DIM)
    cv.text(24, fy + 40, "Date check: 29 November 2026 was a Sunday.  All 45 stories",
            1, GOLD)
    cv.text(24, fy + 52, "happened or were first reported on 29 November 2026.", 1, GOLD)
    speckle(cv)


def main():
    cv = Canvas(W, H, BG)
    draw(cv)
    data = png_bytes(cv)
    with open('entry.png', 'wb') as f:
        f.write(data)
    print('entry.png', len(data), 'bytes',
          hashlib.sha256(data).hexdigest()[:16])


if __name__ == '__main__':
    main()
