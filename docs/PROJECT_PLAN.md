# PendrAIgon Phone Cam — Execution and Quality Plan

Version 1.0 planning baseline · December 1, 2026
Owner: Wolf Bishop / Reply Botz
Status: **Planning only. Feature development paused pending owner review of this baseline.**

Read with [PRD.md](PRD.md) (requirements) and [ROADMAP.md](../ROADMAP.md) (direction). The PRD governs acceptance; this plan governs delivery. Neither retroactively marks prototype behavior production-ready.

## 1. Delivery model and responsibilities

Ship small increments behind explicit gates. Complete Basic before making the studio interface the default. Wireless, audio and effects are independent workstreams; none can waive another's gate. A phase is complete only with evidence, not code merged.

| Responsibility | Accountable role |
|---|---|
| Product scope, usability tradeoffs, milestone acceptance and release approval | Wolf, product owner |
| Architecture, implementation, ADRs and technical risk evidence | Assigned development owner; currently not a separately staffed role |
| Security review and release boundary checks | Named reviewer per milestone; independent review where available |
| Hardware/distro results and regression execution | Assigned QA/contributor plus owner-provided hardware access |
| Release assembly, dependency notices, signatures and rollback verification | Named release maintainer, initially owner/developer |

These roles are responsibilities, not assumptions about employees, budget or available hardware. If the same person fills multiple roles, record the review limitation. External testing/review spend needs an owner-approved budget. AI-produced code/docs still require verification.

## 2. Gates and work packages

| Gate / package | Deliverables and prerequisite | Requirements covered | Exit evidence |
|---|---|---|---|
| G0 — Planning agreement | Review PRD/plan, choose first supported host/phone matrix, assign responsibilities and resolve blocking questions | All scope and UX-01–10 | Owner records approved/revised baseline; no feature implementation before this review |
| G1 — Feasibility and measurement | Prototype integrated preview/output, maintainable live control, failure isolation; establish measurement rig/reference hardware and resource budgets; initial threat model/ADRs | CAP-03, OUT-01, Q-01–09, SEC-01/02; architecture | Recorded technical decisions, baseline measurements and realistic estimate ranges; unresolved hard limits explicitly accepted or scope reduced |
| G2 — Simple-controller design | Low-fidelity screens and clickable flow for first use, daily use, multiple phones, pending edits and fault recovery; accessibility review and first usability round | UX-01–10, CAP-01/02/04, PRIV-01 design | >=4/5 first-time users complete core tasks without rescue after prerequisites; design findings closed/retested; owner approves interaction model |
| G3 — Basic implementation hardening | Separate UI/state/backend; finish setup, correct session semantics, output verification, preferences/schema and diagnostics; migrate old configuration safely | CAP-01–05, OUT-01, SEC-01–04, UX-01–09 | Automated integration/fault tests plus supported hardware demonstration; no regression of direct capture |
| G4 — Basic release candidate | Clean installs, soak/performance/accessibility/security checks, documentation, licensing inventory, release build and rollback drill | Q-01–07/09, SEC-07–09; distribution | Completed Basic release checklist and required matrix; no open blockers; owner signs off Basic 1.0 candidate |
| G5A — Audio/sync | Design clock/routing model and PipeWire adapter; prove optional phone audio and external-mic coexistence | AUD-01/02, Q-08, SEC-03 | Local output, recording and long-session sync evidence; clear mute/feedback handling |
| G5B — Optional wireless | Transport/companion ADR, pairing UX, authentication/encryption/revocation, congestion/recovery tests | NET-01, SEC-05, CAP-05 | Security review and same-device pairing/reconnect tests; no hidden listeners or fallback |
| G6 — Studio foundation | Feasibility-gated focus/exposure/WB, precise framing, processing path, profiles and real outgoing pause | CAM-01, IMG-01, PRE-01, PRIV-01 | Per-feature hardware support/latency matrix; plain route preserved; feature usability test |
| G7 — Effects | Local effects pipeline and selected background/lighting/LUT/auto-framing tools; licensed optional models | FX-01, SEC-04/07, Q-04–07 | Measured effect quality/frame pacing/thermal/resource budgets, bypass and failure recovery |
| G8 — Creator workflows | Scenes/assets, additional sources, mixing and local recording; portal integration | SCN-01, SRC-01, REC-01, AUD-01/02 | Source permission, import, disk-failure and sync tests; creator-task usability evidence |
| G9 — Later research | Direct streaming and other optional enhancements, separately scoped | STR-01, SEC-05/06 | ADR, threat review and independent acceptance plan before development |

G1/G2 can inform each other after G0. G5A/G5B can be separate releases after G4; no requirement to implement them in parallel. G7/G8 require the relevant frame/output architecture from G6; multicam also needs resource and timing proof. No phase has an assigned date yet.

## 3. Initial backlog and evidence ledger

Create tracked issues only after baseline review; use the IDs below to keep scope traceable. Each issue must include requirement IDs, current behavior, proposed change, acceptance, dependencies, risks and evidence link.

| ID | Next concrete task | Priority / initial state |
|---|---|---|
| PLAN-01 | Owner review and approval/revisions of planning baseline | P0 / pending |
| LAB-01 | Inventory available phones/hosts; choose reference configurations; document unavailable test coverage | P0 / pending |
| ARCH-01 | Decide supported live-control interface and backend upgrade contract | P0 / research |
| ARCH-02 | Prove preview, processed/direct output and bounded process failure behavior | P0 / research |
| UX-PLAN-01 | Wireframes and first-use/recovery prototype; recruit consented usability volunteers | P0 / pending |
| QA-01 | CI for unit/integration/fault tests, build smoke checks, lint/static analysis and requirement mapping | P0 / pending |
| PERF-01 | Repeatable latency/frame-pacing/soak harness and apples-to-apples Iriun comparison | P0 / unmeasured |
| SEC-PLAN-01 | Threat model, helper/IPC review, import limits and security-reporting route | P0 / pending |
| REL-01 | SBOM/notices/corresponding-source inventory, trusted release/signature policy, rollback | P0 / pending |
| COMPAT-01 | Clean-install and physical-device matrix with reproducible evidence | P0 / pending |
| AUDIO-PLAN-01 | Clock/PipeWire feasibility experiment | P1 / gated on G4 |
| NET-PLAN-01 | Paired wireless/optional companion ADR | P1 / gated on G4 |
| STUDIO-PLAN-01 | Per-feature sensor/processing feasibility and cost budgets | P1 / research after Basic direction proven |

Maintain a requirement ledger in issues or a versioned table: requirement ID → issue → implementation commit → automated/manual test → result/environment/date → unresolved risk → owner acceptance. The 27 existing prototype tests are starting evidence, not proof that every new PRD requirement passes.

## 4. Test strategy

| Layer | Required coverage |
|---|---|
| Unit/property/fuzz | Capability parsing, settings/migration, invalid imports, identifiers, state transitions, bounds and command serialization; malformed/truncated/oversized input |
| Integration | Real Qt event loop and process cancellation/timeouts; backend adapter; IPC; duplicate sessions; missing tools; settings failures; output-device changes |
| Hardware | At least two Android manufacturers, front/rear and reported special lenses; actual vs declared modes; USB direct/hub, authorization/lock and reconnect behavior |
| Host compatibility | Candidate minimum and current supported distro versions; KDE/Wayland and a second desktop stack plus X11; actual selected Intel/AMD/NVIDIA paths when hardware is available; do not imply untested combinations |
| Receiving apps | OBS local recording and browser webcam selection in current Chrome/Firefox; include meeting send/record path where account access permits; local success is not proof of receiver behavior |
| Performance/soak | PRD Q targets, 100 control/start-stop actions, two-hour session, suspend/resume, CPU/GPU/RSS/temperature and frame timing; repeat comparable competitor trials |
| Accessibility/usability | Keyboard, focus, Orca, contrast, scaling, small-screen access, reduced motion; five-user first-use/recovery round and targeted retests |
| Security | Helper/IPC abuse, unauthorized peer, symlinks/traversal, oversized assets, secret redaction, dependency findings, tampered update, unauthorized capture/resume |
| Failure recovery | Backend crash, occupied/removed camera, permission loss, interrupted update, corrupt config, full/unwritable disk, resource exhaustion and later packet loss/clock drift |

Use physical hardware for device/latency/driver gates. Mocks and offscreen UI tests cannot replace it. Each test record includes build hash, dependency/backend versions, OS/kernel/desktop, phone/Android, transport, mode, receiver, steps, expected/actual result and sanitized supporting evidence. Obtain permission before retaining anyone's camera/audio or usability recordings; use synthetic targets wherever possible.

## 5. Defects, risk and release policy

| Severity | Example | Policy |
|---|---|---|
| S0 critical | Unauthorized media disclosure, credential theft, dangerous privilege boundary | Stop affected releases; contain, investigate and notify through the security process |
| S1 blocker | Data loss, capture after Stop, recurring crash/hang, inability to complete core task on supported configuration | Blocks relevant stable release |
| S2 major | Supported control/output mismatch, unrecoverable setup flow, material sync/performance regression | Fix before relevant stable release or explicitly narrow supported scope and document evidence |
| S3 minor | Cosmetic defect with a usable workaround | Triage; owner can defer with rationale |

Unknown high-impact security findings are investigated, not waived as cosmetic. Published dependency vulnerabilities need applicability analysis, mitigation/upgrade or a recorded release decision. Label alpha limitations honestly.

### Risk register

| Risk | Early signal | Mitigation / decision gate |
|---|---|---|
| SDL/ELF coupling breaks after upgrade | Live events no longer reach backend | ARCH-01 ADR, pinned versions, real build regression; do not silently ship missing controls |
| Android vendor/API differences | Declared modes/locks/zoom fail | Capability checks plus physical matrix; hide unsupported features; optional backend research |
| Kernel/permissions/Secure Boot friction | Clean install cannot create output | Guided diagnostics and distro instructions; no unsafe permission workaround |
| Effects overwhelm hardware | Heat, frame queues or sync deterioration | Bounded queues, measured budgets and opt-in bypass; defer effects that fail targets |
| GUI becomes complicated | User hesitation, crowded default screen | G2 prototype gate and per-feature UX review; optional panels, reject low-value complexity |
| Scope exceeds available time/support | Many features but no stable Basic | Small gated releases; owner prioritization; estimate after research and defer optional work |
| Binary distribution/source obligations incomplete | Missing dependency/source inventory | REL-01 blocks public binaries; source repository alone is insufficient |
| Wireless/companion increases attack surface | New listener/pairing/storage behavior | Independent threat model and security gate before scheduling |

## 6. Workflow and definition of done

For each change: select approved issue → review relevant PRD IDs → design/ADR if needed → small implementation → appropriate automated/manual tests → UX/security/performance review when affected → documentation → reviewable PR → merge → update evidence/status. Do not repeat unrelated tests without a reason. Documentation-only edits need structural/link/consistency checks rather than runtime tests.

A feature is done only when acceptance passes, limitations are recorded, relevant regression tests exist, accessibility and error states are checked, secrets/media do not enter logs, and a rollback/recovery route exists. A feature flag is not a waiver of security requirements. Do not merge a new studio capability merely to fill a roadmap checkbox.

Use protected main and reviewed pull requests once the owner chooses repository rules. Pin release dependencies/actions and minimize CI token permissions; untrusted PRs must never receive release credentials or execute privileged publication steps. Sign/release only from an approved commit using a documented maintainer process. Exact enforcement and signing implementation are REL-01 decisions, not claims about current GitHub settings.

## 7. Basic release checklist

- G0–G3 evidence complete; supported configurations and unresolved limitations published.
- Required functionality/UX/security/Q criteria pass on the selected matrix; no open S0/S1 or unaccepted S2.
- Clean install, first-use, upgrade, rollback, uninstall and app/config restart behavior verified.
- Direct/processed distinctions and camera/mic activity indicators are correct; Stop and privacy behavior verified.
- GPL/dependency notices, corresponding sources, SBOM, checksums and authenticity procedure complete.
- Quick start, troubleshooting, compatibility, privacy, security reporting and changelog reviewed.
- AppImage built from the accepted source revision, tested as the delivered artifact, and malware/dependency findings reviewed.
- Owner signs off the release record, including known issues and hardware evidence. Only then publish stable binaries.

Release records must name the source commit/artifact hash and evidence links. A startup smoke check does not satisfy this checklist. Retain the previous known-good package and clear rollback instructions. Verify hotfixes against the failing case plus affected regression suite.

## 8. Open decisions and review agenda

| Decision | Proposed direction | Must resolve by |
|---|---|---|
| Initial support matrix and minimum host performance | Start with available hardware and a small explicit distro/desktop set; keep published claims narrow | G0/G1 |
| Numeric performance targets | PRD Q targets are provisional; collect baseline before committing marketing or schedule | G1 |
| Scope of Basic 1.0 | USB video, uncomplicated GUI, reliable live controls/setup; no mandatory studio work | G0 |
| Backend/control and preview integration | Prefer supported/maintainable interface; prototype alternatives and document tradeoffs | G1 |
| Testing/review capacity and cost | Inventory owner hardware/time, volunteer access and any independent review budget | G0/G1 |
| Trusted binary publication and sources | Define signing, maintainer access, dependency source distribution and update policy | Before G4 |
| Phone audio and wireless implementation | Separate feasibility studies; preserve external mic/direct USB paths | Before respective G5 work |
| Studio processing and hardware acceleration | Benchmark before selecting models/pipeline or promising CPU fallback | Before G6/G7 |

The next action is **PLAN-01 review**, not another feature implementation. After approval, size the G1/G2 work in small tasks and provide best/likely/worst effort ranges with assumptions. No invented delivery dates, staffing or budget. Review progress at each gate and at owner-agreed checkpoints; update PRD, plan and roadmap together when scope changes.
