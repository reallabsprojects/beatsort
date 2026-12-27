# Source-only release checklist

## Current main and release scope - 2026-12-27

v0.5.0-rc.5+source.1 source-only prerelease. Main documentation/CI commit [78d966c73a25a19f5fa0af3ac8ef53e785578f95](https://github.com/reallabsprojects/beatsort/commit/78d966c73a25a19f5fa0af3ac8ef53e785578f95); not a new release. 20 core source tests and 6 Node transport tests passed locally on this exact commit. Public GitHub Source QA run 52123274559 succeeded on Ubuntu 24.04 and Windows 2022. [Source QA](https://github.com/reallabsprojects/beatsort/actions/runs/52123274559).

[95-control Real Labs release evidence register](docs/RELEASE_STANDARD_V2.md) and [support/recovery](docs/SUPPORT.md). Historical checklist below is preserved; references labelled current in older dated records refer to those historical snapshots. Keep unfinished P0 gates open.


- [x] Owner-approved MIT for authored code and documentation only; license boundaries stated.
- [x] Private RC4 SHA recorded; separate source revision and label; no tag reuse.
- [x] Remove logo, artwork, design boards, embedded images and commercial fonts.
- [x] Preserve Tailwind MIT notice, upstream dependency inventory, external FFmpeg instructions.
- [x] Check source-only package and per-file SHA manifest; no installer, audio, model, binary, database or secrets included.
- [x] RC5 Linux core 20/20; Windows core 19 pass + 1 symlink privilege skip; real native short-path alias copy/undo; Node transport and JS syntax on both.
- [ ] Hosted Windows/Linux CI green for RC5; verify on exact published commit.
- [ ] RC5-specific native GUI retest (RC4 evidence retained separately in QA-SOURCE.md).
- [ ] Publication: create and verify the official GitHub repository/tag and prerelease, confirm only these source assets, validate public download/checksum links.
- [ ] Separate public binary gates: FFmpeg/Qt notices and matching sources, signing and distribution rights, clean upgrade/uninstall.
- [ ] Real representative authorized music dataset; optional model licensing and confidence calibration.
