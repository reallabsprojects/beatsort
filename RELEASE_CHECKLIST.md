# Source-only release checklist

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
