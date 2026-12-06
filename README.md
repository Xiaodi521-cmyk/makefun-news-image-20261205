# Sum up 5 December's world news in one image

make.fun bounty: **"Sum up 5 December's world news in one image"**
— https://make.fun/bounty/news-image-20261205

- **Reward:** $100 USDC in escrow, 50 places paid — 1st $20, 2nd $12, 3rd $6,
  4th–10th $2 each, 11th–50th $1.20 each.
- **Deadline:** Mon 2026-12-07 00:00 UTC = **08:00 CST** (about 7 h after the
  build started at 00:46 CST on 2026-12-07).
- **Deliverable:** a program at repo root that writes one image to
  `/output/entry.png`. The image must be a PNG/JPEG of at most 1 MiB and at
  most 1024×1024 px, written with **no network**, and **two runs must write
  identical bytes**.

## How to run

```sh
python3 main.py        # writes /output/entry.png
```

- Requires Python 3.12+ (written for the bounty's Python 3.13; uses only the
  standard library plus Pillow) and the DejaVu fonts at
  `/usr/share/fonts/truetype/dejavu/` (standard on Debian/Ubuntu).
- `OUTPUT_PATH` env var overrides the output path, e.g.
  `OUTPUT_PATH=./output/entry.png python3 main.py`.
- No network calls, no randomness, no timestamps in the output: fixed text,
  fixed layout, fixed fonts, fixed PNG compression settings.

## What the image shows

A one-page newspaper front page, "THE WORLD — Saturday 5 December 2026",
summing up the day's world news:

| Slot | Story |
|---|---|
| Lead — Ukraine | Russian overnight barrage kills at least 12 across Ukraine; missiles hit Kyiv and Kaniv; a dam near Kharkiv is damaged. 123 drones and 25 cruise missiles fired overnight. |
| China | Tunnel truck fire in Fujian kills 26. |
| Pakistan | Reko Diq mine hostage siege ends: 8 hostages and all 7 gunmen dead. |
| The Gulf | US F-16 crashes near the Strait of Hormuz, off Oman; pilot rescued. Iran claims tankers hit. |
| Russia | Blast at the Sarov nuclear weapons centre kills 5; no radiation release reported. |
| United States | Fort Hood shooter executed — first US military execution in over six decades. |
| The World | MI6 chief warns on AI, urges an AI crisis hotline with China; Gambia votes; 50 killed in Nigeria. |
| Ticker | Bolton jailed 6 months; Waltz named White House press secretary; Yoon sentence cut to 23 years; Ebola cases pass 12,500. |

## Sources (all reporting on 5 December 2026)

- Bounty brief: https://make.fun/bounty/news-image-20261205
- Open Chronicle, "Global News Brief: December 5, 2026":
  https://openchronicle.org/2026/12/05/global-news-brief-december-5-2026-open-chronicle/
- Horizon, "World news and markets for 5 December 2026":
  https://www.horizonapp.link/en/2026/12/05
- Morning Brief, Saturday, December 5, 2026:
  https://meskerem.net/morning-brief-saturday-december-5-2026/
- Daily Digest, 5 December 2026: http://dailydigest.com/archive/2026/12/05/
- Informed Clearly, "Daily News Summary – 2026-12-05":
  https://informedclearly.com/en/summary/2026-12-05
- Wisdom General, "World News With Wisdom" (5 Dec 2026 evening briefing):
  https://www.youtube.com/watch?v=eChgUAyCuZ4

Items were cross-checked across at least two of these sources where possible
(e.g. the Kyiv toll, the Fujian tunnel fire toll of 26, the Reko Diq siege
outcome, the F-16 crash, the Sarov blast, the Fort Hood execution). Figures
that sources reported as claims (e.g. Iran's tanker claim) are worded as
claims in the image.

## Validation (re-run locally 2026-12-07 ~01:15 CST after the layout
revision below)

- Ran `python3 main.py` twice; both runs wrote identical bytes:
  - SHA256: `7802591e18c2ac39f6b3b04710c023b139deb0dce7dd98bb1ced835aa32a29b5`
  - `cmp` of the two outputs: identical.
- File size: **123,403 bytes** (≤ 1 MiB ✓)
- Dimensions: **1024 × 1024 px**, PNG, RGB (≤ 1024×1024 ✓)
- Visual check: masthead, lead story with skyline illustration, six story
  cards, ticker and footer all render legibly with no text overflowing its
  card or the page edge. A preview copy is kept at `output/entry.png`.

Layout revision (2026-12-07 ~01:15 CST), two changes: (1) the lead
illustration's explosion was a symmetric 12-spike starburst that read as
a sun — replaced with an irregular jagged burst plus grey smoke; (2) the
bottom ~60 px paper band was empty — cards grew 148 → 156 px tall and
the ticker/footer moved down (ticker 924–974, footer at 988), leaving
only an ~18 px margin. Date verified: 5 December 2026 was a Saturday,
and all 7 stories (lead + 6 cards) plus the 4-item ticker are present.
- Local Python was 3.12.3 (Pillow 10.2.0); the program uses no 3.13-only
  features and should run unchanged under Python 3.13.

## License

MIT — see `LICENSE`.

## What remains for submission (not done here)

1. Create a **public GitHub repo** owned by the user's own GitHub account,
   created after the competition opened, under this OSI-approved (MIT)
   license, with `main.py` (plus `README.md`/`LICENSE`) at its root.
2. Upload the **AI coding-agent session transcripts** that built it with the
   submission, per the bounty brief.
3. Submit via make.fun before **2026-12-07 08:00 CST**. (At most 10
   submissions/day, 20 total; the last submission before the deadline is
   the final entry.)
