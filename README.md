# The World in One Day — Sunday 6 December 2026

A one-page newspaper front page summarising the day's world news in a
single 1024x1024 image: the first U.S. military execution since 1961 at
Fort Hood, the Reko Diq mine attack in Pakistan, a map of eight stories
across six continents, and a twelve-story grid — every story named with
its source and date.

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/korket-cengi/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/korket-cengi/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

## How it is made

`main.py` is a single self-contained Python script (standard library
only). It draws the whole page — masthead, lead story, second story,
world map strip and story grid — with a small 5x7 bitmap font and a
hand-written PNG encoder, then writes `news-image-20261206.png`.

```sh
python3 main.py
```

The output is deterministic: running it twice produces byte-identical
files.
