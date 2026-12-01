# PendrAIgon Phone Cam

**0.1.0-alpha.1 · Basic Linux/Android camera controller · GPL-3.0-or-later**

Turn an Android phone into a Linux USB webcam with desktop controls for live zoom and camera light. The current release uses scrcpy for capture and v4l2loopback to make the stream available to Meet, OBS, and other webcam apps. Select your microphone separately.

This is an independent project by Wolf Bishop, powered by existing open-source projects. It is not affiliated with Samsung, Google, scrcpy, or Camo.

## Development planning

Feature development is paused while the owner reviews the planning baseline:

- [Product requirements (PRD)](docs/PRD.md): product scope, interface, functional requirements, security, reliability and acceptance targets.
- [Project plan](docs/PROJECT_PLAN.md): work packages, dependencies, testing, risks, release gates and ownership.
- [Roadmap](ROADMAP.md): longer-term direction and prioritized capability groups.

These planning documents distinguish proposed targets from verified behavior. The existing alpha is not yet a premium-quality stable release. Next step: review and approve or revise the baseline before feature work resumes.

## Scope

- Linux desktop (Wayland or X11); Android 12+ with USB debugging authorized.
- Select between connected USB phones and discovered camera IDs.
- Discover normal capture sizes, declared FPS, and zoom ranges. No fixed Samsung presets.
- Live zoom −/+ with press-and-hold, plus torch on/off without restarting capture.
- Start/stop, capture rotation/mirror, quality settings, per-phone/per-camera preferences.
- Reconnect to the same phone after a cable interruption. Never silently switch phones.
- No account, cloud service, telemetry, or phone-side app installation by this project. scrcpy temporarily deploys its own server via ADB. Camera video stays on USB until you choose to send it through a meeting/streaming app.

Not included: iPhone, Windows/macOS hosts, Wi-Fi connection setup, audio forwarding, image filters, background effects, multi-camera mixing, or guaranteed compatibility with every phone. See ROADMAP.md.

## AppImage

For the x86-64 AppImage, make it executable and launch it:

```sh
chmod +x PendrAIgon_Phone_Cam-0.1.0-alpha.1-x86_64.AppImage
./PendrAIgon_Phone_Cam-0.1.0-alpha.1-x86_64.AppImage
```

The AppImage bundles its GUI/runtime and capture tools. **It cannot bundle a loaded kernel driver or Android USB permissions.** You still need v4l2loopback built for your running kernel, authorization on the phone, and access to the USB and virtual video devices. The setup helper is shipped separately and inside the extracted AppImage.

Initial binary target: Linux x86-64 with glibc 2.35+ and the desktop platform libraries required by Qt (graphics, X11/XCB or Wayland). This includes many recent distributions, not every Linux system. ARM builds need a separate build; use the source installer there. FUSE-less launch: `APPIMAGE_EXTRACT_AND_RUN=1 ./PendrAIgon_Phone_Cam-0.1.0-alpha.1-x86_64.AppImage`.

## Manual installation

Install Python 3.10+, PyQt6, ADB, scrcpy **4.1**, a C compiler, v4l-utils, and v4l2loopback for your kernel. The application checks for required scrcpy camera options; older distro scrcpy packages may not have them.

On Debian/Ubuntu, the usual dependency command is:

```sh
sudo apt install python3 python3-pyqt6 gcc adb v4l-utils v4l2loopback-dkms v4l2loopback-utils linux-headers-$(uname -r)
```

Install scrcpy 4.1 from your distribution if available, or follow the [official Linux instructions](https://github.com/Genymobile/scrcpy/blob/master/doc/linux.md). Package names vary by distribution; the manual installer does not run a package manager or download arbitrary executables. Fedora/Arch and derivatives can use the equivalent distribution packages, with v4l2loopback built for the running kernel. Those installation paths are not hardware-tested here.

From the extracted source folder, as your normal user:

```sh
sh install.sh
```

It compiles the live bridge for your CPU and installs a menu entry named **PendrAIgon Phone Cam**. No sudo is used for the app. Existing installs of this app are backed up; old Samsung launchers are left intact. Close the old controller before starting this one.

Run directly without installing: `python3 launcher.py` (first compile `live_bridge.so`, using the command below).

## One-time host driver setup

After installing your distribution's v4l2loopback module, click **Set up webcam (admin)** in the app to use the operating system's authorization prompt. Alternatively run:

```sh
sudo sh setup-system.sh
```

The explicit helper loads the module with browser-compatible exclusive capabilities and lets the kernel choose a free video number. It reuses existing loopbacks where possible, does not unload drivers, does not disable Secure Boot, and makes no persistent boot changes. Rerun after reboot if your distribution does not load the device automatically. Secure Boot systems may need their normal DKMS module signing/key enrollment process.

If USB access is denied, install your distribution's Android udev rules and reconnect the phone. If video access is denied, check `/dev/video*` permissions and your distribution's video-group/session access policy. The app does not automatically add users to groups or loosen device permissions.

## First session

1. Enable Developer options and USB debugging on an Android 12+ phone.
2. Connect a data-capable USB cable, unlock the phone, and approve USB debugging for this computer.
3. Open Phone Cam. It checks the backend and discovers cameras.
4. Select the phone (required if several are connected), camera, declared resolution/FPS and virtual webcam.
5. Press **Start**. In Meet/OBS choose that virtual webcam, plus your microphone separately.
6. After **Live controls ready**, use Zoom −/+ and Torch while recording or streaming. They do not restart capture or send global desktop keystrokes.

See CHEAT_SHEET.md for the controls. Camera, resolution, FPS, bitrate, starting zoom, rotation, mirror and preview changes require Apply & Restart. Live zoom is reported when the phone logs its zoom value; Starting zoom is a preference, not a live slider.

## Limitations and troubleshooting

- Android camera declarations can be inaccurate; declared size/FPS is not a guarantee. Try another declared mode or camera after a failure. High-speed-only modes are deliberately excluded.
- Zoom ranges, physical lens exposure, and torch support vary. An unknown zoom range defaults to starting at 1×; native live steps may still work. Torch requests may be ignored or rejected by the phone.
- Other apps may already occupy the selected camera or loopback. Close them or select another virtual webcam. Avoid selecting OBS's own output device as the phone input if you are also running OBS Virtual Camera.
- The same-phone reconnect resets zoom to the saved starting value. No automatic silent resolution/quality downgrade is performed.
- A stripped or otherwise incompatible scrcpy build can stream normally but lack live control. The included backend is selected and tested for bridge symbol availability. Other builds must have SDL dynamically linked, or retain their ELF function symbols. SDL2 and SDL3 adapters are provided; future ABI/major changes require retesting.
- The bridge runs only in the controller's child process, uses a private 0700 temporary directory and 0600 control pipe, and leaves system scrcpy binaries unchanged.
- Setup help and Copy diagnostics are in the app. Serial numbers and the home path are redacted from copied diagnostics where recognized; review before sharing.

## Development

```sh
cc -shared -fPIC -O2 -Wall -Wextra -Werror -o live_bridge.so live_bridge.c -ldl -pthread
python3 -m unittest discover -s tests -v
```

See packaging/README.md for AppImage build instructions and pinned inputs. No network access is required at runtime; the build downloads version-pinned dependencies.

## Verification and release status

This is an **alpha**, not a claim of universal device compatibility. Automated tests exercise parsers, capability selection, safe virtual-camera detection, preferences, lifecycle behavior, installer staging, and SDL event dispatch. The user's earlier S25 Ultra/OBS and Meet capture tests were reported clean; those results predate this generalized controller. Cross-brand hardware tests, fresh-distribution installs and long-session recording tests remain outstanding.

## License

App source: copyright © 2026 Wolf Bishop, licensed under **GNU GPL version 3 or later**. See LICENSE. No warranty. Include source and preserve notices when redistributing or modifying. Dependencies retain their own licenses; see THIRD_PARTY_NOTICES.md and packaged notices. The project does not claim ownership of scrcpy, ADB, Qt, SDL, Python, or v4l2loopback.
