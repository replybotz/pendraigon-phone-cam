# Third-party notices

PendrAIgon Phone Cam source is GPL-3.0-or-later. It uses these independently developed projects; their licenses remain in effect.

| Project | Role | License/source |
|---|---|---|
| scrcpy 4.1 | Android camera capture/control backend, separate process | Apache-2.0; https://github.com/Genymobile/scrcpy/tree/v4.1 |
| Android Debug Bridge | USB transport, separate process | Android platform-tools notices; https://android.googlesource.com/platform/packages/modules/adb/ |
| PyQt6 | Python GUI bindings | GPLv3/commercial; https://www.riverbankcomputing.com/software/pyqt/ |
| Qt 6 | GUI/platform libraries | GPL/LGPL/commercial terms vary by module; preserve wheel license notices. https://code.qt.io/qt/ |
| SDL | scrcpy event handling; ABI declarations in live bridge adapted from SDL headers | zlib; full notice in licenses/SDL-zlib.txt. https://github.com/libsdl-org/SDL |
| CPython / python-build-standalone | AppImage Python runtime | Python PSF and bundled dependency notices. https://github.com/python/cpython and https://github.com/astral-sh/python-build-standalone |
| FFmpeg | Video encoding/decoding components in upstream scrcpy binary | Upstream FFmpeg license/build configuration; https://ffmpeg.org/ |
| v4l2loopback | Host kernel virtual webcam module; not bundled | GPL-2.0; https://github.com/umlaeute/v4l2loopback |
| AppImage tooling/runtime | Portable executable packaging | Tool/runtime licenses remain separate; https://github.com/AppImage/appimagetool |

The live bridge is an independent adaptation, not original SDL code. It uses minimal SDL event layouts/constants and retains the SDL notice. No upstream application source is claimed as this project's original work.

Source releases contain this application's complete corresponding source. AppImage builds must preserve the original runtime/wheel/backend license files and record exact dependency hashes in the build manifest. Anyone publishing binary releases must also meet the bundled dependencies' corresponding-source and notice requirements, including GPL/LGPL components; a source URL list alone does not replace those requirements. Packaging is not a relicense of the dependencies.
