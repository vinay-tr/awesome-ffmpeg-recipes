#!/usr/bin/env python3
"""Lint every recipe, and optionally smoke-test its command against a generated clip.

    python3 scripts/validate.py            # structure only (fast, no ffmpeg needed)
    python3 scripts/validate.py --smoke    # actually run each recipe's smoke command

A recipe is valid when it has frontmatter with title/difficulty/tags/output/smoke, at least one
fenced ```bash block containing ffmpeg, a "Why each flag" section, and a "Gotchas" section.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPES = ROOT / "recipes"
REQUIRED = ("title", "difficulty", "tags", "output", "smoke")
DIFFICULTIES = {"easy", "medium", "hard"}
EXTENSIONS = {"mp4", "gif", "mp3", "wav", "jpg", "png", "m4a", "webm"}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    block = text[4:end]
    body = text[end + 5 :]
    meta: dict[str, str] = {}
    for line in block.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, body


def check_structure(path: Path) -> tuple[list[str], dict[str, str], str]:
    problems: list[str] = []
    text = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)

    if not meta:
        return ["missing or malformed frontmatter"], {}, body

    for key in REQUIRED:
        if not meta.get(key):
            problems.append(f"frontmatter is missing {key!r}")

    if meta.get("difficulty") and meta["difficulty"] not in DIFFICULTIES:
        problems.append(f"difficulty {meta['difficulty']!r} is not one of {sorted(DIFFICULTIES)}")

    tags = meta.get("tags", "")
    if tags and not (tags.startswith("[") and tags.endswith("]")):
        problems.append("tags must be a bracketed list, e.g. [compression, h264]")

    output = meta.get("output", "")
    if output and output not in EXTENSIONS:
        problems.append(f"output {output!r} is not a known container/extension")

    smoke = meta.get("smoke", "")
    if smoke:
        if "$IN" not in smoke or "$OUT" not in smoke:
            problems.append("smoke must use $IN and $OUT placeholders")
        if "$OUT" in smoke and output and not smoke.strip().endswith(f"$OUT"):
            problems.append("smoke must write to $OUT as its final argument")

    blocks = re.findall(r"```bash\n(.*?)```", body, flags=re.S)
    if not blocks:
        problems.append("no ```bash block")
    elif not any("ffmpeg" in b for b in blocks):
        problems.append("no bash block actually calls ffmpeg")

    if "Why each flag" not in body and "The maths" not in body:
        problems.append('missing a "Why each flag" section')
    if "Gotchas" not in body:
        problems.append('missing a "Gotchas" section')

    for forbidden in ("sudo ", "rm -rf /", "curl | bash"):
        if forbidden in body:
            problems.append(f"contains {forbidden!r}")

    return problems, meta, body


def build_fixtures(tmp: Path) -> tuple[Path, Path, Path]:
    video = tmp / "in.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=25:duration=2",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", str(video),
        ],
        check=True,
    )
    wav = tmp / "in.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(wav)],
        check=True,
    )
    srt = tmp / "ffr-subs.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:02,000\nsmoke test\n", encoding="utf-8")
    return video, wav, srt


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True,
        text=True,
    )
    try:
        return json.loads(out.stdout or "{}")
    except json.JSONDecodeError:
        return {}


def smoke(path: Path, meta: dict[str, str], tmp: Path, video: Path, wav: Path, srt: Path) -> list[str]:
    ext = meta.get("output", "out")
    target = tmp / f"{path.stem}.{ext}"
    if target.exists():
        target.unlink()
    command = (
        meta["smoke"]
        .replace("$IN", str(video))
        .replace("$OUT", str(target))
        .replace("/tmp/ffr-subs.srt", str(srt))
    )
    run = subprocess.run(command, shell=True, capture_output=True, text=True)
    problems: list[str] = []
    if run.returncode != 0:
        tail = (run.stderr or "").strip().splitlines()[-3:]
        return [f"smoke command failed (exit {run.returncode}): " + " | ".join(tail)]
    if not target.exists():
        return [f"smoke produced no {target.name}"]
    size = target.stat().st_size
    if size < 512:
        problems.append(f"output is only {size} bytes")
    if ext in {"mp4", "mp3", "wav", "m4a", "gif"}:
        info = probe(target)
        if not info.get("streams"):
            problems.append("ffprobe found no streams in the output")
    return problems


def main(argv: list[str]) -> int:
    do_smoke = "--smoke" in argv
    only = [a for a in argv[1:] if not a.startswith("-")]

    files = sorted(RECIPES.glob("*.md"))
    if only:
        files = [f for f in files if f.stem in only]
    if not files:
        print("no recipes found")
        return 1

    if do_smoke and not shutil.which("ffmpeg"):
        print("--smoke needs ffmpeg on PATH")
        return 2

    tmpdir = Path(tempfile.mkdtemp(prefix="ffmpeg-recipes-"))
    video = wav = srt = None
    if do_smoke:
        os.environ.setdefault("AV_LOG_FORCE_NOCOLOR", "1")
        version = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, check=True)
        print(version.stdout.partition("\n")[0], flush=True)
        video, wav, srt = build_fixtures(tmpdir)

    failed = 0
    for path in files:
        problems, meta, _ = check_structure(path)
        if do_smoke and not problems:
            problems += smoke(path, meta, tmpdir, video, wav, srt)
        if problems:
            failed += 1
            print(f"FAIL {path.relative_to(ROOT)}")
            for problem in problems:
                print(f"     - {problem}")
        else:
            suffix = " (smoke-tested)" if do_smoke else ""
            print(f"ok   {path.relative_to(ROOT)}{suffix}")

    print(f"\n{len(files) - failed}/{len(files)} recipes valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
