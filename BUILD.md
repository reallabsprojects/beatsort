# Build/run from source — no bundled installer

The source edition uses Python 3.12. On Windows, install Python and FFmpeg/FFprobe separately from their trusted upstream distributions and add their executable directory to PATH; do not copy binaries into this repository. This package has no installers, wheels, Qt runtime, commercial font files or audio model weights. Windows QA used reviewed versions in requirements-windows-reviewed.txt; this lock is for source/developer verification and contains no wheel contents.

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
.\.venv\Scripts\python.exe app.py
```

Linux/macOS developer source run may vary by Qt availability:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python app.py
```

Optional browser entry: python app.py --browser. The server binds loopback only and requires a one-use launch capability for session initialization. Keep the capability private; never tunnel the server. An isolated database can be specified with --db. This edition uses a separate default data directory from the branded private RC4 installer. For tests with FFmpeg available:

```sh
python -m pip install -r requirements-source-qa.txt
python -m unittest discover -s tests -p "test_*.py"
node --test tests/transport.test.cjs
```

The optional real Qt offscreen test is tests/viewport_rc4.py; requires QtWebEngine, FFmpeg and a local GUI-capable or offscreen environment. It creates only a silent local fixture. Public-source release cannot attest packaged Windows upgrade/uninstall or signature. See THIRD-PARTY.md before considering binary distribution.
