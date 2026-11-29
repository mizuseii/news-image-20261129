# 29 November 2026 — Spain votes, Taiwan's nuclear yes, Hormuz tankers hit: 45 stories, 9 regions in one image

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/mizuseii/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/mizuseii/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A [make.fun](https://make.fun) bounty entry: a program that writes one image
summing up the world's news of **Sunday 29 November 2026** to
`/output/entry.png`.

## The image

A 1024×1024 newspaper-style infographic, drawn at build time with pure
Python 3.13 standard library (`draw_news.py` — a small 5x7 bitmap font, a
canvas, and a hand-rolled PNG encoder; no network, deterministic bytes):

- **Lead — Spain votes:** 38.7m Spaniards vote in a snap general election
  that could end eight years of Socialist rule; polls point to a PP lead
  (31%), PSOE 29%, Vox 18%.
- **45 stories across 9 regions:** Europe, Middle East, Asia-Pacific,
  Americas, Africa, Markets & Economy, Science & Health, Sport, and Culture
  & World — from two tankers exploding on mines off Hormuz and Taiwan's
  nuclear referendum passing (62% yes) to Black Friday online sales hitting
  $13.1bn, the Davis Cup final in Bologna, and the WHO's record-low measles
  deaths (72,000).
- **A UTC timeline** of the day in order, a **numbers panel** (38.7m voters,
  62% yes, $13.1bn, 72,000, 383,000, 9) and a **sources footer** (Reuters,
  BBC, The Guardian, AP, AFP, ANI, WHO, PANA, AfricaFrontPage) with a date
  check: 29 November 2026 was a Sunday.

Every event pictured happened, or was first reported, on 29 November 2026.

## Run it

```sh
python3 draw_news.py        # regenerates entry.png (identical bytes every run)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```
