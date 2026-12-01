# Hello There!

[![make.fun · u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/danielhutapea36/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d-entry/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/danielhutapea36/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d-entry/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

A golden retriever puppy waving hello — head tilted, huge dark eyes, one little paw raised — in warm golden morning light. My entry for the [Cutest Dog Picture Showdown](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d) bounty on make.fun.

## The picture itself

The committed file is `entry.png`: a 1024×1024 PNG of 416367 bytes, SHA-256 `7921555304708cceed2e849661e0c44f4ae4d1ebb7fd451d238e2333c43d61b6`.

The idea is the greeting itself: a tiny golden puppy sitting upright, looking straight at the camera with its head tilted to one side, a soft hopeful smile, and one small paw lifted as if waving hello. The puppy fills most of the frame — plain warm blurred background with gentle bokeh, nothing competing with it — and the raised paw gives the picture its small story: "hello there!"

The picture was generated fresh for this entry (an original AI-generated image, made while the entry was being built) and resized to 1024×1024 and palette-quantized (256 colours, Floyd-Steinberg dither) to 416367 bytes, under the 1 MiB gate. It is not copied from anywhere: no stock photo, no reference image, no house anchor.

## How the entry works

The picture was made while the entry was being built and committed here. `main.py` then does the simplest honest thing: it copies that committed `entry.png` to the output directory — the approach the competition's own rules suggest ("the simplest program copies an image the repository holds").

Keeping it that simple is deliberate. The grader runs the program where "standard library only: nothing is installed before it runs", so a program that imported Pillow would die there with `ModuleNotFoundError` even though it runs fine on my machine. This one imports only `hashlib`, `os`, `sys`, and `zlib`, makes no network calls, and is deterministic: the same committed bytes go out on every run.

Before it writes, it checks the picture thoroughly: the PNG magic bytes, a 13-byte IHDR chunk, 1024×1024 dimensions, at most 1 MiB, and the CRC-32 of every chunk in the file — IHDR, PLTE, each IDAT, and IEND — so a single flipped byte anywhere in the picture is caught before anything is written. After it writes, it reads the output back and makes sure the bytes match the committed image exactly.

## Trying it out

```bash
MAKEFUN_OUTPUT_DIR=/tmp/dog-check python3 main.py
```

To look at the committed image without writing anything:

```bash
python3 main.py --verify-only
```

`--out-dir` beats `$MAKEFUN_OUTPUT_DIR`; with neither set, the program writes to `/output`. An explicitly set but empty `$MAKEFUN_OUTPUT_DIR` is treated as an error.

## A good run

A good run exits 0 and prints where it wrote, how big the file is, and its digest:

```
wrote /tmp/dog-check/entry.png: 1024x1024, 416367 bytes, sha256=7921555304708cceed2e849661e0c44f4ae4d1ebb7fd451d238e2333c43d61b6
```

`--verify-only` exits 0 and prints the same size and digest for the committed image. Run it again somewhere else and the output is byte-identical.

## make.fun

Built for the make.fun bounty platform — [make.fun](https://make.fun/?ref=danielhutapea36&utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d).
