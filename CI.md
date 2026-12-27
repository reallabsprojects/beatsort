# Source QA workflow

CI is for the source code on main, not a republished tag or packaged Windows installer.
The standard public GitHub runners ubuntu-24.04 and windows-2022 are used; the job skips
if the repository is private. Read-only checkout with pinned official Action SHAs;
no secret configuration, persistent credentials, model downloads, automatic FFmpeg installation,
audio download, release writing, build artifact uploading or paid runners.

The 20 mandatory metadata, local authorization and copy-plan tests cover both platforms,
plus six existing Node transport tests and syntax checks for every shipped JS file.
If both FFmpeg and FFprobe already exist on a runner, the unchanged full source suite
also runs against temporary synthetic fixtures. Otherwise the job summary explicitly
reports that media-dependent tests were not run. Windows may skip the existing symlink
test when privileges are unavailable; no privilege change is attempted.

CI does not establish native Qt GUI behavior, installer/upgrade/uninstall, licensing
or signing of public binaries, true acoustic genre accuracy or full security assurance.
The external-runtime versions come from setup-python/setup-node supported major lines;
NumPy/SciPy wheels are version and SHA-256 pinned in requirements-ci.txt.

## Optional required media gate

Manual workflow dispatch with require_media=true demands FFmpeg and FFprobe already on PATH. Missing tools fail the gate explicitly; no dependency/tool downloads or music downloads are performed. Default push/PR and default manual behavior remain unchanged (core coverage plus media if tools exist). A required run does not certify a packaged installer or acoustic genre accuracy.

## Explicit provisioning for the manual gate

Only dispatch with both require_media=true and provision_media=true to fetch the two reviewed x64 LGPL FFmpeg/FFprobe archives (one per standard runner). Both are pinned to the dated autobuild tag and independently recorded SHA-256 from the hosted release asset metadata. No fallback to latest; a missing archive, mismatched hash, wrong layout or tool failure fails the job. The pin is short-lived: the vendor retains the last 14 daily releases and the last monthly build for two years. Refresh the pin only after review, preferably to a suitable retained month-end build. Default push/PR and manual require_media-only behavior are unchanged. No local user install, binary release, cache, upload, music fetch or redistribution. Tool usage is limited to synthetic source QA; packaged release licensing and real music accuracy remain separate gates.

Vendor: https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/tag/autobuild-2026-12-27-12-42
Digest evidence: https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/expanded_assets/autobuild-2026-12-27-12-42
