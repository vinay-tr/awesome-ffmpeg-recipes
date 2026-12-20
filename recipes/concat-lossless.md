---
title: Join matching clips without re-encoding
difficulty: easy
tags: [concat, mp4, stream-copy]
output: mp4
smoke: printf "file '%s'\n" "$IN" "$IN" > "$IN.concat.txt" && ffmpeg -y -v error -f concat -safe 0 -i "$IN.concat.txt" -c copy $OUT
---

# Join matching clips without re-encoding

List the clips in playback order and let FFmpeg copy their compressed video and audio into one MP4. This works when the clips already have matching streams.

```bash
printf "file '%s'\n" 'clip 01.mp4' 'clip 02.mp4' > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
```

## Why each flag

- `-f concat` — reads `list.txt` as a concat demuxer list, not a media file.
- `-safe 0` — allows paths the demuxer normally rejects, including names with spaces and absolute paths. Use it only with a list and files you trust.
- `-i list.txt` — opens the list. Each `file` line names one input; relative paths are resolved from the directory containing `list.txt`.
- `-c copy` — copies compressed packets into the output without re-encoding. Keep the output name different from every input.

## The maths

The second clip starts at the first clip's duration on the joined timeline. Two 2-second clips give roughly 4 seconds; track padding and container-reported durations can shift the boundary slightly.

## Gotchas

- The concat demuxer expects the same streams in the same order, with compatible codecs and matching time bases. For video, check resolution, pixel format and frame rate; for audio, check sample rate and channel layout. An MP4 extension alone does not mean the clips match. If they differ, normalize them to common settings first or use the concat filter and re-encode.
- The sample list quotes spaces in paths. If a filename contains a literal apostrophe, rename it or escape it using FFmpeg's [quoting rules](https://ffmpeg.org/ffmpeg-utils.html#Quoting-and-escaping).
- Incorrect durations or audio encoder padding can cause a gap, overlap or `Non-monotonic DTS` warning at a join. Check playback across the boundary and inspect the inputs with `ffprobe` before assuming matching codecs are enough.

See the [FFmpeg concat demuxer documentation](https://ffmpeg.org/ffmpeg-formats.html#concat) for the list format and compatibility details.
