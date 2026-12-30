# BeatSort — local music organizer

[Project website](https://reallabsprojects.github.io/beatsort/) · [RC5 source-only prerelease](https://github.com/reallabsprojects/beatsort/releases/tag/v0.5.0-rc.5%2Bsource.1) · [Source ZIP](https://github.com/reallabsprojects/beatsort/releases/download/v0.5.0-rc.5%2Bsource.1/BeatSort-0.5.0-rc.5-source.1.zip) · [SHA-256](https://github.com/reallabsprojects/beatsort/releases/download/v0.5.0-rc.5%2Bsource.1/BeatSort-0.5.0-rc.5-source.1-SHA256.txt)

Verify the downloaded source ZIP against its release checksum. This is not a Windows installer; the published tag and archive remain unchanged.

**0.5.0-rc.5+source.1** | Source-only prerelease candidate, not a Windows installer.  
Creator: Amir Mirbagheri · Real Labs. [فارسی](README-FA.md)

BeatSort scans local audio libraries and previews organized copies grouped by genre and 10/20-BPM bands. Originals and filenames are preserved. Metadata conflicts and uncertain results are sent to Review/Unknown rather than asserted as accurate genres.

- Folder/file scanning, metadata, estimated BPM/key, exact-hash duplicates and playback.
- Preview and explicit copy confirmation, collision-aware names, eligible-copy undo and export.
- Persian RTL and English UI; a separate playback lane remains usable on compact windows.
- Local conversion of authorized media only. Official platform help links are not a stream or playlist downloader.
- Optional local model integration is not bundled; acoustic genre accuracy on representative real tracks is unverified.

## Run from source

Python 3.12, independently installed trusted FFmpeg and FFprobe on PATH, and a local project virtual environment. See [BUILD.md](BUILD.md).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
.\.venv\Scripts\python.exe app.py
```

To test safely, use an isolated new database and synthetic files you own. Do not publish personal library paths or export data. Never expose or forward the localhost server.

**License:** authored code/docs MIT; official branding, logos, artwork and commercial fonts excluded. Generic text controls replace all icon/artwork payloads. See [LICENSE-SCOPE.md](LICENSE-SCOPE.md) and [THIRD-PARTY.md](THIRD-PARTY.md). [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Release notes](RELEASE-NOTES.md).

RC5 fixes confirmed Windows short-path alias containment: copy succeeds after canonical comparison; originals remain intact. See QA-SOURCE.md.

## Start exploring in about 60 seconds

Read BUILD.md then with Python 3.12/FFmpeg/FFprobe already prepared use source in isolated data folder and inspect synthetic file copy preview; public source-only RC5, not installer.

This is a short orientation, not an installation-time promise. Prepare documented prerequisites before running local examples. See the [release readiness checklist](RELEASE_CHECKLIST.md) for known limits and exact version evidence.

[Roadmap and feedback priorities](ROADMAP.md) · [راهنمای فارسی](README-FA.md)

**Feedback:** Provide synthetic reproduction with no personal paths or protected recording. [Issues](https://github.com/reallabsprojects/beatsort/issues). Use SECURITY for vulnerability reports; no private data.
