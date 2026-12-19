---
title: Change playback speed and keep the pitch
difficulty: medium
tags: [speed, audio, atempo, setpts]
output: mp4
smoke: ffmpeg -y -v error -i $IN -t 1 -filter_complex "[0:v]setpts=0.5*PTS[v];[0:a]atempo=2.0[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 23 -pix_fmt yuv420p $OUT
---

# Change playback speed and keep the pitch

Speeding video up without touching audio produces drifting sync. Speeding audio up with the wrong
filter gives you chipmunks. The pair below is what you actually want.

```bash
# 2x speed, natural pitch
ffmpeg -i input.mp4 -filter_complex \
"[0:v]setpts=0.5*PTS[v];[0:a]atempo=2.0[a]" \
-map "[v]" -map "[a]" -c:v libx264 -crf 23 -pix_fmt yuv420p output.mp4
```

## The maths

- Video: `setpts=FACTOR*PTS` where `FACTOR = 1 / speed`. 2× speed → `0.5*PTS`. Half speed → `2*PTS`.
- Audio: `atempo=SPEED`, directly.
- `atempo` accepts **0.5 to 100** in current FFmpeg, but quality drops outside 0.5–2.0. For 4×, chain two filters: `atempo=2.0,atempo=2.0`.

## Without an audio track

```bash
ffmpeg -i input.mp4 -vf "setpts=0.5*PTS" -an -c:v libx264 -crf 23 output.mp4
```

## Timelapse from a stills sequence

Different tool for a different job — drop frames rather than speed up time:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -crf 20 -pix_fmt yuv420p output.mp4
```

## Gotchas

- `-map` is required when you build streams in `-filter_complex`; otherwise FFmpeg may pick the unmodified input stream.
- Long clips at 4× with `atempo` chains get noticeably thin. Consider a light `equalizer` or just mute and add music.
