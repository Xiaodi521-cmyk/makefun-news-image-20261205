#!/usr/bin/env python3
"""make.fun entry: sum up Saturday 5 December 2026's world news in one image.

A one-page newspaper front page, drawn from scratch with the Python
standard library only: no Pillow, no network, no randomness, no clock.
The picture is rendered into an in-memory RGB canvas, then encoded as a
PNG by hand (zlib + struct + binascii) and written to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png, or $OUTPUT_PATH).

Run:  python3 main.py
"""

import binascii
import hashlib
import math
import os
import struct
import zlib

WIDTH, HEIGHT = 1024, 1024

PAPER = (244, 239, 226)
INK = (18, 18, 18)
NAVY = (16, 32, 64)
NIGHT = (12, 26, 60)
GOLD = (198, 160, 40)
PALE_GOLD = (255, 214, 90)
WHITE = (255, 255, 255)
GREY = (92, 88, 80)
CARD_LINE = (198, 190, 170)
RED = (172, 32, 32)
DARK_RED = (140, 30, 30)
TEAL = (0, 120, 120)
BLUE = (0, 88, 176)
GREEN = (32, 116, 62)

# --- 5x7 bitmap font -----------------------------------------------------
# Each glyph is 7 rows of 5 bits ("1" = ink). Lowercase letters sit on the
# same 7-row grid; a few (g, j, p, q, y) use the bottom row as a descender.
GLYPHS = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2022": ("00000", "00100", "01110", "01110", "00100", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at a scale (each glyph advances 6 units)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines, all within max_width."""
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Canvas:
    """A plain RGB canvas backed by one bytearray."""

    def __init__(self, width, height, background):
        self.w, self.h = width, height
        self.px = bytearray(background * (width * height))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x0, y0, x1, y1, color):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x0, y0, x1, y1, color, width=1):
        self.fill_rect(x0, y0, x1, y0 + width, color)
        self.fill_rect(x0, y1 - width, x1, y1, color)
        self.fill_rect(x0, y0, x0 + width, y1, color)
        self.fill_rect(x1 - width, y0, x1, y1, color)

    def disc(self, cx, cy, r, color):
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-int(ry), int(ry) + 1):
            span = 1.0 - (dy * dy) / float(ry * ry)
            if span < 0:
                continue
            dx = int(rx * math.sqrt(span))
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            if width <= 1:
                self.put(x, y, color)
            else:
                self.disc(x, y, width // 2, color)

    def ring(self, cx, cy, rx, ry, color, dot=3):
        """An ellipse outline drawn as sampled dots (for globes)."""
        for k in range(96):
            a = 2 * math.pi * k / 96
            x = int(round(cx + rx * math.cos(a)))
            y = int(round(cy + ry * math.sin(a)))
            self.fill_rect(x - dot // 2, y - dot // 2,
                           x + dot // 2 + 1, y + dot // 2 + 1, color)

    def polygon(self, points, color):
        """Scanline fill of a simple polygon (fixed point lists only)."""
        pts = [(int(round(x)), int(round(y))) for x, y in points]
        ys = [y for _, y in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, color)

    def text(self, x, y, size, color, string, bold=False):
        """Draw one line of bitmap text; returns the y of the next line."""
        for ch in string:
            glyph = GLYPHS.get(ch)
            if glyph is None:
                raise ValueError("no glyph for character %r" % ch)
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(x + col * size, y + row * size,
                                       x + (col + 1) * size,
                                       y + (row + 1) * size, color)
            if bold:
                # One extra pixel column to the right thickens the strokes.
                for row, bits in enumerate(glyph):
                    for col, bit in enumerate(bits):
                        if bit == "1":
                            self.fill_rect(x + col * size + 1,
                                           y + row * size,
                                           x + (col + 1) * size + 1,
                                           y + (row + 1) * size, color)
            x += 6 * size
        return y + 7 * size

    def paragraph(self, x, y, size, color, string, max_width, leading,
                  bold=False):
        for line in wrap_text(string, size, max_width):
            self.text(x, y, size, color, line, bold=bold)
            y += leading
        return y


# --- illustrations ---------------------------------------------------------

def draw_blast(cv, cx, cy, r):
    """An explosion as a lumpy fireball cloud, not a star or sun: three
    overlapping orange discs form an uneven body, two offset yellow
    discs form the core, three long thin flame tongues lick upward at
    different angles, and grey smoke drifts above it."""
    cv.ellipse(cx - int(r * 0.45), cy - int(r * 1.15),
               int(r * 0.55), int(r * 0.4), (70, 70, 78))
    cv.ellipse(cx + int(r * 0.1), cy - int(r * 0.95),
               int(r * 0.5), int(r * 0.35), (96, 96, 104))
    cv.disc(cx, cy, r, (255, 140, 0))
    cv.disc(cx - int(r * 0.45), cy + int(r * 0.2), int(r * 0.7),
            (255, 140, 0))
    cv.disc(cx + int(r * 0.4), cy + int(r * 0.25), int(r * 0.65),
            (255, 140, 0))
    for ang, length in ((-1.9, 1.9), (-1.35, 1.6), (-0.7, 1.85)):
        tx = cx + int(r * length * math.cos(ang))
        ty = cy + int(r * length * math.sin(ang))
        bx = cx + int(r * 0.4 * math.cos(ang + 0.22))
        by = cy + int(r * 0.4 * math.sin(ang + 0.22))
        bx2 = cx + int(r * 0.4 * math.cos(ang - 0.22))
        by2 = cy + int(r * 0.4 * math.sin(ang - 0.22))
        cv.polygon([(tx, ty), (bx, by), (bx2, by2)], (255, 140, 0))
    cv.disc(cx - int(r * 0.1), cy - int(r * 0.05), int(r * 0.5),
            (255, 210, 60))
    cv.disc(cx + int(r * 0.25), cy + int(r * 0.2), int(r * 0.35),
            (255, 210, 60))


def draw_skyline(cv, x0, y0, x1, y1):
    """A night city skyline: dark towers with a fixed pattern of lit
    windows, two blasts above it."""
    cv.fill_rect(x0, y0, x1, y1, NIGHT)
    towers = [(0, 118, 66, 210), (76, 82, 146, 210), (156, 138, 228, 210),
              (238, 58, 306, 210), (316, 108, 356, 210)]
    for bx0, by0, bx1, by1 in towers:
        cv.fill_rect(x0 + bx0, y0 + by0, x0 + bx1, y0 + by1, (8, 16, 38))
        for wy in range(by0 + 14, by1 - 8, 26):
            for wx in range(bx0 + 12, bx1 - 10, 26):
                if (wx * 7 + wy * 3) % 5 == 0:
                    cv.fill_rect(x0 + wx, y0 + wy, x0 + wx + 8,
                                 y0 + wy + 10, PALE_GOLD)
    draw_blast(cv, x0 + 130, y0 + 88, 46)
    draw_blast(cv, x0 + 268, y0 + 150, 27)


def draw_icon(cv, kind, cx, cy, s, color):
    """One small pictogram per story card, from fixed geometry."""
    if kind == "flame":
        cv.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.1),
                    (cx + s * 0.5, cy + s * 0.6), (cx + s * 0.8, cy + s * 0.9),
                    (cx - s * 0.8, cy + s * 0.9), (cx - s * 0.5, cy + s * 0.6),
                    (cx - s * 0.7, cy + s * 0.1)], color)
    elif kind == "mountain":
        cv.polygon([(cx - s, cy + s * 0.8), (cx, cy - s),
                    (cx + s, cy + s * 0.8)], color)
        cv.polygon([(cx - s * 0.3, cy - s * 0.4), (cx, cy - s),
                    (cx + s * 0.3, cy - s * 0.4), (cx, cy - s * 0.05)],
                   WHITE)
    elif kind == "wave":
        for row, y0 in enumerate((-0.55, 0.05, 0.65)):
            pts = []
            for k in range(13):
                t = k / 12.0
                pts.append((cx - s + 2 * s * t,
                            cy + y0 * s + s * 0.28 * math.sin(t * math.pi * 2)))
            for a, b in zip(pts, pts[1:]):
                cv.line(int(a[0]), int(a[1]), int(b[0]), int(b[1]),
                        color, width=4)
    elif kind == "atom":
        cv.disc(cx, cy, int(s * 0.22), color)
        for i in range(3):
            a = math.pi * i / 3 * 2 - math.pi / 2
            cv.line(int(cx + s * 0.35 * math.cos(a)),
                    int(cy + s * 0.35 * math.sin(a)),
                    int(cx + s * math.cos(a)),
                    int(cy + s * math.sin(a)), color, width=6)
    elif kind == "star":
        pts = []
        for i in range(10):
            r = s if i % 2 == 0 else s * 0.45
            a = math.pi * i / 5 - math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        cv.polygon(pts, color)
    elif kind == "globe":
        cv.ring(cx, cy, s, s, color, dot=4)
        cv.ring(cx, cy, int(s * 0.45), s, color, dot=3)
        cv.line(cx - s, cy, cx + s, cy, color, width=3)


# --- the day's news: Saturday 5 December 2026 -----------------------------
# Every item below was reported on 5 December 2026. Figures sources gave
# as claims are worded as claims here ("Iran claims ...").

LEAD = {
    "kicker": "LEAD STORY \u2014 UKRAINE",
    "headline": "Missiles rain on Kyiv",
    "deck": ("Russian overnight barrage kills at least 12 across Ukraine. "
             "Missiles hit Kyiv and Kaniv, damaging a dam near Kharkiv."),
    "stat": "123 drones and 25 cruise missiles fired.",
}

STORIES = [
    {"tag": "CHINA", "color": RED, "icon": "flame",
     "headline": "Tunnel fire kills 26 in Fujian",
     "deck": "A truck catches fire in a highway tunnel; at least 26 people die."},
    {"tag": "PAKISTAN", "color": TEAL, "icon": "mountain",
     "headline": "Mine siege ends in bloodshed",
     "deck": "Reko Diq hostage siege ends: 8 hostages and all 7 gunmen dead."},
    {"tag": "THE GULF", "color": BLUE, "icon": "wave",
     "headline": "F-16 down near Hormuz",
     "deck": "Jet crashes off Oman; pilot rescued. Iran claims tankers hit."},
    {"tag": "RUSSIA", "color": DARK_RED, "icon": "atom",
     "headline": "Blast kills 5 at nuclear centre",
     "deck": "Blast at Sarov weapons site; no radiation release reported."},
    {"tag": "UNITED STATES", "color": NAVY, "icon": "star",
     "headline": "Fort Hood shooter executed",
     "deck": "First military execution in the US in over six decades."},
    {"tag": "THE WORLD", "color": GREEN, "icon": "globe",
     "headline": "MI6 chief warns on AI",
     "deck": "AI hotline urged with China; Gambia votes; 50 killed in Nigeria."},
]

TICKER = ("ALSO: Bolton jailed 6 months \u2022 Waltz named White House press "
          "secretary \u2022 Yoon sentence cut to 23 years \u2022 Ebola cases "
          "pass 12,500")
FOOTER = "5 December 2026 \u2014 Sources: Reuters, BBC, Horizon, Daily Digest."


def draw_card(cv, x, y, w, h, story):
    cv.fill_rect(x, y, x + w, y + h, WHITE)
    cv.rect(x, y, x + w, y + h, CARD_LINE, width=2)
    cv.fill_rect(x, y, x + 10, y + h, story["color"])
    tx = x + 22
    cv.text(tx, y + 10, 2, story["color"], story["tag"], bold=True)
    draw_icon(cv, story["icon"], x + w - 40, y + 17, 14, story["color"])
    end = cv.paragraph(tx, y + 32, 4, INK, story["headline"],
                       w - 44, 29, bold=True)
    cv.paragraph(tx, end + 4, 3, GREY, story["deck"], w - 44, 20)


def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead.
    cv.fill_rect(0, 0, WIDTH, 140, NAVY)
    cv.fill_rect(0, 140, WIDTH, 146, GOLD)
    cv.text(28, 18, 11, WHITE, "THE WORLD", bold=True)
    cv.text(28, 106, 3, PALE_GOLD,
            "SATURDAY 5 DECEMBER 2026 \u2014 ONE DAY, ONE PAGE", bold=True)

    # Lead story, left; night skyline under attack, right.
    cv.text(28, 162, 3, RED, LEAD["kicker"], bold=True)
    cv.paragraph(28, 192, 6, INK, LEAD["headline"], 588, 44, bold=True)
    cv.paragraph(28, 290, 3, INK, LEAD["deck"], 588, 23)
    cv.text(28, 388, 2, GREY, LEAD["stat"])
    draw_skyline(cv, 640, 162, 996, 400)
    cv.fill_rect(640, 400, 996, 404, GOLD)

    # Divider, then six stories in a 2 x 3 grid.
    cv.fill_rect(28, 420, 996, 423, INK)
    gx, gy, cw, ch, gap = 28, 434, 472, 156, 24
    for i, story in enumerate(STORIES):
        x = gx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + 10)
        draw_card(cv, x, y, cw, ch, story)

    # Ticker and footer.
    cv.fill_rect(0, 930, WIDTH, 978, NAVY)
    cv.paragraph(28, 938, 2, WHITE, TICKER, 968, 18, bold=True)
    cv.text(28, 986, 2, GREY, FOOTER)
    return cv


# --- PNG encoding (standard library only) ----------------------------------

def _chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", binascii.crc32(body) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        i = y * cv.w * 3
        raw += cv.px[i:i + cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def output_path():
    if os.environ.get("MAKEFUN_OUTPUT_DIR"):
        return os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    return os.environ.get("OUTPUT_PATH", "/output/entry.png")


def main():
    data = encode_png(build())
    path = output_path()
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    print("Wrote %s (%dx%d, %d bytes, sha256=%s)"
          % (path, WIDTH, HEIGHT, len(data),
             hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
