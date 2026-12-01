# PendrAIgon Phone Cam — Product Requirements Document

Version: 1.0 planning baseline · December 1, 2026
Owner: Wolf Bishop / Reply Botz · License: GPL-3.0-or-later
Status: **Proposed baseline for owner review. Not a claim of implemented or verified behavior.**

## 1. Purpose and product contract

Give Linux users a dependable Android-camera workflow with a calm, approachable desktop interface. Over time, add optional studio capabilities without making everyday camera use complicated. Premium means predictable behavior, excellent usability, accurate output, privacy, recoverability and supportable releases—not maximum feature count.

Linux + Android is a deliberate maintained scope. Windows, macOS and iOS ports are community possibilities, not internal delivery commitments. Camo is a capability reference, not a requirement to copy its interface, branding or every feature. Existing Linux alternatives make novelty and superiority claims inappropriate without evidence.

The basic controller remains useful independently of studio processing. No mandatory account, subscription, watermark, advertisements or telemetry. Optional local effects must not force a cloud service or silently degrade the direct capture route.

## 2. Users and jobs

| User | Job | Success |
|---|---|---|
| Nontechnical meeting participant | Connect a phone and appear clearly in a call | Completes setup and selects video/mic without understanding codecs or Linux device names |
| Neurodivergent business owner/freelancer | Set up a predictable meeting workflow with minimal decisions | Stable layout, remembered settings, clear next action and recoverable errors |
| Creator/educator | Frame a shot and adjust it during recording | Live controls preserve the output stream; receiving-app image matches expectations |
| Experienced Linux user/contributor | Inspect, configure and repair the workflow | Advanced settings, useful redacted diagnostics, reproducible builds and documented interfaces |

Do not assume every neurodivergent person has the same needs. Research participation is voluntary and requires no diagnosis disclosure. Core workflows must work with mouse, keyboard and accessible control names.

## 3. Release boundaries

| Stage | Included | Explicitly not required |
|---|---|---|
| Existing 0.1 alpha | Current controller, source and experimental AppImage | Stable-device claims, latency superiority, production assurance |
| Stable Basic 1.0 candidate | Simple GUI, reliable USB video/live controls, guided setup, verified profiles, packaging, security and support matrix | Wireless, phone audio, AI effects, recording or streaming inside the app |
| Studio Foundation candidate | Gated audio/sync, optional wireless, presets, framing and feasible camera/image controls | Every Android sensor control; full broadcasting suite |
| Studio candidate | Selected effects, scenes, additional sources and local recording | Mandatory cloud, accounts, universal hardware support |
| Later research | Direct streaming, advanced mixing, stabilization, AR/retouch, broader architectures | Any promised date or automatic inclusion in 1.0 |

Candidate stage names do not assign version numbers beyond the proposed Basic 1.0 target. Capabilities can be delivered independently after their gates pass. Full roadmap coverage does not mean one enormous release.

## 4. GUI and interaction requirements

| ID | Requirement | Acceptance |
|---|---|---|
| UX-01 | Main screen prioritizes preview, connection state, Start/Stop, Zoom, supported Camera light and camera selection only when useful | Ordinary camera use never requires opening Advanced; no technical device paths, logs or bitrate on the default screen |
| UX-02 | Progressive disclosure | Optional panels for framing/effects/scenes; Advanced contains technical settings; expanding a panel never starts capture or changes active output |
| UX-03 | Setup shows one actionable problem at a time | Clear next step for cable, phone approval, missing driver, permission or occupied device; details available without blocking basic guidance |
| UX-04 | Stable, calm interaction | No flashing indicators, unsolicited sounds, surprise modal loops, automatic panel opening or layout jumps; respect reduced-motion settings where available |
| UX-05 | Explicit change semantics | Mark live vs restart-required settings; pending edits do not affect active/reconnected sessions until applied; interruption consequences explained |
| UX-06 | Reversible experimentation | Reset an adjustment/profile; undo where feasible; restore useful defaults without deleting unrelated profiles; clearly identify destructive actions |
| UX-07 | Accessibility | Keyboard-only core tasks, visible unobscured focus, screen-reader names and meaningful state announcements; no color-only status; test Orca on a supported desktop |
| UX-08 | Readability and input | Adopt normal-text contrast >=4.5:1, large text/non-text indicators >=3:1, and 44x44 logical-pixel primary touch targets as project targets; test 100/150/200% scaling and 1024x768 viewport without inaccessible actions |
| UX-09 | Honest preview | Distinguish local mirror/preview pause from outgoing transforms; meeting output is authoritative; clearly communicate when preview and output differ |
| UX-10 | Usability gate | At least five first-time volunteers, including nontechnical and neurodivergent participants by voluntary self-selection; >=4/5 complete connect/frame/start/stop after prerequisites, without facilitator rescue, and all can locate recovery guidance |

WCAG 2.2 informs relevant desktop design targets; this is not a claim of whole-product WCAG certification. Record task completion, errors and hesitation with consent, not medical data. Failed critical tasks require redesign and retesting. Validate wireframes before implementing the simplified screen.

### Core flows

First use: open app → automatic prerequisites check → one guided setup action if required → authorize selected phone → preview → Start → select Phone Cam in receiving app, microphone separately. Detect a sole eligible phone; require an explicit choice for ambiguity.

Returning user: open → restore preferences → connect known phone → preview/Start. Do not silently resume transmitting after application restart. While the user has explicitly left a session active, a visible same-phone reconnect can resume it.

Failure: show plain-language cause/next action → preserve preferences and pending edits → reconnect/retry or Stop → details/export only on request. Stop cancels reconnect intent.

## 5. Functional requirements and stage mapping

| ID | Capability | Stage and acceptance |
|---|---|---|
| CAP-01 | USB phone/camera discovery | Basic: list authorized/unauthorized/offline devices; Android 12+ baseline; never silently switch phones or mistake a physical camera for loopback output |
| CAP-02 | Validated capture choices | Basic: declared modes and zoom ranges, supported default near 1080p/30 when available; report failed combinations accurately; no silent quality fallback |
| CAP-03 | Live zoom/torch | Basic: press/hold and accessible controls; no camera restart, focus stealing or global keystroke injection; distinguish requested vs confirmed/unsupported state |
| CAP-04 | Rotation, mirror and preferences | Basic: actual outgoing transform, atomic versioned per-phone/camera configuration; active settings isolated from pending edits; reset/export with validation |
| CAP-05 | Device recovery | Basic: bounded reconnect to pinned phone/output; duplicate producers prevented; explain busy/removed output; Stop terminates owned capture resources |
| OUT-01 | Virtual webcam interoperability | Basic: verify OBS and Chrome/Firefox receiving paths on the supported matrix, including concurrent preview and sensible device names |
| AUD-01 | Optional phone audio and Linux mic output | Foundation: source selection, mute/level and PipeWire routing; external mics remain simple; do not capture audio by default |
| AUD-02 | Sync and drift | Foundation: common timing model, measurement and user-adjustable compensation where appropriate; two-hour stability; no universal guessed offset |
| NET-01 | Optional wireless | Foundation: deliberate local pairing, authenticated/encrypted video and control, clear transport indicator, revoke/unpair, bounded recovery; no silent USB-to-Wi-Fi transition |
| CAM-01 | Focus/exposure/white balance | Foundation research gate: only expose verified controls per device/backend; manual focus/lock, exposure/ISO/shutter/anti-flicker, balance/temperature/tint where supported |
| IMG-01 | Framing and image tools | Foundation: crop/pan/zoom/reset, aspect profiles, brightness/contrast/gamma/color and LUTs; distinguish sensor controls from processing; larger-input cropping is not unlimited lossless zoom |
| PRE-01 | Profiles | Foundation: meaningful named profiles, import/export, migration and safe recovery; unsupported settings produce choices rather than silently interrupting output |
| FX-01 | Optional local effects | Studio: blur/remove/replace background, green screen, lighting correction, LUT strength and auto-framing; on/off bypass; measured quality/resource cost and licensed models |
| SCN-01 | Scenes/overlays | Studio: local layouts, logos/text/lower-thirds/images, preview, reset and transitions; sanitize imports; no arbitrary executable overlays |
| SRC-01 | Additional sources | Studio: verified Linux webcams/capture devices, multicam/picture-in-picture; explicit source permission and resource limits; screen/window capture uses appropriate desktop portals |
| REC-01 | Recording | Studio: explicit start/stop, visible state, destination, disk checks, recoverable interrupted saves, selected audio and synchronized output |
| PRIV-01 | Outgoing privacy pause | Studio or earlier if feasible: real slate/replacement to receiving applications, independent of local preview; hotkey optional; Stop remains available |
| STR-01 | Direct streaming | Later: opt-in configured destinations, safe credential storage, clear transmission state, retry/cancel and no accidental duplicate broadcast |

All advanced features need an identified implementation route and acceptance tests before scheduling. The present scrcpy camera options do not provide every sensor control; an optional Android companion or maintained backend extension requires a separate decision. Retouch/AR, stabilization, multistreaming and browser overlays remain lower-priority research.

## 6. Performance, stability and reliability

These are **proposed engineering targets**, not measured achievements. Validate reference hardware in planning gate G1 and revise openly if needed; never quietly weaken a target to pass a release.

| ID | Target | Method / boundary |
|---|---|---|
| Q-01 | Visible app shell within 3 s warm / 5 s cold; responsive immediate input feedback | Ten runs on named reference host; separate extraction/first-run setup timing |
| Q-02 | First video within 5 s after authorized phone/backend readiness; reconnect within 10 s after transport becomes ready | Twenty iterations; excludes human authorization and kernel installation; report p95 and failures |
| Q-03 | No app-caused blackout or restart across 100 live zoom/torch actions | Instrument process identity, frame continuity and receiving-app output |
| Q-04 | Initial USB 1080p/30 candidate: median glass-to-glass <=150 ms, p95 <=250 ms | >=100 samples with a disclosed high-speed-camera/clock method and receiving pipeline; provisional until baseline measured |
| Q-05 | No crash/hang in two-hour sessions and 100 start/stop cycles per required matrix row | Capture logs, frame pacing and process cleanup; no camera/LED left active after owned session stops |
| Q-06 | <1% app-attributable dropped frames and no recurring unexplained freezes >500 ms in reference session | Define timestamp gaps; separate source, network, receiver and thermal limitations; investigate any long freeze |
| Q-07 | No unbounded memory/resource growth | Track RSS, CPU/GPU and handles; candidate <=10% retained-memory growth between post-warmup and two-hour idle-equivalent checkpoints; explain legitimate cache changes |
| Q-08 | Audio stage: A/V offset within +/-80 ms and drift <=40 ms across two hours | Local output/recording measurements on reference configurations; receiver-induced delay reported separately |
| Q-09 | No forced quality change during active recording/streaming | Unsupported edits remain pending; disconnect preserves session settings; thermal/resource issues produce a choice |

Resource budgets for studio effects must be set per reference CPU/GPU before implementation. Do not promise a CPU fallback can run every effect in real time. Streaming/meeting Internet quality is outside the app's control; local and end-to-end results must be distinguished.

## 7. Security and privacy requirements

Assets: live camera/microphone content, recordings, phone authorization, imported profiles/assets, stream secrets, configuration, update integrity and host privileges. Trust boundaries: Android/USB; network peer; untrusted scene/profile/model files; GUI vs backend; local IPC; explicit privileged setup helper; release/dependency supply chain.

| ID | Requirement | Verification |
|---|---|---|
| SEC-01 | Normal capture/UI run unprivileged; setup is narrow and explicit | Audit helper inputs/path/environment and authorization; no general shell-command interface, automatic package upgrades, world-writable devices or Secure Boot bypass |
| SEC-02 | Private control channel and subprocess isolation | Owned private directory/pipe, ownership/type checks, bounded commands; argument arrays, validated options, no shell interpretation; test symlinks and malformed commands |
| SEC-03 | No hidden transmission or retention | Basic runtime operates without Internet and creates no media files unless requested; no telemetry/account; explicit diagnostics export with identifiers, home paths, secrets and media excluded/redacted |
| SEC-04 | Safe persistent state/imports | Atomic private configuration; schema/version validation, size/count limits, traversal/symlink defenses, safe asset decoding; no executable code in profiles/LUTs/scenes |
| SEC-05 | Network stage security | Threat review before any listener ships; paired peer authentication, encrypted transport, replay/session protection, revoke/unpair, rate limits and firewall guidance; never expose legacy unauthenticated ADB as a shortcut |
| SEC-06 | Secret handling | Future stream credentials use an available Linux secret store with explicit fallback policy; never plaintext logs, exports, process arguments or repository files |
| SEC-07 | Supply chain | Pinned hashes, dependency inventory/SBOM, vulnerability review, license/notices/corresponding sources, protected release procedure and published checksums/signature policy; checksums alone are not publisher authentication |
| SEC-08 | Safe updates | Explicit user action, trusted authenticated release metadata, atomic replacement and rollback; refuse invalid signatures/checksums; no auto-executed downloaded code |
| SEC-09 | Disclosure and recovery | SECURITY.md with a real monitored reporting route before public stable release; severity/response policy, security patch rollback and notification process |

Threat model must cover unauthorized viewing/control, confused device identity, malicious imports, privileged-helper abuse, local IPC spoofing, poisoned dependencies and secret leakage. Security testing cannot prove absence of vulnerabilities. Use OWASP desktop guidance as a checklist, not a certification claim. Red-team/fuzz key parsers and review privilege/network boundaries before relevant gates.

## 8. Architecture requirements

Separate: presentation/onboarding; session state machine; validated capability/configuration model; capture/control backend adapter; direct/processed frame paths; output adapter; later audio/clock service; optional network transport; storage; diagnostics; narrow setup helper.

UI must not block on discovery, device I/O or model loading. Backend failures must be isolated and visible. Use explicit command/result events and bounded queues, backpressure, timeouts and cancellation. Pin device/session identity and maintain separate desired, pending and confirmed state. Serialize conflicting lifecycle operations.

Required state model: Stopped → Checking → Waiting/Needs authorization → Starting → Streaming → Reconnecting or Recoverable error → Stopping → Stopped. Fatal error requires a clear recovery action. Stop overrides reconnection; normal restart never unexpectedly resumes capture. A separate recording/broadcast state must not be inferred from webcam capture alone.

The SDL/ELF bridge is a current implementation detail, not a permanent architectural commitment. Resolve its upgrade/testing/maintenance story before Basic stable. Prefer a documented upstream interface; record alternatives and consequences in an architectural decision record (ADR). Effects need a bypass route and a proven frame-processing/output prototype before the GUI grows.

## 9. Distribution, documentation and operations

AppImage is the first binary format; source installation remains supported. Initial binary scope is x86-64 Linux/glibc 2.35+, Android 12+ and compatible desktop libraries; ARM64 is gated. Freeze exact tested distro/desktop/phone/backend combinations per release. User-space packaging does not remove kernel-module, permission or signing requirements.

Provide a quick start, plain-language troubleshooting, uninstall/rollback, configuration location/reset, control reference, limitations, privacy statement, license notices, changelog and compatibility matrix. Document what uninstall removes; preserve recordings/user content unless explicitly chosen. Optional boot setup must have documented reversal.

Before public binaries: complete dependency redistribution/source obligations, release verification, owner signoff and support instructions. No uptime SLA or enterprise support promise is implied by the premium-quality objective.

## 10. Definition of product success and change control

Basic success: named supported users can set up and sustain a clear camera feed, use live controls and recover from a common fault without specialist help. Studio success additionally means optional enhancements improve the workflow without harming the basic path. Measure usability and quality with consented tests; no mandatory usage analytics.

Every requirement must map to a plan work item and evidence. Any feature or scope change records owner approval, affected IDs, UX cost, technical feasibility, test/security implications and release impact. Keep research, implemented and verified statuses distinct. No calendar commitments until critical experiments and resource estimates are complete.

Sources informing targets: [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/), [OWASP desktop security guidance](https://owasp.org/projects/thick-client-application-security-verification-standard/), and the official Camo references in [ROADMAP.md](../ROADMAP.md). These are reference inputs, not endorsements or compliance certifications. Requirements and numeric targets in this PRD are our proposed product decisions.
