---
title: Make a good-looking GIF (two-pass palette)
difficulty: medium
tags: [gif, palette, demo]
output: gif
smoke: ffmpeg -y -v error -i $IN -t 1 -filter_complex "[0:v]fps=12,scale=320:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" $OUT
---

# Make a good-looking GIF

A one-pass GIF uses a fixed 256-colour palette and comes out muddy. Generate a palette from the
actual clip first, then map the clip onto it. The difference is not subtle.

```bash
# 1. palette from the clip itself
ffmpeg -i input.mp4 -vf "fps=12,scale=480:-1:flags=lanczos,palettegen" palette.png

# 2. render using that palette
ffmpeg -i input.mp4 -i palette.png \
  -lavfi "fps=12,scale=480:-1:flags=lanczos [x]; [x][1:v] paletteuse" \
  output.gif
```

## Why each flag

- `fps=12` — GIF delays are quantised to 10 ms. Above ~15 fps the file size grows and the motion does not visibly improve.
- `scale=480:-1` — width 480 is a good default for README embeds; `-1` keeps the aspect ratio (and `scale` rounds to even numbers by itself).
- `flags=lanczos` — the sharpest downscale filter. The default `bilinear` looks soft on text.
- `palettegen` — builds a 256-colour table from your frames rather than a generic one.
- `paletteuse` — maps every frame onto that table, with dithering.

## Gotchas

A GIF of a 30-second screen recording is 40 MB. Use MP4/WebM with `<video autoplay muted loop>`
and keep GIFs for short loops. If you need a GIF, keep it under 5 seconds and under 10 MB.

## Faster alternative

`gifski` produces better GIFs than FFmpeg's palette path and is worth the install for
anything user-facing:

```bash
ffmpeg -i input.mp4 -vf "fps=12,scale=480:-1" -f yuv4mpegpipe - | gifski -o output.gif -
```
