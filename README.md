# The World in One Day — 27 November 2026

[![Competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/ahh955/News-image-27/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/ahh955/News-image-27/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper front page summing up Friday, 27 November 2026 in
36 stories across 6 regions — drawn flat, no photos, every story labelled
for how it is known (CONFIRMED / OFFICIAL / REPORTED / CLAIM / ONGOING).

Built for the make.fun bounty
[news-image-20261127](https://make.fun/bounty/news-image-20261127):
"Sum up 27 November's world news in one image".

## How it is made

`build_image.py` draws `entry.png` (1024×1024, deterministic) with PIL:
a big serif date headline, a red DATE CHECK bar, three illustrated lead
panels, an IN NUMBERS strip of confirmed figures only, a world map with
numbered dots, and a numbered ALSO ON list of 33 more stories.

`main.ts` is the entrypoint: it copies `entry.png` to `/output/entry.png`
after checking the PNG signature, the 1024×1024 size and the 1 MiB limit.
