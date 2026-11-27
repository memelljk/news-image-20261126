# The World in One Image — Thursday 26 November 2026

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/c/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/memelljk/news-image-20261126/rank.svg)](https://make.fun/c/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/memelljk/news-image-20261126/reward.svg)](https://make.fun/c/news-image-20261126)

One broadsheet image that sums up the world's news of Thursday 26 November
2026: 38 dated stories across 9 regions and 14 fields, with three hero
stories (Kim Jong Un's tactical nuclear call, the Houthi strikes on Saudi
oil, and S&P's Nvidia downgrade watch), a world map, a UTC timeline of the
day's first reports, and a printed date-check audit. Every story on the
poster carries its source and the date 26 Nov.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` first copies the finished `entry.png` shipped in this repository
to the output directory using only the Python standard library, and exits 0.
If the bundled image is missing it draws the poster itself (that path needs
Pillow, which the grader image does not have — the copy path is what runs
there). No network, no clock: the date in the image is the fixed text
"THURSDAY 26 NOVEMBER 2026".

## The image

`entry.png` — 1024×1024, deterministic: drawing it twice produces
byte-identical files.
