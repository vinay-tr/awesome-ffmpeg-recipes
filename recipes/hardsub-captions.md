---
title: Burn subtitles into the video
difficulty: easy
tags: [subtitles, captions, srt, accessibility]
output: mp4
smoke: ffmpeg -y -v error -i $IN -t 1 -vf "subtitles=/tmp/ffr-subs.srt:force_style='FontName=DejaVu Sans,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=60'" $OUT
---

# Burn subtitles into the video

Most social platforms auto-caption badly, and some viewers watch muted. Burning the subtitles in
guarantees they exist and that they are styled the way you designed them.

```bash
ffmpeg -i input.mp4 \
  -vf "subtitles=captions.srt:force_style='FontName=Inter,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Shadow=0,Alignment=2,MarginV=60'" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy output.mp4
```

## Why each flag

- `subtitles=file` — the libass filter. It reads SRT, VTT and ASS; ASS carries styling, so prefer it when you need per-word effects.
- `force_style=` — overrides the subtitle file's styling. Comma-separated, single-quoted, no spaces around `=`.
- `PrimaryColour=&H00FFFFFF` — ASS colours are **BGR with an alpha prefix**, not RGB. White is `&H00FFFFFF`, black is `&H00000000`, and `&H0000FFFF` is yellow, not blue.
- `Outline=2` — a 1–2 px black outline is what keeps text readable over bright footage.
- `Alignment=2` — bottom centre. `MarginV=60` lifts it clear of the platform's own UI.
- `-c:a copy` — subtitles do not touch audio; copying skips a needless re-encode.

## Gotchas

- The `subtitles` filter needs libass. Static builds sometimes omit it — check with `ffmpeg -filters | grep subtitles`.
- Paths containing `:` or spaces must be escaped: `subtitles='my\:file.srt'` or use `-filter_complex`.
- If the timing is off after a trim, fix the SRT first rather than applying `setpts` to the subtitles.
- `-c:v libx264 -crf 20` because burned-in text is sharp edges: it compresses badly at CRF 28.
