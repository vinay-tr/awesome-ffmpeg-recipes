# Day-one issues

Paste-ready. The smoke-test harness already exists, so each of these is testable on day one.

## 1. [good first issue] Recipe: concatenate clips without re-encoding
The concat demuxer path (`-f concat -safe 0 -i list.txt -c copy`) plus the gotcha that every input must share codec and parameters. `smoke:` should build the list file inside the command.

## 2. [good first issue] Recipe: watermark / logo overlay in a corner
`-filter_complex overlay=W-w-24:24` with an opacity knob. Needs a generated PNG fixture — extend `build_fixtures()`.

## 3. [good first issue] Recipe: remove silence from a voice recording
`silenceremove` with the thresholds explained, since the defaults are wrong for speech.

## 4. [good first issue] Recipe: HDR (HLG/PQ) to SDR that does not look grey
`zscale` + `tonemap`. This is the most-asked question on the FFmpeg mailing list and the recipes online are outdated.

## 5. [enhancement] Report the FFmpeg version in smoke output
`validate.py --smoke` should print `ffmpeg -version | head -1` once, and each recipe's result. Makes a CI failure attributable to a version change.

## 6. [enhancement] Generate `recipes/index.json` in CI
Parse frontmatter into JSON, commit it or publish it as an artifact, so a docs site can render the catalogue without duplicating the metadata.

## 7. [docs] A "choose the right codec" page
H.264 vs H.265 vs AV1 vs VP9 with the honest trade-offs, and when `-c copy` beats everything. Not a recipe — a decision page.
