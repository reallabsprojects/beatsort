# Third-party inventory

This is a code-only source edition. The list identifies components, not a legal certification or permission to redistribute binaries.

| Component | Included? | License boundary / upstream |
|---|---|---|
| BeatSort authored code/docs; text-only UI primitives | Yes | MIT, LICENSE, 2026 Amir Mirbagheri |
| Compiled Tailwind CSS 4.1.10 in ui/style.css | Yes | Upstream MIT, TAILWIND-LICENSE.txt; https://github.com/tailwindlabs/tailwindcss |
| Python runtime | No | PSF license, https://www.python.org/psf/license/ |
| NumPy 2.3.5 and SciPy 1.17.0 | No | BSD-style and component notices, https://numpy.org/doc/stable/license.html; https://scipy.org/ |
| PySide6 / Qt / Qt WebEngine 6.10.2 | No | Separate LGPL/GPL/commercial and component notices; https://www.qt.io/licensing/ |
| FFmpeg/FFprobe external executable | No | Build-dependent LGPL/GPL; https://ffmpeg.org/legal.html |
| Optional ONNX Runtime and Discogs-EffNet model | No | Separate runtime/model licensing and exact provenance requirements; do not install or redistribute unreviewed model files |
| System-installed fonts | No | Licenses from their respective owners; no embedding or readout |
| PyInstaller, Inno Setup | No | External build tools; no installer/compiled binary or installer recipe in this source-only edition |
| Node test runtime | No | Test-only, own terms, https://nodejs.org/ |

The reviewed Windows wheel hash lock records QA build inputs (not vendored dependencies). It includes corrected setuptools 84.1.0. Runtime dependencies can be installed by developers from upstream; their terms apply. A public binary package requires separate review of complete Qt/WebEngine notices, matching FFmpeg source and GPL obligations if applicable, Inno production usage rights, supplier notices, full SBOM and Authenticode. No binary is attached or licensed here. No claim of zero vulnerabilities or full legal compliance.
