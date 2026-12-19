# Awesome FFmpeg recipes

Copy-paste FFmpeg commands with the exact flags, the reason behind each one, and a **real smoke test** that runs them against a generated clip.

Most FFmpeg snippets on the internet are a single line with no explanation, and half of them no longer work on a current build. Every recipe here has five parts: the command, why each flag is there, the maths when there is maths, the failure modes, and a `smoke:` command that CI actually executes.

```
recipes/
├── compress-for-web.md      H.264 + CRF 23 + faststart
├── gif-from-video.md        two-pass palette, not muddy one-pass
├── hardsub-captions.md      burned-in subtitles that stay readable
├── vertical-reels.md        16:9 → 9:16 with a blurred backdrop
├── trim-lossless.md         cut without re-encoding
├── speed-with-pitch.md      change speed, keep the audio natural
├── extract-audio.md         mp3/wav/m4a, plus ASR-ready mono 16 kHz
└── thumbnail-sprite.md      one image for a scrubbing preview
```

## Use one

Open the recipe, copy the block, replace `input.mp4`. That is the whole workflow — there is nothing to install and no wrapper to learn.

## Verify them yourself

```bash
python3 scripts/validate.py            # structure: frontmatter, sections, safe commands
python3 scripts/validate.py --smoke    # generate a test clip and run every recipe
```

`--smoke` builds a 2-second 640×360 clip with an audio track, runs each recipe's `smoke:` command against it, then checks the output with `ffprobe` — right container, real streams, non-trivial size. CI runs both modes on every pull request.

## What makes a recipe acceptable here

- Every flag explained, in the order it appears on the command line.
- The maths shown when timing or scaling is involved (`setpts=1/speed*PTS`, ASS colours being BGR, keyframe snapping).
- A `Gotchas` section with the failures people actually hit.
- A `smoke:` command using `$IN` and `$OUT` so CI can run it. If a command cannot be smoke-tested, it does not go in.

## Requirements

FFmpeg 6 or newer with libx264, libass and libmp3lame. Check:

```bash
ffmpeg -hide_banner -version
ffmpeg -filters | grep -E "subtitles|palettegen"
```

## Licence

MIT © Vinay Kumar. Commands are written from the FFmpeg documentation and verified locally; no content is copied from other collections.
