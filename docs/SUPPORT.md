# BeatSort support and recovery

Current public release is source-only, not a signed native installer. Read [BUILD](../BUILD.md), [source QA](../QA-SOURCE.md), [CI](../CI.md), [privacy](../PRIVACY.md), and [third-party notices](../THIRD-PARTY.md).

- Startup/setup failures: confirm Python 3.12, the project-local environment, and independently installed trusted FFmpeg/FFprobe on PATH using the documented build instructions. The optional browser transport binds loopback only; do not tunnel or expose it.
- Scans/unknown metadata: test a small authorized sample folder and record folder access errors; send uncertain genre or BPM to review instead of pretending certainty. Do not replace the original library or guess its classification.
- Before testing copy/undo, keep source media and a backup untouched, choose a separate disposable output directory and inspect the preview. Verify hashes on originals and copies. If discovery is incomplete or permissions fail, stop and preserve the index and originals.
- Recovery: close the app before copying its dedicated local database and configuration to a separate backup folder. Use the documented isolated database option for reproduction. Keep a reviewed previous source version and its dependencies; do not overwrite the working environment or library. Verify restored state and authorized fixture behavior before resume. Packaged Windows upgrade/uninstall remains a separate gate.
- Report exact source tag/commit, Python/Qt/OS/FFmpeg versions, sanitized paths and a synthetic fixture. Never upload an actual music library, commercial fonts, private metadata or credentials. Use [CONTRIBUTING](../CONTRIBUTING.md) and [SECURITY](../SECURITY.md).
