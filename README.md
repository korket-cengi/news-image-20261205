[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/korket-cengi/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/korket-cengi/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

# The World in One Day — Saturday, 5 December 2026

A one-page newspaper that sums up the world's news of Saturday 5 December 2026
in a single image, built for the [make.fun](https://make.fun/c/news-image-20261205)
bounty "Sum up 5 December's world news in one image".

## What it shows

- **Lead story:** a U.S. F-16 goes down near the Strait of Hormuz; the pilot is
  rescued by an unmanned drone boat, Iran claims a missile hit, Washington says
  the cause is not yet known.
- **Second story:** the firing squad execution at Fort Hood — the first U.S.
  military execution in 65 years.
- **The day on the map:** 8 stories plotted across 6 continents.
- **12 more stories:** Gambia votes, the Riyadh missile interception, the Reko Diq
  hostages, the Tunisia boat sinking, India's rate rise, AI principles from
  King Charles III, the Papua death toll, the World Chess Championship, Tesla FSD
  in China, Iran dialogue, the Lebanon grenade attack, and John Bolton's sentence.
- **Also today:** the Sarov blast and the G20 summit. All events of Saturday,
  5 December 2026, sourced from Reuters, AP, CNN and BBC.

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
