# Source QA workflow

CI is for the source code on main, not a republished tag or packaged Windows installer.
The standard public GitHub runners ubuntu-24.04 and windows-2022 are used; the job skips
if the repository is private. Read-only checkout with pinned official Action SHAs;
no secret configuration, persistent credentials, model downloads, FFmpeg installation,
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
