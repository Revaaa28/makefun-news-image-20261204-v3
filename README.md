# The World in One Day — Friday 4 December 2026

A one-image summary of the world's news of Friday 4 December 2026, built for
the make.fun `news-image-20261204` bounty: 33 sourced stories, 13 pictured
and numbered, with the day's late results folded in — the drawn Game 9 in
Geneva, South Africa's 123-run series win, and the evening's football —
plus a results box, a date-check strip, and a map whose pins match the
numbered stories.

[![make.fun bounty](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Revaaa28/makefun-news-image-20261204-v3/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Revaaa28/makefun-news-image-20261204-v3/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

## How it works

- `draw.py` renders the poster locally with Pillow at a native 1024×1024,
  using flat fills only, and writes `entry.png`. Every text block is
  measured while drawing; the renderer reports any overflow so copy is
  trimmed rather than shrunk.
- `entry.png` is the committed, pre-rendered poster.
- `main.py` is the submitted program. It uses only the Python standard
  library (the grading environment has no Pillow): it copies `entry.png`
  into the directory named by `MAKEFUN_OUTPUT_DIR` (default `/output`).

## License

MIT — see `LICENSE`.
