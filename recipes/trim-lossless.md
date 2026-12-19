---
title: Cut a clip without re-encoding
difficulty: easy
tags: [trim, cut, stream-copy, speed]
output: mp4
smoke: ffmpeg -y -v error -ss 0 -i $IN -t 1 -c copy -avoid_negative_ts make_zero $OUT
---

# Cut a clip without re-encoding

`-c copy` moves the compressed packets instead of decoding and re-encoding them. A 10-minute cut
takes about a second and loses nothing.

```bash
ffmpeg -ss 00:01:30 -to 00:02:15 -i input.mp4 -c copy -avoid_negative_ts make_zero output.mp4
```

## Why each flag

- `-ss` **before** `-i` — seeks in the input. Fast (keyframe-accurate) and is what you want for speed. Put `-ss` after `-i` and FFmpeg decodes from the start, which is precise but slow.
- `-to 00:02:15` — end timestamp **in input time**, because it follows `-ss` before `-i`.
- `-c copy` — no re-encode. Video and audio streams are copied byte for byte.
- `-avoid_negative_ts make_zero` — rebases timestamps so the output starts at zero. Without it, some players show a black first frame or refuse to seek.

## Gotchas

Stream copy can only cut on keyframes. If the cut lands mid-GOP you get a frozen first second, or
a short black segment. Two options:

```bash
# 1. Re-encode only the video, keep audio
ffmpeg -ss 90 -to 135 -i input.mp4 -c:v libx264 -crf 20 -c:a copy output.mp4

# 2. Keep copy speed but snap the cut to the previous keyframe
ffmpeg -ss 90 -i input.mp4 -t 45 -c copy -copyts output.mp4
```

## Verify the cut is where you asked

```bash
ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,flags -of csv=p=0 output.mp4 | head -3
```

The first packet should be a keyframe (`K_`) at or near `0.000000`.
