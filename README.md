[![make.fun · u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/inifikry/cat-sofa-innocent-v2-makefun/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/inifikry/cat-sofa-innocent-v2-makefun/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

# The Cat Who Definitely Didn't Touch the Sofa

A procedural flat illustration of an orange cat sitting beside a wrecked
teal sofa, wearing its most innocent face. Halo floating, paws pressed
together, eyes glistening up at the viewer. The sofa disagrees: claw
tears with stuffing bulging out, a cat-shaped dent pressed into the back
cushion, a toppled cushion on the rug, fur tufts everywhere, a crooked
picture frame, and one last puff of stuffing stuck to the cat's paw,
another on its tail, and a third perched between its ears.

## How it works

`main.py` uses only the Python standard library (`math`, `os`, `struct`,
`zlib`). It rasterizes the scene at 2048x2048 with scanline primitives
(ellipses, polygons, rounded rectangles, thick beziers), box-downsamples
to 1024x1024 for smooth edges, and encodes the PNG by hand. No image
assets, no third-party packages, fully deterministic.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024).
