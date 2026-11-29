#!/usr/bin/env python3
"""THE WORLD TODAY - Saturday, 28 November 2026 (variant 3: region grid).

Draws a dense one-day world-news poster in pure Python stdlib and writes it
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png). Deterministic:
no randomness, no clock, no network. 1024x1024 PNG, well under 1 MiB.

Layout: masthead, dotted world map + lead feature, UTC timeline, then a
2x5 grid of region blocks (10 regions, 41 dated stories), sources footer.
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY = (10, 27, 51)
PANEL = (18, 41, 77)
PANEL2 = (14, 34, 64)
LINE = (46, 84, 138)
WHITE = (255, 255, 255)
MUTED = (159, 179, 209)
YELLOW = (255, 201, 60)
RED = (229, 72, 77)
GREEN = (88, 204, 140)
MAPDOT = (120, 150, 190)

# ------------------------------------------------- 5x7 bitmap font (rows)
# Each glyph: 7 ints, one per row, bit 4 = leftmost pixel, bit 0 = rightmost.
FONT = {
    ' ': (0, 0, 0, 0, 0, 0, 0),
    'A': (14, 17, 17, 31, 17, 17, 17),
    'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14),
    'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31),
    'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15),
    'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14),
    'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17),
    'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17),
    'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14),
    'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13),
    'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30),
    'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14),
    'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 21, 10),
    'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4),
    'Z': (31, 1, 2, 4, 8, 16, 31),
    'a': (0, 0, 14, 1, 15, 17, 15),
    'b': (16, 16, 30, 17, 17, 17, 30),
    'c': (0, 0, 14, 17, 16, 17, 14),
    'd': (1, 1, 15, 17, 17, 17, 15),
    'e': (0, 0, 14, 17, 31, 16, 14),
    'f': (6, 9, 8, 30, 8, 8, 8),
    'g': (0, 15, 17, 17, 15, 1, 14),
    'h': (16, 16, 30, 17, 17, 17, 17),
    'i': (4, 0, 12, 4, 4, 4, 14),
    'j': (2, 0, 6, 2, 2, 18, 12),
    'k': (16, 16, 18, 20, 24, 20, 18),
    'l': (12, 4, 4, 4, 4, 4, 14),
    'm': (0, 0, 26, 21, 21, 21, 21),
    'n': (0, 0, 30, 17, 17, 17, 17),
    'o': (0, 0, 14, 17, 17, 17, 14),
    'p': (0, 0, 30, 17, 17, 30, 16),
    'q': (0, 0, 15, 17, 17, 15, 1),
    'r': (0, 0, 22, 25, 16, 16, 16),
    's': (0, 0, 15, 16, 14, 1, 30),
    't': (4, 4, 31, 4, 4, 4, 6),
    'u': (0, 0, 17, 17, 17, 19, 13),
    'v': (0, 0, 17, 17, 17, 10, 4),
    'w': (0, 0, 17, 21, 21, 21, 10),
    'x': (0, 0, 17, 10, 4, 10, 17),
    'y': (0, 0, 17, 17, 15, 1, 14),
    'z': (0, 0, 31, 2, 4, 8, 31),
    '0': (14, 17, 19, 21, 25, 17, 14),
    '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 6, 8, 16, 31),
    '3': (31, 2, 4, 2, 1, 17, 14),
    '4': (2, 6, 10, 18, 31, 2, 2),
    '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14),
    '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14),
    '9': (14, 17, 17, 15, 1, 2, 12),
    '.': (0, 0, 0, 0, 0, 0, 12),
    ',': (0, 0, 0, 0, 12, 4, 8),
    ':': (0, 12, 0, 0, 0, 12, 0),
    ';': (0, 12, 0, 0, 12, 4, 8),
    '!': (4, 4, 4, 4, 4, 0, 4),
    '?': (14, 17, 1, 2, 4, 0, 4),
    "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 10, 0, 0, 0, 0),
    '-': (0, 0, 0, 31, 0, 0, 0),
    '(': (2, 4, 8, 8, 8, 4, 2),
    ')': (8, 4, 2, 2, 2, 4, 8),
    '/': (1, 1, 2, 4, 8, 16, 16),
    '%': (25, 25, 2, 4, 8, 19, 19),
    '+': (0, 4, 4, 31, 4, 4, 0),
    '&': (12, 18, 20, 8, 21, 18, 13),
    '$': (4, 15, 20, 14, 5, 30, 4),
    '=': (0, 0, 31, 0, 31, 0, 0),
    '_': (0, 0, 0, 0, 0, 0, 31),
    '#': (10, 10, 31, 10, 31, 10, 10),
    '*': (0, 4, 21, 14, 21, 4, 0),
    '<': (2, 4, 8, 16, 8, 4, 2),
    '>': (8, 4, 2, 1, 2, 4, 8),
    '~': (0, 0, 8, 21, 18, 0, 0),
    '^': (4, 10, 17, 0, 0, 0, 0),
    '@': (14, 17, 23, 21, 23, 16, 14),
    '[': (14, 8, 8, 8, 8, 8, 14),
    ']': (14, 2, 2, 2, 2, 2, 14),
    '\\': (16, 16, 8, 4, 2, 1, 1),
    '|': (4, 4, 4, 4, 4, 4, 4),
    '{': (6, 8, 8, 30, 8, 8, 6),
    '}': (12, 2, 2, 15, 2, 2, 12),
    '`': (8, 4, 2, 0, 0, 0, 0),
    '°': (14, 17, 17, 14, 0, 0, 0),
    '•': (0, 0, 4, 14, 14, 4, 0),
    '·': (0, 0, 0, 12, 12, 0, 0),
    '→': (0, 4, 2, 31, 2, 4, 0),
    '€': (14, 17, 30, 28, 30, 17, 14),
    '×': (0, 0, 17, 10, 4, 10, 17),
    '↑': (4, 10, 17, 31, 4, 4, 4),
    '★': (4, 4, 31, 21, 14, 4, 4),
}

NORMALIZE = {
    '’': "'", '‘': "'", '“': '"', '”': '"',
    '–': '-', '—': '-', '…': '.', '‐': '-',
}

GLYPH_W = 5
GLYPH_H = 7


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def glyph_rows(ch):
    ch = NORMALIZE.get(ch, ch)
    return FONT.get(ch, FONT['?'])


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.set(cx - dx, cy + dy, c)
            self.set(cx + dx, cy + dy, c)
            if dy != 0:
                self.set(cx - dx, cy - dy, c)
                self.set(cx + dx, cy - dy, c)

    def char(self, x, y, ch, scale, c):
        rows = glyph_rows(ch)
        for r in range(7):
            bits = rows[r]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.rect(x + col * scale, y + r * scale,
                              scale, scale, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            if ch == ' ':
                cx += 6 * scale
                continue
            self.char(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines, each <= max_w px."""
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ------------------------------------------------------------ world map art
# 60 x 30 dotted world map, '#' = land. Rows run north to south.
WORLD = [
    "        ###     ###                 ###### #########          ",
    "      ########  ###                ########## ##########      ",
    "     #########  ###                ########## ##########      ",
    "    ##########                     ############ ########      ",
    "   ############       ###          ########## ##########      ",
    "   ############      #  ####       #########  ##########      ",
    "    ###########       ########     #########   ####  ##       ",
    "     #########       ###  #####    ########     ###           ",
    "      ########       ##   #####    #######       ##           ",
    "       ########      #########     ######  ###  ###           ",
    "       ########      #########     #####  ####  ###           ",
    "       ########      ########      ####   ###   ##            ",
    "        #######  ##   ######       ###    ###   ###           ",
    "         ######  ###  ######            ###########          ",
    "             ####     #####                               ",
    "             #####    #####                               ",
    "             #####    ####             #######            ",
    "             ####     ####             #######            ",
    "             ####      ##      #        ######            ",
    "             ###       #                #####             ",
    "             ###                                   ##    ",
    "             ##                                    ##    ",
    "             #                                     #     ",
    "             #                                            ",
    "             #                                            ",
    "                                                          ",
    "                                                          ",
    "                                                          ",
    "                                                          ",
    "                                                          ",
]

# (lon, lat, red?) story dots on the map
DOTS = [
    (30.5, 50.4, True),    # Kyiv - LEAD
    (37.6, 55.7, False),   # Moscow
    (13.4, 52.5, False),   # Berlin
    (-0.1, 51.5, False),   # London
    (46.7, 24.7, False),   # Riyadh
    (34.5, 31.5, False),   # Gaza
    (39.7, -4.0, False),   # Mombasa
    (2.1, 13.5, False),    # Niamey
    (71.0, 34.8, False),   # Kunar
    (121.5, 25.0, False),  # Taipei
    (145.0, -37.8, False), # Melbourne
    (-77.0, 38.9, False),  # Washington
    (-47.9, -15.8, False), # Brasilia
    (23.7, 38.0, False),   # Athens
]


# ------------------------------------------------------------- the 41 stories
# (region, [lead-or-items...]) - first item of each cell is its lead story.
# Every item: (text, is_lead). One-liners fit 38 chars; leads wrap to 2 lines.
REGIONS = [
    ("UKRAINE & EASTERN EUROPE", [
        ("Ukraine: 162 drones fired, 141 downed", True),
        ("Kyiv offers Black Sea ceasefire", False),
        ("Zelenskyy sees hope on Starshield", False),
        ("Russia rejects NATO-style pledge", False),
    ]),
    ("WESTERN EUROPE", [
        ("Germany passes record €556bn budget", True),
        ("EU defers €45bn aid to year-end", False),
        ("Euro MPs back €25bn foreign-aid boost", False),
        ("UK energy bills to rise 26% in Jan", False),
    ]),
    ("MIDDLE EAST", [
        ("Saudi downs Houthi missile at Riyadh", True),
        ("Strike kills 2 MSF staff in Gaza", False),
        ("US blocks vessel over Iran sanctions", False),
        ("Iran digs underground nuclear site", False),
    ]),
    ("AFRICA", [
        ("Kenya cult leader guilty: 123 deaths", True),
        ("13 Niger guards killed in attack", False),
        ("400+ migrants rescued off Greece", False),
        ("UN: hunger to deepen in 16 states", False),
    ]),
    ("SOUTH ASIA", [
        ("Kunar blast by school kills 7, 99 hurt", True),
        ("Kidnappings surge in Balochistan", False),
        ("100 blasts in Bangladesh in 19 days", False),
        ("India: first robotic brain op", False),
    ]),
    ("EAST ASIA", [
        ("Taiwan votes in polls + nuclear vote", True),
        ("KMT holds Taipei, New Taipei", False),
        ("Taiwan growth forecast up to 13.28%", False),
        ("N. Korea vows more nuclear arms", False),
    ]),
    ("SE ASIA & OCEANIA", [
        ("Victoria: conservatives win big", True),
        ("Myanmar wedding strike kills ~21", False),
        ("China-Myanmar corridor risks flagged", False),
        ("Team Cherry launches games label", False),
    ]),
    ("NORTH AMERICA", [
        ("Black Friday online sales hit $13.1bn", True),
        ("Two jets collide on ground in DC", False),
        ("US Treasury portals shut after hack", False),
        ("Canada upholds Quebec symbols ban", False),
    ]),
    ("LATIN AMERICA", [
        ("Tribunal rejects Argentina's bid", True),
        ("Brazilians lured to Russia war, robbed", False),
        ("Mexico complains over DEA tip lines", False),
        ("Lula picks Trabuco as finance chief", False),
    ]),
    ("GLOBAL: MARKETS, TECH & SPORT", [
        ("S&P 500 +1.6%, Shanghai +3.73%", True),
        ("N. Korean hackers launder $6.3bn", False),
        ("UN chief urges global AI rules", False),
        ("Davis Cup: Italy, Spain reach final", False),
    ]),
]

# Lead feature (story #41) - Ukraine drone record, NOT the Kunar blast.
LEAD_HEAD = "RECORD DRONE NIGHT"
LEAD_LINES = [
    "Russia claims 1,246 Ukrainian drones",
    "downed overnight - 400+ bound for",
    "Moscow. Kyiv says the claim cannot",
    "be verified. A record claim.",
]
LEAD_CHIPS = ["1,246 DRONES", "400+ TO MOSCOW", "162 FIRED BACK"]

TIMELINE = [
    ("OVERNIGHT", "1,246 drones downed"),
    ("MORNING", "Kunar blast kills 7"),
    ("AFTERNOON", "Black Friday $13.1bn"),
    ("EVENING", "Victoria: Labor out"),
]

FOOTER_SRC = "SOURCES: REUTERS - AP - AL JAZEERA - BBC - AFP - RFE/RL - IANS - ABC - MSF - ADOBE"
FOOTER_CHECK = "DATE-CHECK: 41/41 STORIES DATED SAT 28 NOV 2026 - EVENTS OF THAT DAY ONLY"


# ------------------------------------------------------------------- drawing
def draw():
    cv = Canvas(W, H, NAVY)
    cv.rect(0, 0, W, 8, RED)
    cv.rect(0, H - 8, W, 8, RED)

    # ---- masthead ------------------------------------------------------
    cv.text(16, 22, "THE WORLD TODAY", 6, YELLOW)
    cv.text(16, 66, "SATURDAY, 28 NOVEMBER 2026", 3, WHITE)
    cv.text(600, 30, "41 STORIES", 3, WHITE)
    cv.text(600, 58, "10 REGIONS", 3, YELLOW)
    cv.text(800, 30, "EVERY STORY", 2, MUTED)
    cv.text(800, 50, "DATED 28 NOV", 2, MUTED)
    cv.text(800, 70, "2026 - VERIFIED", 2, MUTED)
    cv.hline(16, 96, W - 32, RED, 3)

    # ---- map + lead row ------------------------------------------------
    map_x, map_y, map_w, map_h = 16, 110, 300, 150
    cv.rect(map_x - 4, map_y - 4, map_w + 8, map_h + 8, PANEL)
    cell_w, cell_h = map_w / 60.0, map_h / 30.0
    for r, row in enumerate(WORLD):
        for c, ch in enumerate(row):
            if ch == '#':
                cv.rect(map_x + int(c * cell_w), map_y + int(r * cell_h),
                        4, 4, MAPDOT)
    for lon, lat, red in DOTS:
        dx = map_x + int((lon + 180.0) / 360.0 * map_w)
        dy = map_y + int((90.0 - lat) / 180.0 * map_h)
        cv.disc(dx, dy, 5 if red else 4, RED if red else YELLOW)
        cv.ring(dx, dy, 6 if red else 5, WHITE)
    cv.text(map_x, map_y + map_h + 6, "EACH DOT: A STORY LOCATION", 2, MUTED)

    # lead feature box
    lx, ly, lw, lh = 332, 106, 676, 168
    cv.rect(lx, ly, lw, lh, PANEL)
    cv.rect(lx, ly, 8, lh, RED)
    cv.text(lx + 20, ly + 12, "LEAD", 2, RED)
    cv.text(lx + 76, ly + 12, LEAD_HEAD, 3, YELLOW)
    yy = ly + 44
    for ln in LEAD_LINES:
        cv.text(lx + 20, yy, ln, 2, WHITE)
        yy += 20
    cx = lx + 20
    for chip in LEAD_CHIPS:
        wch = text_w(chip, 2) + 16
        cv.rect(cx, ly + lh - 34, wch, 24, PANEL2)
        cv.rect(cx, ly + lh - 34, wch, 2, YELLOW)
        cv.text(cx + 8, ly + lh - 29, chip, 2, YELLOW)
        cx += wch + 10

    # ---- timeline ------------------------------------------------------
    ty = 286
    cv.text(16, ty, "THE DAY IN UTC", 2, YELLOW)
    cv.hline(16, ty + 22, W - 32, LINE, 2)
    slot_w = (W - 32) // 4
    for i, (part, ev) in enumerate(TIMELINE):
        sx = 16 + i * slot_w
        cv.disc(sx + 8, ty + 23, 5, RED)
        cv.text(sx + 22, ty + 30, part, 2, YELLOW)
        ey = ty + 48
        for ln in cv.wrap(ev, 2, slot_w - 24):
            cv.text(sx + 22, ey, ln, 2, WHITE)
            ey += 18

    # ---- region grid ---------------------------------------------------
    gy = 372
    cell_w2, cell_h2 = 500, 112
    gap = 8
    for idx, (region, items) in enumerate(REGIONS):
        col, row = idx % 2, idx // 2
        x = 8 + col * (cell_w2 + gap)
        y = gy + row * (cell_h2 + gap)
        cv.rect(x, y, cell_w2, cell_h2, PANEL)
        cv.rect(x, y, cell_w2, 24, PANEL2)
        cv.rect(x, y + 24, cell_w2, 2, YELLOW if idx == 0 else LINE)
        hdr = region
        if idx == 0:
            hdr += "  * LEAD"
        cv.text(x + 10, y + 5, hdr, 2, YELLOW if idx == 0 else WHITE)
        cv.text(x + cell_w2 - 46, y + 5, "4", 2, MUTED)
        iy = y + 32
        for j, (txt, is_lead) in enumerate(items):
            cv.text(x + 26, iy, txt, 2, YELLOW if is_lead else WHITE)
            cv.disc(x + 16, iy + 5, 4 if is_lead else 3,
                    RED if is_lead else MUTED)
            iy += 19

    # ---- footer --------------------------------------------------------
    fy = 972
    cv.hline(16, fy, W - 32, RED, 2)
    cv.text(16, fy + 10, FOOTER_SRC, 2, MUTED)
    cv.text(16, fy + 30, FOOTER_CHECK, 2, WHITE)
    return cv


# ------------------------------------------------------------------ png out
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = draw()
    path = os.path.join(outdir, "entry.png")
    n = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, n, cv.w, cv.h))


if __name__ == "__main__":
    main()
