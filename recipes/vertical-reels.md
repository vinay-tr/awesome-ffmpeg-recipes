---
title: Turn a landscape clip into 9:16 with a blurred backdrop
difficulty: medium
tags: [vertical, reels, shorts, crop]
output: mp4
smoke: ffmpeg -y -v error -i $IN -t 1 -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:v libx264 -crf 23 -pix_fmt yuv420p $OUT
---

# Turn a landscape clip into 9:16 with a blurred backdrop

Reels, Shorts and TikTok are 1080×1920. Cropping a 16:9 clip to 9:16 throws away two thirds of the
frame. The usual fix is a blurred, enlarged copy of the same clip behind the untouched original.

```bash
ffmpeg -i input.mp4 -filter_complex \
"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2[bg]; \
 [0:v]scale=1080:-2[fg]; \
 [bg][fg]overlay=(W-w)/2:(H-h)/2" \
-c:v libx264 -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k output.mp4
```

## Why each flag

- `force_original_aspect_ratio=increase` then `crop` — fills the 1080×1920 canvas without letterboxing, then trims the overflow. (Filling with `decrease` instead leaves black bars.)
- `boxblur=40:2` — cheap and fast. `gblur=sigma=30` looks better and costs more CPU.
- `scale=1080:-2` — the foreground at full width, height computed, `-2` keeps it even (H.264 requires even dimensions).
- `overlay=(W-w)/2:(H-h)/2` — centres the foreground.

## If the subject is on one side

Crop to a 9:16 window around the subject instead, which keeps full sharpness:

```bash
ffmpeg -i input.mp4 -vf "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920" output.mp4
```

The `(iw-ih*9/16)/2` offset centres the window; replace it with a fixed x to pick a side.

## Gotchas

- Rotated phone footage carries a display matrix. Add `-noautorotate` only if you want the raw orientation — otherwise FFmpeg applies it for you.
- Keep audio at 48 kHz (the platform default) rather than resampling twice.
