# Contributing a recipe

One recipe = one file in `recipes/`. If the command needs a paragraph of caveats before it works, it is two recipes.

## Check it runs

```bash
python3 scripts/validate.py --smoke
```

This is the whole review bar. A recipe whose `smoke:` command fails is not merged, no matter how correct it looks.

## Frontmatter

```yaml
---
title: What it does, in one sentence
difficulty: easy | medium | hard
tags: [lowercase, hyphenated]
output: mp4
smoke: ffmpeg -y -v error -i $IN -t 1 <your flags> $OUT
---
```

- `smoke` must use `$IN` and `$OUT`, and `$OUT` must be the last argument.
- Keep the smoke command short (`-t 1` on clips) so CI stays under a minute.
- `output` is one of `mp4 gif mp3 wav jpg png m4a webm`.

## Body sections

1. The command in a ` ```bash ` block.
2. `## Why each flag` — every flag, in order.
3. `## The maths` if timings, scales or colours are involved.
4. `## Gotchas` — the failure modes. This section is required, and it is the reason people trust the page.

## What gets closed

- Recipes that require `sudo`, download executables, or pipe `curl` into a shell.
- Screenshots in place of a command.
- Copying another collection's prose. Write the explanation yourself, cite the FFmpeg docs.
