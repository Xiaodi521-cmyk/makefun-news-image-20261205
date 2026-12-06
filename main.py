#!/usr/bin/env python3
"""make.fun bounty entry: Sum up 5 December's world news in one image.

Deterministic, offline, no network, no randomness, no timestamps.
Writes one 1024x1024 PNG to /output/entry.png (or $OUTPUT_PATH).

Run:  python3 main.py
Requires: Pillow (PIL). Standard library otherwise.
"""

import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.environ.get("OUTPUT_PATH", "/output/entry.png")

PAPER = (247, 243, 232)      # warm newsprint
INK = (17, 17, 17)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
GREY = (90, 86, 78)
CARD = (255, 255, 255)
LINE = (200, 192, 172)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """Load a DejaVu font from the standard system path; fall back to PIL's
    built-in bitmap font if the files are absent (same call every run)."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)          # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)            # noqa: E731


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; deterministic."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def explosion(draw, cx, cy, r):
    """Irregular blast, not a sun: fixed jagged radii (deterministic),
    a grey smoke cloud above, and a small bright core. The old version
    was a perfectly symmetric 12-spike starburst, which read as a sun."""
    import math
    # Smoke first (behind the fireball), offset up-left.
    draw.ellipse([cx - r * 0.85, cy - r * 1.25, cx + r * 0.55, cy - r * 0.15],
                 fill=(70, 70, 78))
    draw.ellipse([cx - r * 0.35, cy - r * 1.05, cx + r * 0.95, cy - r * 0.05],
                 fill=(96, 96, 104))
    radii = [1.0, 0.45, 0.8, 0.55, 0.95, 0.4, 0.75, 0.5,
             1.0, 0.45, 0.85, 0.5, 0.9, 0.42, 0.78, 0.55]
    pts = []
    for i, rr in enumerate(radii):
        a = math.pi * i / 8
        pts.append((cx + r * rr * math.cos(a), cy + r * rr * math.sin(a)))
    draw.polygon(pts, fill=(255, 140, 0))
    core = []
    for i, rr in enumerate(radii):
        a = math.pi * i / 8 + math.pi / 16
        core.append((cx + r * rr * 0.45 * math.cos(a),
                     cy + r * rr * 0.45 * math.sin(a)))
    draw.polygon(core, fill=(255, 210, 60))


def skyline(draw, x0, y0, x1, y1):
    """Fixed city silhouette with lit windows."""
    draw.rectangle([x0, y0, x1, y1], fill=(13, 27, 62))
    buildings = [(0, 120, 70, 210), (80, 80, 150, 210), (160, 140, 235, 210),
                 (245, 60, 315, 210), (325, 110, 375, 210)]
    for bx0, by0, bx1, by1 in buildings:
        draw.rectangle([x0 + bx0, y0 + by0, x0 + bx1, y0 + by1],
                       fill=(8, 16, 38))
        for wy in range(by0 + 14, by1 - 8, 26):
            for wx in range(bx0 + 12, bx1 - 10, 26):
                if (wx + wy) % 52 == 0:  # fixed pattern, not random
                    draw.rectangle([x0 + wx, y0 + wy, x0 + wx + 8, y0 + wy + 10],
                                   fill=(255, 214, 90))


def icon(draw, kind, cx, cy, s, color):
    """Small pictogram per story card, drawn from fixed geometry."""
    if kind == "flame":  # China tunnel fire
        draw.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.2),
                      (cx + s * 0.35, cy + s * 0.55), (cx + s * 0.75, cy + s * 0.9),
                      (cx - s * 0.75, cy + s * 0.9), (cx - s * 0.35, cy + s * 0.55),
                      (cx - s * 0.7, cy + s * 0.2)], fill=color)
    elif kind == "mountain":  # Pakistan mine
        draw.polygon([(cx - s, cy + s * 0.8), (cx, cy - s), (cx + s, cy + s * 0.8)],
                     fill=color)
        draw.polygon([(cx - s * 0.28, cy - s * 0.42), (cx, cy - s),
                      (cx + s * 0.28, cy - s * 0.42), (cx, cy - s * 0.05)],
                     fill=WHITE)
    elif kind == "wave":  # Gulf / Hormuz
        for i, yy in enumerate((-0.5, 0.1, 0.7)):
            draw.arc([cx - s, cy + yy * s - s * 0.4, cx + s, cy + yy * s + s * 0.4],
                     start=200, end=340, fill=color, width=5)
    elif kind == "atom":  # Sarov nuclear centre: blast symbol
        import math
        draw.ellipse([cx - s * 0.22, cy - s * 0.22, cx + s * 0.22, cy + s * 0.22],
                     fill=color)
        for i in range(3):
            a = math.pi * i / 3 * 2 - math.pi / 2
            x2, y2 = cx + s * math.cos(a), cy + s * math.sin(a)
            x1, y1 = cx + s * 0.35 * math.cos(a), cy + s * 0.35 * math.sin(a)
            draw.line([x1, y1, x2, y2], fill=color, width=7)
    elif kind == "star":  # US execution / justice
        import math
        pts = []
        for i in range(10):
            r = s if i % 2 == 0 else s * 0.45
            a = math.pi * i / 5 - math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        draw.polygon(pts, fill=color)
    elif kind == "globe":  # world / AI warning
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=5)
        draw.ellipse([cx - s * 0.45, cy - s, cx + s * 0.45, cy + s],
                     outline=color, width=3)
        draw.line([cx - s, cy, cx + s, cy], fill=color, width=3)


def card(draw, x, y, w, h, tag, color, icon_kind, headline, deck):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=2)
    draw.rectangle([x, y, x + 10, y + h], fill=color)
    tx = x + 24
    draw.text((tx, y + 10), tag, font=SANS_B(18), fill=color)
    lines = wrap(draw, headline, SERIF_B(26), w - 130)
    yy = draw_text_block(draw, tx, y + 34, lines, SERIF_B(26), INK, 30)
    deck_lines = wrap(draw, deck, SANS(19), w - 130)
    draw_text_block(draw, tx, yy + 2, deck_lines, SANS(19), GREY, 23)
    icon(draw, icon_kind, x + w - 52, y + h // 2, 30, color)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.rectangle([0, 148, W, 154], fill=GOLD)
    d.text((28, 14), "THE WORLD", font=SERIF_B(72), fill=WHITE)
    d.text((28, 100), "SATURDAY  •  5 DECEMBER 2026  •  ONE DAY, ONE PAGE",
           font=SANS_B(24), fill=(255, 214, 90))

    # ---- Lead story: Ukraine -------------------------------------------
    d.text((28, 172), "LEAD STORY  —  UKRAINE", font=SANS_B(22), fill=(178, 34, 34))
    d.text((28, 202), "Missiles rain on Kyiv", font=SERIF_B(46), fill=INK)
    deck = ("Russian barrage kills at least 12 across Ukraine; missiles hit "
            "Kyiv and Kaniv; a dam near Kharkiv is damaged.")
    draw_text_block(d, 28, 258, wrap(d, deck, SANS(24), 560), SANS(24), INK, 31)
    d.text((28, 372), "123 drones and 25 cruise missiles fired overnight.",
           font=SERIF(19), fill=GREY)
    # illustration: night skyline under attack
    skyline(d, 620, 172, 996, 396)
    explosion(d, 800, 250, 52)
    explosion(d, 920, 320, 30)
    d.line([620, 396, 996, 396], fill=GOLD, width=4)

    # ---- Grid of six stories -------------------------------------------
    d.line([28, 414, 996, 414], fill=INK, width=3)
    cards = [
        ("CHINA", (178, 34, 34), "flame",
         "Tunnel fire kills 26 in Fujian",
         "A truck catches fire in a highway tunnel; at least 26 people die."),
        ("PAKISTAN", (0, 128, 128), "mountain",
         "Mine siege ends in bloodshed",
         "Reko Diq hostage siege ends: 8 hostages and all 7 gunmen dead."),
        ("THE GULF", (0, 90, 180), "wave",
         "F-16 down near Hormuz",
         "US jet crashes off Oman; pilot rescued. Iran claims tankers hit."),
        ("RUSSIA", (140, 30, 30), "atom",
         "Blast kills 5 at nuclear centre",
         "Explosion at the Sarov weapons site; no radiation release reported."),
        ("UNITED STATES", (20, 33, 61), "star",
         "Fort Hood shooter executed",
         "First US military execution in over six decades, by firing squad."),
        ("THE WORLD", (34, 120, 60), "globe",
         "MI6 chief warns on AI",
         "Spy chief urges an AI hotline with China; Gambia votes; 50 killed in Nigeria."),
    ]
    gx, gy, cw, ch, gap = 28, 428, 472, 156, 24
    for i, (tag, color, kind, head, deck) in enumerate(cards):
        x = gx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + 10)
        card(d, x, y, cw, ch, tag, color, kind, head, deck)

    # ---- Ticker ---------------------------------------------------------
    # Cards now end at 916 (was 892); ticker/footer moved down to fill
    # the ~60 px empty paper band that used to sit at the bottom.
    d.rectangle([0, 924, W, 974], fill=NAVY)
    ticker = ("ALSO:  Bolton jailed 6 months  •  Waltz named White House "
              "press secretary  •  Yoon sentence cut to 23 years  •  "
              "Ebola cases pass 12,500")
    tsize = 21
    while d.textlength(ticker, font=SANS_B(tsize)) > 968 and tsize > 10:
        tsize -= 1
    d.text((28, 938), ticker, font=SANS_B(tsize), fill=WHITE)

    # ---- Footer ---------------------------------------------------------
    d.text((28, 988),
           "5 December 2026 — Sources: Reuters, BBC World Service, Horizon, "
           "Open Chronicle, Daily Digest.",
           font=SANS(18), fill=GREY)
    return img


def main():
    img = build()
    out_dir = os.path.dirname(OUT)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    img.save(OUT, format="PNG", optimize=True, compress_level=9)
    print(f"Wrote {OUT} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
