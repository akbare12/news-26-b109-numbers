# The World in One Day — Thursday 26 November 2026

[![news-26-b109-numbers](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b109-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b109-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026** — 50 stories
across 10 regions, in a newspaper front-page layout (V105): masthead, timeline strip,
three hero stories, ten story cards, an ALSO column of 37 more stories, a world map
with 13 places that made the news, and a DATE CHECK box.

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather postponement
   in the parade's history; rescheduled to Saturday 28 Nov, 08:30 ET, as an East
   Coast storm brings gusts to 60 mph. `[C]`
2. **IRGC claims 2 tankers hit by mines in Hormuz** — one a supertanker carrying
   2 million barrels; the claim is unverified, UKMTO logs a blast 50 nm west of
   Dubai, Brent $93.8. `[CL]`
3. **Markets rebound as the tariff salvo looks milder** — STOXX +1.6%, MSCI +0.4%
   as Trump's new levies on 14 partners (China 20%, EU 15%) will not stack on July
   tariffs. `[C]`

Every card and every ALSO item carries a literal tag: `[C]` confirmed,
`[R]` reported, `[CL]` claim (not independently verified). Items first reported
on 25 Nov are tagged `[CL]` and dated "25 Nov" in the text. The DATE CHECK box
lists seven stories deliberately left out because they are not 26 November news
(COP31 failed 22 Nov; Shenzhou-24, the Cairo tanker, the Cartagena hostages, the
Australia–Solomon pact and the UK energy rise are 25 Nov; Huawei was convicted
24 Nov).

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow (deterministic: two runs
  produce the same SHA-256). It asserts its own layout: every text box inside its
  panel, every deck wrapped with no word lost, headlines clear of the artwork,
  every map dot on land, dots at least 18 px apart, map labels never overlapping,
  the timeline's first and last items fully inside the strip.
- `main.py` is stdlib-only (`os` + `shutil`): it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` (default `out`). The grader runs with the standard
  library only, so the program never imports Pillow or NumPy.
- `entry.png` is 1024×1024 px and under 1 MiB.

## Build and verify

```sh
python3 gen.py            # renders entry.png (deterministic)
python3 -m venv /tmp/sim-venv && /tmp/sim-venv/bin/python main.py   # stdlib-only sim
sha256sum entry.png       # compare against the sim output below
```

Sources: Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA, FCC.
