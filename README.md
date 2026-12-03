# news-image-20261203-entry

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/wisnugeraha/news-image-20261203-entry/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/wisnugeraha/news-image-20261203-entry/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper front page summing up the world news of Thursday 3 December
2026, drawn entirely in code with Pillow: one lead story (Kim Jong Un's
state visit to China — the first by a North Korean leader in 44 years)
plus four more stories (Warren Buffett dies at 96; Israel demolishes six
settler outposts in the West Bank; a migrant boat capsizes off Mauritania,
224 dead; Nvidia chief Jensen Huang faces a public Senate hearing on AI
chips reaching China), with a ticker of three further stories from the
same day.

Every story was verified against reporting in the Reuters world-news
summary dated 3 December 2026 and same-day coverage (Reuters, CNN, AP,
WSJ). No photographs, no network at run time.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png`: a 1024x1024 PNG under 1 MiB. Two runs produce
byte-identical output.

---

<sub>Entered on [make.fun](https://make.fun/bounty/news-image-20261203)</sub>
