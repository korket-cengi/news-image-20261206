[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/korket-cengi/news-image-20261206/rank.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/korket-cengi/news-image-20261206/reward.svg)](https://make.fun/c/news-image-20261206)

# The World in One Day — Sunday, 6 December 2026

A one-page newspaper that sums up the world's news of Sunday 6 December 2026
in a single image, built for the [make.fun](https://make.fun/c/news-image-20261206)
bounty "Sum up 6 December's world news in one image".

## What it shows

- **Lead story:** the firing squad execution at Fort Hood — Nidal Hasan,
  who killed 13 soldiers in 2009, is executed on Saturday 5 December, the
  first U.S. military execution since 1961.
- **Second story:** 8 hostages dead and 7 gunmen killed at Barrick's Reko Diq
  mine camp in Balochistan, Pakistan.
- **The day on the map:** 8 stories plotted across 6 continents.
- **12 more stories:** the CIA chief on Putin and Ukraine, Hegseth's
  $1.5 trillion Pentagon ask, the Fujian tunnel fire, TSMC's fifth Arizona
  fab, Nvidia's delayed 10-Q, Labour's recount win in New Zealand,
  Bolsonaro leaving hospital, the Gambia vote count, the Bondi Beach
  commemoration, China's satellite weapon test, a fatal shark attack in
  New South Wales, and the UK spy chief's warning on AI disinformation.
- **Also today:** Haaser's first World Cup super-G win and the U.S. probe
  into whether friendly fire downed its F-16 off Iran. Every story names
  its source and its date; all events of Sunday, 6 December 2026, sourced
  from Reuters, AP, CNN, WSJ, BBC and CCTV.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole newspaper
procedurally — masthead, headlines, map, illustrations and every letter from a
hand-written 5×7 bitmap font — and writes `entry.png`. No network, no downloaded
assets, no randomness: two runs produce byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output: a 1024×1024 PNG (`out/entry.png`, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).
