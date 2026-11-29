# THE WORLD TODAY — Saturday, 28 November 2026 (Variant 3: Region Grid)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Indrawan89/makefun_news_28_v3/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Indrawan89/makefun_news_28_v3/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One image summing up the world's news of **Saturday, 28 November 2026**:
**41 dated stories from 10 regions**, arranged in a region grid — not one
country, not one beat. Lead story: Russia's record claim of 1,246 Ukrainian
drones shot down overnight.

## The image

`main.py` (Python 3.13, standard library only) draws the poster
deterministically and writes it to `/output/entry.png` (1024×1024 PNG,
~29 KB). No network, no randomness, no clock — every run writes identical
bytes.

Layout, top to bottom:

- Masthead: **THE WORLD TODAY — Saturday, 28 November 2026**, 41 stories,
  10 regions, every story dated 28 Nov 2026.
- Dotted world map with a dot per story location, beside the **LEAD**
  feature (record drone night) with stat chips.
- **THE DAY IN UTC** timeline: overnight → morning → afternoon → evening.
- Region grid, 2 columns × 5 rows, 4 stories per region.
- Footer: sources + date-check result (41/41 stories dated 28 Nov 2026).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
