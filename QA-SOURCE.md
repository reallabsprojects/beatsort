# Source edition QA

Version 0.5.0-rc.4+source.1 was derived from exact RC4 private source SHA-256 7a5d7037d13bd90eb5e695a4873b217f98e39c3b1fd3b0936899c7edbca474cb. It has a separate data/profile directory and neutral text control implementation. No changes to private RC4 contained herein.

Verified on Windows 10 (Python 3.12.10; Qt 6.10.2; NumPy 2.3.5; SciPy 1.17.0; external reviewed FFmpeg/FFprobe 8.0.1; setuptools 84.1.0 in review environment):
- Python tests: 31 methods, 30 pass and 1 symlink skip. 8 audio formats decoded and metadata/BPM tests.
- Node transport: 6/6 pass.
- QtWebEngine offscreen: organizer, dashboard, library at 600x480, 1138x577, 1440x900 in both locales; 18/18 layout cases passed; 12–17px dock clearance. Theme toggle passed after neutral text-control correction.
- Real UI test: preview writes nothing; reviewed silent metadata FLAC with N/A; TechHouse and BPM 140 enters Tech House/140–150 BPM, explicit copy, original/output SHA matches. Source entry self-test passed using external FFmpeg/FFprobe and no bundled binary.
- Offscreen GPU fallback notices do not certify native display acceleration. No protected media or personal library accessed. No public binary, physical Windows install/upgrade of this source-only variant, real-track classifier accuracy, or whole-product security assurance.
