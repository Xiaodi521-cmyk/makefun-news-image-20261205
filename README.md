# One day's world news, one image — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Xiaodi521-cmyk/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Xiaodi521-cmyk/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A make.fun entry for **"Sum up 5 December's world news in one image"**
(competition `news-image-20261205`, $100 in prizes across 50 places:
1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20).
Deadline: **2026-12-07 00:00 UTC (08:00 CST)**.
Bounty page: https://make.fun/bounty/news-image-20261205

The deliverable is a program at the repository root that writes a single
image to `/output/entry.png`: a PNG no larger than 1 MiB and no bigger
than 1024×1024 px, produced with no network, and byte-identical across
two runs.

## Running it

```sh
python3 main.py        # writes /output/entry.png
```

- Python 3.12+ (written for the bounty’s Python 3.13). **Standard library
  only** — no Pillow, no other packages, no system fonts. The picture is
  drawn into an in-memory RGB canvas with a small rasteriser written for
  this entry, text comes from a 5×7 bitmap font defined in the file, and
  the PNG itself is encoded by hand (`zlib` + `struct` + `binascii`).
- `MAKEFUN_OUTPUT_DIR` (the kit starter’s convention) or `OUTPUT_PATH`
  overrides where the file goes, e.g.
  `MAKEFUN_OUTPUT_DIR=./output python3 main.py`.
- Nothing in the output depends on the time, the network, or chance:
  fixed text, fixed layout, fixed compression, so two runs write the
  same bytes.

## What the image shows

A one-page newspaper front page, “THE WORLD — Saturday 5 December 2026”:

| Slot | Story |
|---|---|
| Lead — Ukraine | Russian overnight barrage kills at least 12 across Ukraine; missiles hit Kyiv and Kaniv, damaging a dam near Kharkiv. 123 drones and 25 cruise missiles fired. |
| China | Tunnel truck fire in Fujian kills 26. |
| Pakistan | Reko Diq mine hostage siege ends: 8 hostages and all 7 gunmen dead. |
| The Gulf | F-16 down near Hormuz — jet crashes off Oman; pilot rescued. Iran claims tankers hit. |
| Russia | Blast at the Sarov nuclear centre kills 5; no radiation release reported. |
| United States | Fort Hood shooter executed — first US military execution in over six decades. |
| The World | MI6 chief warns on AI; AI hotline urged with China; Gambia votes; 50 killed in Nigeria. |
| Ticker | Bolton jailed 6 months; Waltz named White House press secretary; Yoon sentence cut to 23 years; Ebola cases pass 12,500. |

5 December 2026 was a Saturday (checked with `date -d 2026-12-05`).
Figures that the sources reported as claims — Iran’s tanker claim — are
worded as claims in the image, not as facts.

## Sources (all reporting on 5 December 2026)

- Open Chronicle, “Global News Brief: December 5, 2026”
- Horizon, “World news and markets for 5 December 2026”
- Morning Brief, Saturday, December 5, 2026
- Daily Digest, 5 December 2026
- Informed Clearly, “Daily News Summary – 2026-12-05”
- Wisdom General, “World News With Wisdom” (5 Dec 2026 evening briefing)

Stories were cross-checked across at least two of these where possible
(the Kyiv toll, the Fujian tunnel toll of 26, the Reko Diq outcome, the
F-16 crash, the Sarov blast, the Fort Hood execution).

## Validation (2026-12-07, in the recording session)

- Ran `python3 main.py` twice with `MAKEFUN_OUTPUT_DIR` set to the
  repo’s `output/`; both runs wrote identical bytes (`cmp` clean):
  - SHA256: `9eb399b1a26abbfc4471efd2706f2ac35fd2d992b8620fb212bcd67f088b6a35`
- File size: **22,952 bytes** (≤ 1 MiB ✓)
- Dimensions: **1024 × 1024 px**, PNG, RGB (≤ 1024×1024 ✓)
- Visual check of the generated image: masthead with the date, lead
  story with a night skyline and fireball illustration, six story cards
  with pictograms, ticker and footer — all legible, no text overflowing
  its card or the page edge. Two layout defects found during the visual
  checks were fixed in this session: card icons overlapping headline
  text (icons moved to the tag row) and the lead illustration’s blast
  reading as a star/sun (redrawn as a lumpy fireball cloud with smoke
  and uneven flame tongues).
- The program also compiles cleanly under `python3 -m py_compile`.

## License

MIT — see `LICENSE`.
