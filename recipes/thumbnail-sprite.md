---
title: Build a thumbnail sprite sheet for a scrubber
difficulty: medium
tags: [thumbnails, sprite, ui, video-player]
output: jpg
smoke: ffmpeg -y -v error -i $IN -t 1 -vf "fps=2,scale=160:-1,tile=4x4" -frames:v 1 $OUT
---

# Build a thumbnail sprite sheet for a scrubber

A video player that shows a preview frame while you drag needs a single image of many frames, plus
the maths to find the right tile. One request instead of hundreds.

```bash
ffmpeg -i input.mp4 \
  -vf "fps=1/2,scale=160:-1,tile=10x10" \
  -frames:v 1 sprite.jpg
```

## Why each flag

- `fps=1/2` — one frame every two seconds. A 10×10 grid therefore covers 200 seconds per sheet.
- `scale=160:-1` — tile width in pixels. Height follows the aspect ratio.
- `tile=10x10` — grid layout. `-frames:v 1` stops after the first completed sheet.
- `sprite.jpg` — JPEG is right here: these are throwaway previews and JPEG keeps the file small.

## The maths a player needs

With `cols`, `rows` and `interval` seconds per tile:

```
tileIndex = floor(currentTime / interval)
x = (tileIndex % cols) * tileWidth
y = floor(tileIndex / cols) * tileHeight
background-position: -x px -y px
```

## Long videos

Generate several sheets instead of one enormous one, and keep the numbering aligned with the
`%03d` output pattern:

```bash
ffmpeg -i input.mp4 -vf "fps=1/2,scale=160:-1,tile=10x10" -frames:v 20 sprite_%03d.jpg
```

## Gotchas

- `tile` silently pads the final sheet with black tiles if the video is shorter than `cols × rows × interval`. Compute the expected count and trim the player's index range.
- Sheet dimensions must stay under the platform's texture limit (usually 8192 px). 10×10 at 160 px wide is 1600 px — comfortable.
