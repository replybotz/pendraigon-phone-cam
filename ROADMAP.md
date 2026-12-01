# PendrAIgon Phone Cam roadmap

Updated: December 1, 2026. Maintained scope: **Linux desktop + Android phones**.

Planning baseline: [PRD](docs/PRD.md) defines requirements; [project plan](docs/PROJECT_PLAN.md) defines delivery and evidence gates. Feature development is paused pending owner review. This roadmap describes direction, not approval to implement every item.

The first release is a basic controller. The longer-term direction is an open-source Linux camera studio. Items below describe priorities and research, **not shipped functionality or release-date commitments**. Priority order can change with testing, contributor capacity, and user feedback. The existing basic controller remains usable independently of later studio features.

## Interface requirement — simple, calm and predictable

Ease of use is a product requirement, including for neurodivergent users and people without technical experience. Adding studio capabilities must not turn the default screen into a wall of controls. People have different accessibility needs; validate the design with users rather than assuming one layout suits every diagnosis.

### Default experience

- A clear connection state, a prominent preview, Start/Stop, friendly camera selection when necessary, live Zoom and supported Camera light. Choose sensible supported defaults automatically; ask for a decision only when it matters.
- Keep bitrate, FPS details, camera IDs, device paths, driver terminology and logs in Advanced or troubleshooting. The main flow should explain what to do in plain language, such as “Unlock your phone and approve this computer.”
- Introduce future effects and scenes through optional, clearly named panels. Keep them closed until needed. The basic camera workflow must not require configuring a studio.
- Show one actionable setup problem at a time, explain the next step, and preserve progress. Technical details remain available without being the first thing the user must interpret.

### Interaction rules

- Use visible text labels, consistent control placement, readable typography, adequate spacing and contrast. Never rely only on color or unexplained icons to communicate state.
- Support keyboard navigation, visible focus and accessible control names. Do not make global keyboard shortcuts necessary for ordinary use.
- Keep the interface stable while connecting or recording. Avoid unnecessary animation, flashing indicators, unsolicited sounds, auto-opening panels and repeated prompts. Respect reduced-motion preferences where supported.
- Make live changes visibly distinct from changes requiring a restart. Explain an interruption before it happens, keep pending changes clear, and preserve the active stream until the user applies them.
- Provide clear reset/undo behavior for adjustments and useful saved defaults. A user should be able to recover from an experiment without remembering technical values.
- Use calm, factual, non-blaming error messages. Say what happened and how to recover; put raw errors behind Show details.
- Explain permissions and administrator actions at the relevant step in ordinary language. Hide implementation detail, not consequences or important choices.

### Release check

Simplifying the current alpha is **Priority 0**, before exposing additional studio panels. The existing settings-heavy form is a prototype, not the design standard.

Before a stable release, have first-time users—including neurodivergent volunteers and people without technical experience—attempt connection, framing, starting/stopping and a common recovery task without coaching. Obtain consent for any observations; no diagnosis disclosure is required. Record where people hesitate or become stuck and fix the flow. Review every later feature for additional steps, decisions and distractions in the basic workflow.

Linux + Android is a deliberate product focus, not a temporary stage before Windows/macOS. Other products inform useful capabilities; their interface complexity and platform scope are not targets.

## Current baseline — 0.1 alpha

Implemented: USB capture through scrcpy, phone/camera discovery, normal capture mode selection, live zoom steps and torch requests, capture rotation/mirroring, preferences, same-phone reconnect, setup guidance, a manual installer, and an x86-64 AppImage build.

Verification so far: automated software tests and AppImage launch checks. Earlier clean OBS/Meet recordings used the preceding prototype. Cross-brand camera operation, fresh-distribution installation, and long-session reliability are still unverified for this generalized alpha. There is **no established latency or image-quality advantage over Iriun, DroidCam, or Camo**.

## Priority 0 — Make the basic controller dependable

| Work | Completion evidence |
|---|---|
| Broader Android coverage | Publish a device matrix with manufacturer/model, Android version, exposed cameras, usable modes, zoom/torch behavior, and known limitations. Begin with at least two manufacturers and expand from reports. |
| Linux compatibility | Check clean supported distribution installs, Wayland and X11, browser/OBS device detection, and supported graphics configurations. Record tested versions rather than claiming universal Linux support. |
| Easier first run | A guided setup check for USB authorization, Android version, driver/DKMS availability, kernel headers, Secure Boot signing, device permissions, and occupied cameras. Provide actionable recovery; explain unavoidable administrator steps. |
| Reliable packaging | Validate executable/FUSE-less AppImage launch, desktop integration, checksums, repeatable builds, required dependency notices/source availability, and upgrade/rollback. Add ARM64 builds after toolchain and hardware verification. |
| Persistent driver setup | Offer an explicit opt-in boot configuration using the distribution's normal facilities, with rollback. Never silently unload existing cameras, change device permissions, or disable Secure Boot. |
| Session reliability | Exercise cable loss/reconnect, locked phones, USB hubs, suspend/resume, camera-in-use errors, multiple attached phones, and output-device disappearance. Reconnect to the same device with the active settings. |
| Long-session testing | Test at least a two-hour recording/streaming session and repeated start/stop cycles. Track frame drops, resource use, heat, reconnect outcomes, and audio drift when audio is added. |
| Latency and quality evidence | Establish repeatable local capture and receiving-app measurements. Compare Iriun USB against our USB on the same phone, computer, scene, resolution and FPS; test wireless separately. Publish method, repeated results and limits, including median/tail delay, frame pacing, blur/compression and dropped frames. |
| Accurate control state | Distinguish requested, reported and unsupported zoom/torch states. Improve device mode error messages and capability refresh; do not silently change quality during a live session. |
| Maintainable live controls | Reduce reliance on version-sensitive SDL/ELF integration. Evaluate a supported upstream control interface or a maintained, clearly versioned backend extension. Test upgrade compatibility before changing bundled scrcpy. |
| Project maintenance | Add CI, reproducible bug reports, contribution guidance, supported-version policy and regression tests for verified defects. Keep diagnostic sharing explicit and redact identifiable device details. |

**Stable basic-controller gate:** demonstrate setup, live controls, disconnect recovery and sustained capture on the published initial phone/distribution matrix. Launch tests alone do not satisfy this gate.

## Priority 1 — Address the current functional gaps

| Work | Intended behavior / research requirement |
|---|---|
| Phone microphone support | Optional Android mic capture alongside video. Keep separate USB/computer microphones supported and preserve today's video-only path. |
| Audio/video synchronization | Timestamp-aware routing, recording sync, measured latency compensation, drift detection and long-session checks. Do not apply an arbitrary fixed delay to every device. |
| Linux audio output | Research PipeWire virtual-microphone routing, source selection, level/mute controls and monitoring. Report what meeting apps receive; avoid feedback and duplicate audio. |
| Wireless Android connection | Opt-in local-network pairing, visible USB/Wi-Fi transport, reconnect and manual fallback. Evaluate authenticated Android wireless debugging versus a dedicated transport, including protection of video/control traffic. No unauthenticated camera/control endpoint. |
| Connection diagnostics | Surface connection quality and frame pacing where measurable, with latency/quality choices explained. Do not silently fall back from USB to Wi-Fi. |
| Less setup friction on Android | Investigate alternatives to Developer options/ADB authorization, such as compatible Android USB webcam modes or an optional open-source companion app. A companion would be a separate, explicit architectural decision; preserve the scrcpy path where practical. |
| Better compatibility and support | Expand tested hardware/modes, expose limitations in-app, and make unsupported combinations fail clearly. Resolution labels do not guarantee quality or supported FPS. |

**Delivery gate:** wireless and audio must each pass their own connection/recovery and sync tests. Neither should destabilize the established USB/video-only route.

## Priority 2 — Framing and camera control

These are planned usability and image-control capabilities, inspired by desktop camera studios including Camo. They do not exist in the current basic release unless stated in the baseline.

| Feature group | Planned work |
|---|---|
| Integrated preview | Frame the shot within the controller; show outgoing video accurately, with a clear distinction between a mirrored local preview and the actual output. |
| Precise framing | Zoom slider, pan/reposition, crop guides, reset, and landscape/portrait/square profiles. Investigate live output rotation/mirroring and reframing without breaking the receiving app's stream. |
| Higher-resolution crop | Research using a larger input frame to preserve detail when cropping into a lower-resolution output. Display the quality/performance tradeoff; do not promise lossless zoom beyond available pixels. |
| Lens selection | Friendly front/rear/ultrawide/telephoto labels where reported reliably. Clearly distinguish a lens switch from digital zoom, including any required interruption. |
| Focus | Autofocus/manual focus and focus lock where Android camera APIs expose them. Add tap-to-focus only after validating it on the supported device matrix. |
| Exposure | Auto/manual exposure, compensation, shutter, ISO/gain, locks and anti-flicker where supported. Disable unsupported controls instead of presenting nonfunctional sliders. |
| White balance | Auto/manual balance, temperature/tint and lock where exposed by the device. Separate sensor controls from post-processing adjustments. |
| Image adjustments | Future brightness, contrast, gamma, saturation, vibrance, sharpness and color controls, with reset and before/after preview. These remain excluded from the first basic release, per the initial scope. |
| Profiles and shortcuts | Named meeting/recording profiles, save/import/export, safe defaults and configurable shortcuts. Clearly identify settings that interrupt capture. |
| Actual output pause | A privacy screen/slate that replaces the video sent to the meeting app; not merely freezing or hiding the local preview. |

**Architecture gate:** scrcpy's present camera options do not provide all these controls. Prove a backend/API approach before scheduling hardware camera controls. Sensor settings and image filters are separate subsystems; additional processing must be optional and measured.

## Priority 3 — Useful studio effects

Planned: adjustable background blur; local background replacement/removal; an optional physical green-screen workflow; lighting correction for difficult illumination; filters and LUT import with strength/reset controls; and subject-following framing with optional automatic zoom. Evaluate stabilization separately because it can require extra crop, processing and latency.

Keep these effects opt-in, processed locally, with a plain-camera bypass. Check hardware acceleration and a usable CPU fallback. Publish resource/latency measurements and test edge quality, movement and sustained frame pacing before enabling an effect by default. Optional model downloads must be explicit, licensed for distribution, and separate from the basic controller.

Cosmetic retouching is a lower-priority option, not a requirement for the first studio milestone. Gesture/AR novelty effects are exploratory and come after core camera quality and reliability.

## Priority 4 — Scenes, sources and creator workflows

| Feature group | Planned work |
|---|---|
| Scenes and overlays | Saved scene layouts; text, logos, lower-thirds, images and positioning; reusable local templates; scene switching and transitions. Do not copy Camo assets or templates. |
| Additional sources | Research normal Linux webcams, Android webcam/UVC modes, and supported capture devices. Add multiple phones/cameras, picture-in-picture and split layouts only after managing single-source reliability and resource budgets. |
| Screen/window input | Opt-in screen/window capture using desktop portals on Wayland and an appropriate X11 path, with explicit source selection. |
| Local recording | Record processed output with selectable destination, format, resolution/FPS, audio source(s), visible recording state and recoverable error handling. Account for disk space, interrupted saves and sync. |
| Audio mixing | Independent source levels/mutes and a measured virtual microphone mix where Linux routing permits; avoid making basic external-mic use complicated. |
| Streaming workflow | Preserve virtual-webcam interoperability with OBS and meeting apps. Direct RTMP/RTMPS output is a later feature after recording/output reliability; any stream credentials require safe storage and explicit user configuration. |
| Content organization | Local profile/scene/background/filter libraries, import/export and migration between versions. No account or online gallery required for basic use. |

**Scope gate:** integrate well with OBS first. A full broadcasting suite, multistreaming, browser-overlay execution and platform-account integrations are later research, not requirements for a useful Linux phone-camera studio.

## Shortcomings deliberately outside maintained scope

- **Windows/macOS desktop and iPhone/iPad support:** Iriun/Camo cover more platforms, but Linux + Android is this project's chosen scope. Community ports are welcome under the GPL; their maintainers must own platform-specific transport, packaging, support and verification.
- **Older Android versions:** Android 12+ is the current camera-capture floor. Alternative backends may broaden coverage, but no compatibility promise is made.
- **Commercial-product maturity:** documentation, test coverage, maintainability and a supportable device matrix must be earned through successive releases; adding features does not establish production reliability.

## Principles for every stage

1. Keep the basic controller useful, independently installable and GPL-licensed. No mandatory subscription, watermark, cloud account or telemetry.
2. Preserve a direct camera path. Opt-in studio processing must not silently increase delay or change recording quality.
3. State compatibility and performance claims only to the extent supported by published tests. Unsupported controls should be identified clearly.
4. Prefer small, reviewable releases. A roadmap item is not a deadline or a guarantee; research can end in a documented limitation.
5. Keep Android/host permissions understandable. Any companion-app requirement, network listener, persistent driver setup or external service must be an explicit user choice.

## Reference material

Reviewed December 1, 2026. The Camo-inspired priorities include framing, focus and image adjustment, background tools, profiles, scenes/overlays, and recording. Audio and source expansion are also relevant. Feature availability differs across Camo platforms/devices; these references establish inspiration, not feature parity or promised implementation feasibility.

- [Camo Studio overview](https://camo.com/studio)
- [Camo: adjusting video settings and audio](https://camo.com/support/camo/adjusting-video-settings)
- [Camo: getting started and connecting devices](https://camo.com/support/camo/camo-getting-started)
- [Iriun's official Linux downloads](https://iriun.com/)
- [Iriun Android feature listing](https://play.google.com/store/apps/details?id=com.jacksoftw.webcam)
