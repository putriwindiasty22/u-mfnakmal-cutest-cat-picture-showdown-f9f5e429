# Cutest Cat Picture Showdown

[![Bounty](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)
[![Rank](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/putriwindiasty22/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/rank.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)
[![Reward](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/putriwindiasty22/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/reward.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)

An entry for the [Cutest Cat Picture Showdown](https://make.fun/c/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429) on make.fun.

## The picture

A ginger kitten with huge sparkling eyes, pink blush and long whiskers sits
in warm afternoon light, staring straight at you with its paws tucked in
front of it. Beside it lies its favourite toy — a ball of pink yarn with a
loose thread curling across the floor — while a little blue butterfly drifts
past and tiny hearts float in the golden, bokeh-dotted air. The whole scene
is drawn to feel soft, sunny and instantly huggable: one small story, one
very cute cat.

## How it works

- `gen.py` draws the picture from scratch with Pillow (no network, no
  external assets, no AI model call). It renders at 2× resolution and
  downscales to 1024×1024 for smooth anti-aliased edges, then saves
  `entry.png` (a valid PNG, well under the 1 MiB gate).
- `main.ts` is the entrypoint: it copies `entry.png` to
  `$OUTPUT_DIR/entry.png` (default `/output`), creating the directory first,
  and validates the file before and after copying — PNG signature, IHDR
  dimensions (≤ 1024×1024) and byte size (≤ 1 MiB).

Run it locally:

```sh
python3 gen.py
OUTPUT_DIR=./output node main.ts
```

Referral code: `j9d1a2d9`

## License

MIT — see [LICENSE](LICENSE).
