---
title: Extract clean audio from a video
difficulty: easy
tags: [audio, mp3, wav, podcast]
output: mp3
smoke: ffmpeg -y -v error -i $IN -t 1 -vn -c:a libmp3lame -b:a 192k -ar 44100 $OUT
---

# Extract clean audio from a video

Four lines cover almost every case. Pick by what the audio is for.

```bash
# MP3 for listening — 192k is transparent for speech
ffmpeg -i input.mp4 -vn -c:a libmp3lame -b:a 192k -ar 44100 output.mp3

# WAV for editing — no generation loss
ffmpeg -i input.mp4 -vn -c:a pcm_s16le -ar 48000 output.wav

# AAC/M4A at the original quality — no re-encode at all
ffmpeg -i input.mp4 -vn -c:a copy output.m4a

# Mono 16 kHz whisper-friendly WAV for speech-to-text
ffmpeg -i input.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le output.wav
```

## Why each flag

- `-vn` — no video. Without it, FFmpeg writes an audio-only file anyway but wastes time demuxing video packets.
- `-c:a copy` — the fastest and highest quality option when the container already holds AAC. Use it unless you need a different codec.
- `-ar 44100` / `48000` — do not resample "just because". Keep 48 kHz for anything headed to video or broadcast; 44.1 kHz is CD standard.
- `-ac 1 -ar 16000` — exactly what Whisper and most ASR models expect. Feeding them 48 kHz stereo is slower and no more accurate.

## Loudness normalisation

Podcast platforms target −16 LUFS; broadcast targets −23 LUFS. Two-pass is the correct way:

```bash
ffmpeg -i input.mp4 -vn -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
# then re-run with the measured values passed to loudnorm
```

## Gotchas

- A video with no audio track makes `-vn` produce an empty file and a confusing error. Check first: `ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 input.mp4`.
- `libmp3lame` is absent from a few minimal builds; `-c:a aac` into `.m4a` always works.
