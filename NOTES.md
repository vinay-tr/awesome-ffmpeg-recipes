# Notes

Maintainer notes. Not user documentation.

## Decisions

- **Every recipe must be smoke-testable.** The `smoke:` frontmatter key is the differentiator against every other FFmpeg snippet collection: it turns "trust me" into a CI job. Recipes that only work on specific source footage are described inside a working recipe rather than added as their own file.
- **`-v error` in every smoke command.** CI output stays readable and a warning-only run still exercises the filter graph.
- **Fixtures are generated, never committed.** `build_fixtures()` makes a 2s testsrc2 clip with a sine track, plus a 2s SRT, in a temp dir. No binary assets in git.
- **Sections are machine-checked.** `Why each flag` and `Gotchas` are required by the validator, because those two sections are what makes a recipe worth reading.

## Deviations from the original plan

- Planned 12 recipes; shipped 8 that all pass the smoke test rather than 12 where four are untested. The remaining four (concat, watermark, silence removal, HDR→SDR) are in ISSUES.md as good first issues with the test harness already in place.

## Later

- A `--json` mode so the recipe index can be generated for a docs site.
- Version pinning: record the FFmpeg version each smoke test ran against, so a break is attributable to a version bump.
- A `recipes/index.json` generated in CI and published, for tooling to consume.
- Cross-platform notes (Windows quoting is genuinely different for `subtitles=` and `filter_complex`).

## Open questions for Vinay

- Repo name: `awesome-ffmpeg-recipes` implies the "awesome" list convention (usually a pure link list). Alternative: `ffmpeg-recipes`. Decide before the first push, because renaming later breaks links.
