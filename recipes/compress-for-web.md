---
title: Compress a video for the web
difficulty: easy
tags: [compression, h264, web]
output: mp4
smoke: ffmpeg -y -v error -i $IN -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart $OUT
---

# Compress a video for the web

The default encode from most editors is far larger than it needs to be. CRF 23 with H.264 is
visually transparent for most screen recordings and talking heads, and `+faststart` moves the
metadata to the start of the file so playback begins before the download finishes.

```bash
ffmpeg -i input.mp4 \
  -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  output.mp4
```

## Why each flag

- `-crf 23` — constant quality. Lower is bigger and better; 18 is near-lossless, 28 is fine for thumbnails. Use CRF, not a bitrate target, unless you are hitting a hard upload limit.
- `-preset slow` — spends more CPU to get a smaller file at the same CRF. `medium` is the usual compromise; `veryslow` rarely earns its time.
- `-pix_fmt yuv420p` — chroma subsampling that every browser and every TV can decode. Without it, a screen recording from a Mac can come out `yuv444p` and refuse to play in Safari.
- `-movflags +faststart` — relocates the `moov` atom. This is the single most common reason a self-hosted video "buffers forever".
- `-b:a 128k` — AAC at 128 kbps is transparent for speech; go to 192k only for music.

## Check the result

```bash
ffprobe -v error -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 output.mp4
```

## Gotchas

- If the source is 10-bit (`yuv420p10le`), the encode will fail or look washed out unless you convert: add `-vf format=yuv420p`.
- A file that got *bigger* usually means the source was already compressed harder than CRF 23 — raise CRF instead of forcing a bitrate.
- Two-pass encoding exists for a hard size budget. For the web, CRF plus a max bitrate (`-maxrate 4M -bufsize 8M`) is easier to reason about.
