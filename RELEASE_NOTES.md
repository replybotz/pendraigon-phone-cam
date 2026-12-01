# 0.1.0-alpha.1 — Basic Controller

Initial generic Linux/Android release of PendrAIgon Phone Cam, replacing the Samsung-specific prototype.

- GPL-3.0-or-later application source and build scripts.
- USB phone selection, authorization/offline/permission guidance and Android 12+ check.
- Discover camera IDs, normal capture resolutions, FPS and reported zoom range.
- Live zoom buttons with press-and-hold and live torch requests without restarting capture.
- Camera-specific preferences in XDG config storage; atomic, private writes.
- Same-phone reconnect preserves the active settings and output device instead of applying pending GUI edits.
- Actual v4l2loopback driver detection, independent of camera labels; physical cameras excluded.
- Explicit administrator-authorized virtual webcam setup; no package installation, driver unload, weakened permissions or automatic boot changes.
- Per-user manual installer with host-architecture bridge compilation and previous-install backup.
- Linux x86-64 AppImage with Python/PyQt/Qt, scrcpy 4.1 and ADB; pinned build inputs and SHA-256 manifest.
- Shared SDL2/SDL3 and unexported static SDL symbol adapters, with direct-process commands instead of desktop keyboard simulation.
- Setup help, redacted diagnostic copying, control cheat sheet and a separate studio roadmap.

Verification: 27 automated tests passed, covering discovery/parsing, driver identity, configuration, installation/backup, live commands, reconnect/settings isolation, the real Qt child-process lifecycle/timeout recovery, and SDL2/SDL3 event adapters. AppDir smoke test and completed AppImage extract-and-run self-test passed. No phone capture or cross-distro installation test was possible in this execution environment. The earlier clean S25 Ultra/OBS/Meet reports refer to the prior prototype, not this generalized release.

Binary baseline: Linux x86-64, glibc 2.35+, compatible desktop graphics/platform libraries. Android 12+ phone and host v4l2loopback setup required. Not a universal compatibility guarantee. No account or subscription required. Application source is published at https://github.com/replybotz/pendraigon-phone-cam. No public binary release is published yet.
