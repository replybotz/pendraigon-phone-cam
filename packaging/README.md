# AppImage build

Build on Linux x86-64 with Python 3.12+, a C compiler, curl, readelf (binutils), and glibc 2.35 or older. The resulting release target is glibc **2.35+**, determined by the bundled upstream scrcpy binary. A modern host build is rejected if its bridge requires a newer glibc.

```sh
python3 packaging/build_appimage.py
```

The script downloads pinned Python, scrcpy 4.1, PyQt6/Qt wheels, and appimagetool; checks their SHA-256 hashes; builds the live bridge; creates an AppDir; runs a Qt/backend smoke test; then produces the AppImage and checksum. Initial downloads need network access. Cached files are still hash-checked. `dependencies.json` records the exact inputs. The appimagetool URL is upstream's rolling continuous URL, **but its hash is pinned**; if upstream replaces it the build fails instead of trusting a changed artifact. Updating that input requires reviewing its new digest.

Bundled: Python runtime, PyQt6/Qt wheel contents, official scrcpy capture backend/server, ADB, application source, bridge source/binary, license notices and build manifest. The upstream backend retains ELF function symbols, which the bridge uses for live controls even with SDL statically linked.

Host requirements remain: compatible desktop graphics libraries, USB/udev permissions, v4l2loopback kernel module and video permissions. No kernel module is bundled, no root operation runs on application startup, and no FUSE access is needed when using AppImage's extract-and-run mode.

Before a public binary release, review THIRD_PARTY_NOTICES.md and provide the corresponding sources/notices required by the bundled dependencies. A working local AppImage and an open-source repository do not by themselves complete every third-party binary redistribution obligation.

The source archive contains no architecture-specific bridge; `install.sh` compiles one using the local compiler. The AppImage includes its matching binary.
