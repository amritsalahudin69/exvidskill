# TSA — GAMEPLAY RUNTIME & QUALITY GATE CONTRACT

**Contract ID:** `TSA-GAMEPLAY-RUNTIME-QUALITY-GATE`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Scope:** Browser-based HTML games and interactive simulations; conditional coverage for Canvas 2D, Three.js/WebGL, WebGPU, soft body, water, audio and UI when present.  
**Parent:** `01_GAMEPLAY_EXECUTION_CONTRACT.md` (candidate).  
**Companion:** `02_INPUT_AI_PHYSICS_HANDLING.md`; `../corehandling/01_SHARED_CONTROL_EVENT_CONTRACT.md`; `../corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md`; `../corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md` (all candidate unless adopted).  
**Existing authorities preserved:** Approved project brief, actual game rules, canonical character, TSA Motion/Spatial contracts, source-specific visual quality and established acceptance evidence.

## 0. Purpose: validate the playable result, not the document

Define **bounded, reproducible, evidence-based acceptance** for a *particular tested game build*. This contract owns the **quality gate and evidence protocol**, not the gameplay production workflow, AI implementation, physics model, camera algorithm or UI code.

A running HTML page is **not** a verified game. A clean console is **not** proof of correct rules. A physics assertion is **not** visual proof. A film seeking test is **not** a live-game replay test.

Only verify features actually required by the accepted brief. Missing optional domains are `NOT_APPLICABLE`, with a reason; they are not automatic failures. Never make one large universal test suite mandatory for every game.

## 1. Preconditions and evidence identity

Before testing, identify:

- Approved objective/game rules, target mode and acceptance scope.
- **Exact** entry HTML/URL, repository/path, source and served artifact hashes, dependency versions and build timestamp or revision marker.
- Required browser, platform/viewport, input modes and performance class based on real target hardware.
- Required mechanics, AI, terrain, physics/contact, camera, UI, audio, water and game-to-video capture (if any).
- Actual time mode, timestep, seeded randomness, tick/event ordering and replay policy when relevant.
- Relevant existing known-good reference and test evidence; record its code/version/hash rather than assuming unchanged.
- Actual test harness and what it can *really* observe (static/logic/Chromium/visual/manual).
- **Quantitative acceptance thresholds set before test**: e.g., frame pacing, score timing, input latency, collision gap, peak memory, replay drift, only where relevant and measurable.
- `REUSE / EXTEND / BUILD` decision only when implementation work is being performed; quality evaluation alone does not authorize a build/rewrite.

**Version-governance rule:** equal filenames/version strings may contain different updates. Record content hash, semantic differences, provenance and approval status. A mismatch between tested and delivered artifacts invalidates claims for the delivered file.

## 2. Testing tiers — lowest cost first

| Tier | Purpose | Typical evidence | Claim limit |
|---|---|---|---|
| **S — Static/source** | Syntax, imports, asset mapping, rule configuration, release flags, hashes | Tool logs, source/diff | Cannot establish browser behavior |
| **L — Logic/state** | Rule legality, score progression, event order, AI plan validity, geometry/contact math | Deterministic unit/state traces | Cannot establish visible quality |
| **B — Browser interaction** | Actual input, loops, timers, UI feedback, console/network, pause/reset | Automated browser trace and interactions | Cannot establish user-visible motion quality alone |
| **V — Visual/gameplay** | Camera, character identity, perceived action, effects, readability | Critical-frame/short-motion inspection | Does not establish full playthrough |
| **E — End-to-end** | A complete representative session, winning/losing/reset path if required | Recorded/manual session report | Scoped to the tested build, mode and device |

Do not run thousands of full WebGL seeks for cheap geometry checks. Use state/geometry assertions before limited browser frame captures. Use existing tests when source/dependency/hash matches; rerun affected paths when relevant behavior changes.

## 3. Gate matrix G0–G11

| ID | Gate | PASS evidence, only when applicable |
|---|---|---|
| **G0** | Artifact & source identity | Tested URL/content hash matches delivered artifact; required resources resolve; provenance and supported platform recorded |
| **G1** | Startup & lifecycle | Actual browser starts with no blank render/critical exception; initializes once; pause/resume/reset/scene switch/dispose work where exposed; no duplicated loops |
| **G2** | Input & controls | Every required input device produces the intended action; release, held key, key-repeat, focus loss, pointer cancel, touch and remapping tested when supported |
| **G3** | Game rules & progression | Required legal/illegal actions, scoring, state transitions, win/lose/completion and restart verified by committed state plus visible result |
| **G4** | AI & autonomous actions | Required AI respects legal actions and collision, has bounded decision budget, avoids persistent stuck behavior; stale decisions cannot commit |
| **G5** | Physics, spatial & contact | Actual collision, triggers, grounding, obstacles and fast-object behavior comply with predeclared world-unit or normalized tolerances; no hidden teleport |
| **G6** | Character animation & canonical fidelity | Actual source geometry/material/identity preserved; locomotion visibly articulated; root/contact owner clear; no inappropriate scale or generic replacement |
| **G7** | Camera, UI, materials & feedback | Intended viewport shows gameplay, actionable objects and text legibly; HUD accurately reflects committed state; responsive layout and supported visual modes inspected |
| **G8** | Audio, water & effect events | Required cue/effect corresponds to committed event, correct position/timing, no duplicated side effects after pause/replay/scene change; specialized simulation checked only if requested |
| **G9** | Time, restart & replay | Appropriate time model implemented; reset returns documented initial state; optional recorded replay reproduces accepted state within declared tolerances |
| **G10** | Performance & stability | On named target device/browser, measured relevant frame pacing, CPU/GPU or memory behavior, long-enough session and resource cleanup meet predeclared targets |
| **G11** | Regression & handoff | Modified dependency cone has targeted regression checks, no previously accepted behavior lost; known limitations and exact verified output path documented |

Gate statuses: `PASS`, `FAIL`, `PARTIAL`, `BLOCKED`, `NOT_TESTED`, `NOT_APPLICABLE`.  
A written contract statement is never evidence for runtime `PASS`. A requirement that is applicable but untested is `NOT_TESTED`, not `NOT_APPLICABLE`.

### 3.1 Hard blockers

Do **not** report `PRODUCTION_READY` if any required critical gate is `FAIL`, `BLOCKED` or `NOT_TESTED`: startup, primary input, win/lose/goal progression, required contact behavior, canonical integrity where required, or scene/game lifecycle. Other gates can be `PARTIAL` only if the deliverable is explicitly labelled partial and missing coverage is disclosed.

No global thresholds are implied. A threshold missing for a claimed quantitative measurement means that quantitative claim is `BLOCKED`; qualitative visual assessment can still be reported separately.

## 4. Acceptance scenarios (select relevant ones, do not blindly execute all)

| Game class | Minimum meaningful scenario |
|---|---|
| **Arcade/character** | Move→release→obstacle→action→result→restart; test focus loss; inspect walk/ground |
| **Sports/ball** | Valid and invalid contact, one complete rally/round, score change, AI response, rematch |
| **Exploration** | Traverse valid path, reject blocked path, interact with real prop, camera stays usable |
| **Soft-body** | Grab/drag/release, collision, damping/settling, numerical stability, reset |
| **Water simulation** | One real disturbance, observable ripple, audio/event match, stale-event protection |
| **Puzzle/educational** | Correct/incorrect attempt, feedback and completion; rule truth separate from effects |
| **Interactive cinematic** | Input changes only authorized state, shot/scene control remains coherent |
| **Game-to-video** | Record→restore→replay→capture representative frames; no duplicate score/SFX |
| **Offline standalone** | Disconnect network/block CDN and source-model fetches; startup and functionality remain valid if offline was promised |

Game class is descriptive; combine scenarios only for features actually present. A 2D game has no obligation to implement 3D ground probes. A game without AI has no AI gate to fail. A film-only project follows its Film Runtime acceptance instead, unless gameplay is explicitly integrated.

## 5. Cross-domain validation — shared event is not shared authority

1. **Input → rules:** Verify an attempt produces a request, not an automatic scored outcome.
2. **Rules → physics:** Accepted commands lead to exactly one declared trajectory/contact writer.
3. **Physics → rules:** Collision/land/goal events are proven from the simulation or validated scene facts, not merely rendered animation.
4. **Rules → motion:** Canonical pose/locomotion consumes committed action and speed; no double root movement.
5. **Rules → presentation:** UI, camera, audio, water and particles reflect committed events without changing gameplay truth.
6. **Clock/lifecycle:** Pause, focus loss, reset, scene switch and replay do not retain stale commands, running timers or duplicate effects.
7. **Film capture:** Rendering at a replay timestamp does not create new irreversible events.

The specialized Input/AI/Physics contract **defines these handoffs**; the present contract **checks their observed behavior**. Do not duplicate their internal implementation rules here.

## 6. Determinism and replay: explicit promise boundary

**Live game:** same elapsed wall time need not imply same state if player input differs. Do not require film-style arbitrary backward `setTime(t)` from an unrecorded live simulation.

**Deterministic simulation/replay:** declare initial state, tick order, fixed-step configuration, RNG seed, accepted input/AI event log, external inputs and runtime/numerical constraints. Compare state checkpoints and representative images at the same logical simulation ticks.

Use project-appropriate tolerance by state class: exact integer score, bounded numerical drift, collision/contact classification, and visible shot parity. If nondeterminism cannot be controlled, report **replay limitation**, do not fabricate a deterministic PASS.

**Audio:** replay/scrub has an explicit effect policy (silent evaluation vs cue-on-play); counting/score must not be re-committed by replay.

## 7. Performance measurement: report facts, not universal promises

A production profile defines the relevant test device and targets **before** running tests, e.g.:
- Target viewport/aspect ratio and display refresh.
- Main loop pacing: median and high-percentile frame time, dropped/long frames over a declared window.
- Input-to-accepted-action latency when consequential to interaction.
- CPU, GPU or memory budget where measurable on the target system.
- Stability through resets, scene transitions and a representative session duration.
- Assets/network state and browser visibility when comparing runs.

Do not impose an arbitrary 60 FPS rule or one physics timestep on all games. A frame-time value measured in a powerful desktop browser does not certify a phone. Do not claim hardware GPU utilization unless measured with a supported tool.

Performance acceptance is project/device-scoped; a **known resource limitation** is reported instead of masked by lowering canonical geometry/material quality without authorization.

## 8. Failure triage — first responsible layer

| Failure | Diagnose first | Do not patch by |
|---|---|---|
| Blank render | Loaded HTML/imports/renderer/first exception | Rebuilding canonical assets |
| Stuck movement | Input held/release or stale controller state | Increasing player speed |
| Wrong score | Rules authority/committed contact event | Editing only UI text |
| AI unable to reach | Observation, planner bounds, obstacle/nav data | Teleporting AI or disabling collisions |
| Floating/penetrating | Actual provider, bounds, contact probes, owner | Assuming global floor `y=0` |
| Duplicate effects | Event identity, tick/epoch, lifecycle | Muting all sounds |
| Failed replay | Seed, tick ordering, checkpoint, event log, stale callback | Declaring visual screenshot equivalent |
| Unreadable scene | Actual camera FOV/frustum, body bounds, lighting | Shrinking canonical character arbitrarily |
| Slow runtime | Measured bottleneck, real target hardware | Blindly rewriting engine |
| Different result across builds | Executed/delivered hashes, dependency/content diff | Comparing filenames/version only |

Find the first unique failure, inspect its narrow dependency cone, patch the smallest responsible layer, run affected regression once, record evidence and STOP.

## 9. Test budget and change impact

**Plan only tests justified by a changed capability.**

| Change | Minimal required test focus |
|---|---|
| Rules update | Logic state path + visible score/outcome |
| Input adapter | Device path + focus/release + affected gameplay |
| AI planner | Legal/invalid decisions + stuck/fallback + affected interactions |
| Physics/contact | Geometry assertions + affected browser contact/motion |
| Character adapter | Character conformance + affected game integration |
| Camera/UI | Visual viewport checks + affected input readability |
| Audio/water effects | Event reconciliation + playback/scene cleanup |
| Clock/replay/lifecycle | Tick/seek/restart/scene-switch and stale-event regression |
| Documentation only | Static links/contract content consistency; **no automatic runtime recertification** |

Budget search/physics samples, browser screenshot count, GPU work and session duration according to declared risk. On runner timeout or external blocker, preserve completed evidence and label unexecuted gates; never loop indefinitely.

## 10. Acceptance report — required handoff

```text
TSA GAMEPLAY QUALITY REPORT
Project / mode:
Approved objective:
Tested source + SHA-256:
Served URL / served artifact hash:
Delivered output / SHA-256:
Browser / OS / viewport / hardware:
Contract IDs + actual content hashes + adoption status:
Applicable gameplay domains:
Required game scenarios:
Predeclared tolerances and performance targets:
Test tiers actually executed: S / L / B / V / E
G0 Artifact:
G1 Startup/lifecycle:
G2 Controls:
G3 Rules/progression:
G4 AI:
G5 Physics/spatial:
G6 Motion/canonical:
G7 Camera/UI/material:
G8 Audio/water/effects:
G9 Time/restart/replay:
G10 Performance:
G11 Regression/handoff:
Critical visual evidence (screenshots/clip IDs):
First error and assigned owner:
Exactly changed files:
Known limitations and untested cases:
RESULT: PRODUCTION_READY | PARTIAL | FAIL | BLOCKED | NOT_VERIFIED
STOP: REACHED | BLOCKED
```

`PRODUCTION_READY` is an evidence-based claim for the **tested scope and build**, not a universal guarantee for every browser, game, AI path or graphics device.

If the project does not require certain domains, mark `NOT_APPLICABLE` with reason; do not artificially penalize the score. A critical missing behavior cannot be dismissed through such a label.

## 11. Contract adoption and provenance

1. This is a **candidate**, not a runtime certification or instruction to auto-migrate prior projects.
2. Current explicit user approvals, canonical assets, accepted project brief and actual source facts take priority over generic PDF game prompts.
3. `01_GAMEPLAY_EXECUTION_CONTRACT.md` owns overall workflow; `02_INPUT_AI_PHYSICS_HANDLING.md` owns input/AI/physics semantics; this document owns **acceptance/evidence**. Existing Character Motion, Spatial, Film Runtime and Core Handling retain their specialized scopes.
4. Before adoption, perform content/hash/semantic comparison of actual files, not filenames or apparent version sequence alone. An unchanged version may hide meaningful edits. Record approval and supersession explicitly.
5. Select one existing representative game and, if game-to-video interoperability is in scope, one replay/capture fixture. Run bounded acceptance; document what was and was not observed.
6. Validation does not authorize reimplementing sound, camera, physics, AI, animation, or rendering systems. Use `REUSE → EXTEND → BUILD` only for concrete missing capabilities.

**Finish line:** evidence reports accurately match the delivered file and required scenario gates. Stop on `PRODUCTION_READY` within defined scope, or precise `FAIL`/`BLOCKED` with smallest corrective action. Do not extend the test matrix without a reason.

**End of proposed contract — no existing repository or accepted TSA production contract modified.**
