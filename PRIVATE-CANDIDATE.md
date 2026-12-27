# Private engineering candidate - 2026-12-27
**NOT A PUBLIC RELEASE; do not install or publish automatically.**

- Public baseline: v0.5.0-rc.5+source.1.
- Verified public main: `49064cd39d689924e162f8d68244249d82b6ca9c`.
- Candidate modifications: P04 partial directory discovery now retains stale rows until complete scan; tempo boundary peak eligibility corrected. Exact original scan and acoustic regression tests restored.
- Source and standalone archive build metadata identify the private candidate commit separately. The runtime version stays at the public baseline until an approved new version/tag; archive labels explicitly say PRIVATE, and historic public release assets remain immutable.
- Local QA: 37/37 Python offline tests and 6/6 Node transport tests passed (non-musical synthetic fixtures only). No actual music library, acoustic genre calibration, installer or native Windows retest. Candidate extraction/reproducibility evidence is supplied separately.
- Release blockers: Native GUI and clean install/upgrade/uninstall, source/Qt/FFmpeg licensing and signing require separate evidence. Use representative authorized dataset only for accuracy claims.
- No new license grant, user count, stable claim, public release, tag, or signed publisher assertion is made. Preserve all existing rights notices and relevant third-party terms. No owner approval to publish this candidate is inferred from the engineering handoff.

Review [release checklist](RELEASE_CHECKLIST.md), [95-control evidence register](docs/RELEASE_STANDARD_V2.md), and [support/recovery](docs/SUPPORT.md).
