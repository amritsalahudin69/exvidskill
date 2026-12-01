# TSA — TIME, SIMULATION & REPLAY HANDLING CONTRACT

**Contract ID:** `TSA-TIME-SIMULATION-REPLAY`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Scope:** HTML film/animation, interactive HTML games, and recorded game-to-film capture; renderer-agnostic.  
**Companion:** `01_SHARED_CONTROL_EVENT_CONTRACT.md` (candidate).  
**Authority:** Additive coordination contract. Does not supersede the actual approved TSA Film Execution, Character Motion, Spatial, Story Bible, HTML Film Runtime, cinematic, or project-specific contracts.  
**Activation:** Explicit selection or future approval as active companion; document presence alone does not activate it.

## 0. Purpose, constraints, and non-goals

Define compatible semantics for film absolute time, fixed-step interactive simulation, event ordering, and recorded replay **without pretending all three are identical**. Define how pause, reset, seek, playback, render capture, audio, and time-dependent environment state interact across domain owners. Support source-first `REUSE / EXTEND / BUILD`, small reversible implementation, bounded evidence, and STOP.

This document **does not** require a universal clock module, a global event bus, a physics engine, frame-perfect floating-point equality on all devices, event sourcing, or a new recording system in projects that do not need one. It cannot authorize rewriting a known-good film player, character adapter, gameplay loop, or canonical asset.

## 1. Existing TSA boundaries preserved

1. The **Film Master/scene orchestrator** owns film-wide time, shot sequence, film-to-scene local time, and cinematic handoff. Existing scene `setTime(seconds)`, `play()`, `pause()`, `update(deltaSeconds)`, `reset()`, and related interfaces remain authoritative where already adopted.
2. The **Shared Motion Engine/character adapter** maps the approved time/action into character-specific pose and contact phases; it does not create a second uncontrolled frame clock or independently translate a root owned by the scene.
3. The **Gameplay rules/controller** owns accepted interactive commands and rule state; the **physics/simulation owner** owns state integration within its declared boundary; rendering and UI observe rather than silently mutate authoritative state.
4. The **Environment provider** supplies time-dependent surfaces/platforms where declared. Ground/contact sampling is evaluated at the correct logical time using the actual spatial interface.
5. The **Audio owner** manages cue scheduling and side effects; synthetic narration must not be added in violation of the film/Story Bible voice policy.
6. Specific approved story, episode, gameplay, and runtime contracts take precedence within their domains; no example prompt from the reference PDF overrides them.

## 2. Declare exactly one primary time mode per runtime context

| Mode | Canonical inputs | Authoritative progression | Arbitrary backward seek? | Typical use |
|---|---|---|---|---|
| `ABSOLUTE_TIMELINE` | Film time `t`, approved shot schedule, deterministic inputs | Scene/film clock | **Required** for declared seekable film paths | Authored HTML film, cinematic scene, frame capture |
| `FIXED_STEP_SIMULATION` | Committed input/action at simulation ticks, initial state, fixed `dt` | Simulation tick authority | **Not inherently required** | Live interactive game, physics, water |
| `RECORDED_REPLAY` | Provenance of initial state/checkpoint, recorded authoritative inputs/events, tick/time map, compatible runtime | Replay driver feeding the appropriate simulation | Only to reconstructible checkpoints plus deterministic forward simulation | Game playback, reproducible gameplay capture |

A production may include more than one time domain (e.g., film shot plus water simulation), but must explicitly define the *bridge* and the single owner of each domain's progression. Do not label a live, unrecorded game as rewindable merely because `performance.now()` or a media scrubber exists. An MP4 is visual output, **not** a substitute for a reconstructible gameplay replay.

## 3. Clock and coordinate semantics

For each active time domain, declare only actual needed fields: `timeDomain`, `owner`, `timeUnit`, `origin`, `rate`, `duration` or `openEnded`, `pausePolicy`, `resetPolicy`, and `bridgePolicy` when crossing domains. Use seconds for public film time and a nonnegative integer tick for fixed-step simulation; wall time must not be confused with logical time.

- **Wall/monotonic time:** measures elapsed real time for scheduling, accumulator, performance, or audio unlocking. It is **not** the authoritative source of canonical pose after a film seek.
- **Film global time:** absolute timeline time in seconds; maps deterministically to exactly one active shot/scene or a declared transition composition at each boundary.
- **Scene local time:** `t_local = t_film - sceneStart`, clamped/validated per existing scene runtime rules; do not invent a uniform clamp policy when the approved film contract specifies a different boundary.
- **Simulation tick:** `n = 0,1,...` with configured fixed `dt`; logical simulation time is `n * dt` relative to the declared origin. Input eligibility/commit occurs at a documented tick boundary.
- **Audio clock:** independent audio device scheduler synchronized through a declared cue bridge; `AudioContext.currentTime` is not film state authority.
- **Render time:** display/capture sampling time. Drawing must not silently advance gameplay state twice.

No mandatory global variable names or methods. Existing APIs may provide equivalent behavior with thin adaptation.

## 4. Absolute film timeline — deterministic reconstruction

1. For a given approved scene/asset versions, input data and absolute time `t`, recompute the same **logical and visual state** within predeclared tolerances regardless of previous playback or seek order.
2. Shot entry/exit, visibility, poses, character/world transforms, camera target, lighting, timed effects, and scene-local properties derive from the timeline or an explicitly restorable deterministic state.
3. `setTime(A) → setTime(B) → setTime(A)` must reproduce state `A`. `reset()` then `setTime(A)` must agree with direct seek when the same initial conditions apply.
4. Do not integrate elapsed deltas repeatedly into a scene's canonical transform during arbitrary seek. Character and camera smoothing state must be reset or analytically evaluated on seek to avoid stale delta jumps.
5. During active playback, update/draw order is documented: resolve timeline → resolve authoritative action/placement → evaluate poses/contact/environment → evaluate camera/effects → render. Respect actual project dependencies; never let camera smoothing write character state.
6. The final frame, transitions, and duration must honor the approved Story Bible/shot timeline. Frame capture targets logical times `t = frameIndex / fps` or a declared equivalent mapping without relying on real-time rendering speed.
7. If a visual feature uses stochastic or history-dependent simulation, declare a **reconstruction strategy** (stateless evaluation, deterministic precompute, checkpoint plus fixed-step resimulation, or render-only approximation explicitly approved). Mark arbitrary seeking `BLOCKED` if none is valid; do not silently return a random or stale state.

## 5. Interactive simulation — stable progression

1. Choose a fixed logical step `dt` appropriate to the existing game/physics system; **no universal mandated 1/60, 1/120, or 1/360**. Preserve proven project solver settings unless a tested defect justifies change.
2. Accumulate measured wall delta only in the designated simulation driver. Clamp/reconcile large deltas and declare maximum catch-up steps; do not introduce uncontrolled spiral-of-death loops. If backlog exceeds the budget, use a documented slowdown, drop/skip, or resync policy and report its effect on determinism.
3. Order within each simulation tick is explicit, e.g.: ingest accepted/recorded inputs → commit gameplay transitions → advance applicable motion/physics/environment solvers → resolve collisions/contacts → publish committed events → expose snapshot to views. Actual dependency ordering may differ but must have exactly one owner and no implicit duplicate update.
4. Distinguish **gameplay logic tick** from **visual interpolation** between committed snapshots. Interpolation must not change authoritative collision, scores, or character root state.
5. Pausing freezes designated logical progression and tick-driven event generation; user interface and non-mutating rendering may continue. Background tab, visibility changes, or resume must not insert an unexplained enormous timestep.
6. Randomness that affects replayable authority comes from a declared, recordable seeded generator or the accepted result stream. Cosmetic randomness may be exempted only when it cannot affect game logic or claimed replay visual parity.
7. Floating-point drift, platform differences, async resource completion, and external/network input limit exact reproducibility. Declare tolerance, supported runtime, and recorded dependencies before claiming deterministic replay.

## 6. Replay and state restoration

`RECORDED_REPLAY` is **conditional capability**, not an automatic requirement for every game.

### 6.1 Required provenance when a replay is promised

Record the minimum information needed for reconstruction:

- Source/build identity and hash; relevant simulation/gameplay/character/physics versions and world/provider profile.
- Initial state or checkpoint identity/hash (including mutable world, gameplay state, and simulation-owned actor state).
- Fixed `dt` / tick origin, accepted input/event types, application tick and stable order; specify whether raw inputs, approved commands, or committed events are authoritative for this replay.
- RNG seeds or captured nondeterministic results that influence state; external inputs/assets and asynchronous decisions that can change state.
- Recording extent, completeness markers, and terminal/stop condition; replay must report missing slices or schema/version mismatch, not guess.

### 6.2 Replay semantics

1. Restore an authentic initial checkpoint; clear transient pending commands, timers and effect dispatch according to lifecycle ownership.
2. Reapply recorded authority through the appropriate deterministic tick driver, not by directly forcing render positions while claiming game-state replay.
3. Preserve event ordering and event identity; de-duplicate non-idempotent effects within the current replay epoch but allow legitimate new playback sessions.
4. For backward seek, load the nearest valid earlier checkpoint (or initial state), then deterministically advance to target tick. Do not demand arbitrary instant rewind without available checkpoints or a reversible solver.
5. Validate replay by comparing declared state hashes/selected authoritative quantities at checkpoints. For visual parity, inspect selected rendered frames separately; state PASS is not visual PASS.
6. Incompatible runtime/schema, missing recorded input, unrecorded nondeterministic external effects, or nonrestorable simulation state must be reported `BLOCKED`/`PARTIAL`, not claimed as deterministic playback.
7. A video export may sample recorded replay deterministically; exporting a movie alone does not certify gameplay replay.

## 7. Cross-domain bridge rules

| Bridge | Owner and mapping | Invariant |
|---|---|---|
| Film → character | Film clock provides absolute local time; character adapter evaluates pose | No second character clock, no double root translation |
| Gameplay → character | Gameplay commits action; motion adapter maps actual pose; trajectory owner declared | No root-only fake locomotion or unapproved transform writes |
| Game/film → physics or water | Simulation driver receives committed impact/disturbance at tick or mapped film time | No duplicate impulse after seek/replay; fixed solver state reconstructible if seeking promised |
| Environment → contact | Environment provider samples actual support at relevant logical time | Never substitute `y=0` for absent/invalid surface |
| Timeline/event → audio | Cue owner maps logical event to audio-clock scheduling and session epoch | No historical cue spam after seek, duplicates, or leaked sounds after exit |
| Game/film → camera | Mode-specific camera director reads authoritative target/shot data | Camera smoothing state does not survive invalid seek/reset; game camera does not override locked film shot |
| State/event → UI | UI reads committed snapshot and emits intent through approved owner | UI never becomes accidental second authority |

Do not assume event-driven architecture requires a new event bus. Reuse existing callbacks or buses when they preserve these semantics.

## 8. Audio and irreversible side-effect policy

- A **state reconstruction** (`setTime`, checkpoint load) is not identical to **real-time event playback**. Seeking directly to `t=25` must not replay every historical footstep, splash, or dialogue cue.
- Distinguish cue modes: `PLAYBACK_CROSSING` (fires when forward playback crosses cue), `STATEFUL_AMBIENCE` (reconstruct current ambient state), `MANUAL_TRIGGER`, and any project-defined verified mode. These are semantic labels, not required API enum names.
- On pause/seek/scene switch, cancel/reschedule only audio-owner cues belonging to affected timeline epoch; no duplicate overlapping music or SFX. Audio may start only after the browser's required user gesture, if applicable.
- The approved film voice policy remains authoritative: no automatic synthetic VO if prohibited; supplied final VO remains a separate production input.
- Capture/export sync must be validated against actual recorded frames and audio output. Do not equate a correct timeline array with audible sync.
- User-visible UI notifications, analytics, file writes, and other irreversible effects require their own replay policy; never repeat purchases, scores, or irreversible external actions during a diagnostic seek.

## 9. Lifecycle handshake and concurrency constraints

- `init/ready`: identify and establish clock owner; do not start duplicate animation drivers.
- `play/resume`: exactly one active logical progression owner per time domain; reset only documented accumulator/interpolation history, not accepted game score/state.
- `pause`: suspend logical progression and scheduled effects as declared, without losing recoverable state.
- `seek`: legal for absolute film time; for recorded game replay only when source/checkpoint reconstruction supports it; live game arbitrary rewind is `UNSUPPORTED` unless explicitly built.
- `reset`: return to declared initial conditions, including RNG and event epoch when relevant; every owner resets only its own resources/state.
- `sceneSwitch`: invalidate old epoch; cancel stale async callbacks and audio cues, release only scene-owned resources, and rebind clocks intentionally.
- `dispose`: release timers, listeners, audio nodes, render/update loops, and data **owned** by the disposing module; do not dispose shared renderer, canonical sources, or environment provider belonging to another owner.

Detailed inter-domain disposal order will be owned by the future `03_DOMAIN_LIFECYCLE_HANDSHAKE.md`. The rules above are minimum temporal semantics, not a second competing lifecycle contract.

## 10. Accuracy, performance, and tolerance policy

1. Define quantitative acceptance before testing: clock drift, state hash/checkpoint agreement, scene boundary tolerance, audio sync, step backlog, and performance where relevant. **Do not invent universal numeric tolerances** from unrelated projects or adjust thresholds after a failure.
2. Track fixed-step simulation health with bounded diagnostics (tick count, backlog/catch-up, nonfinite values, out-of-bounds, stuck state) appropriate to the actual gameplay. Do not run indefinite simulation soaks by default.
3. Use cheap data/state tests for exhaustive logical timelines when possible; use targeted Chromium for actual runtime and representative frames; use a bounded manual/end-to-end smoke test for the declared deliverable.
4. Record source and **served build identity** for browser/capture evidence; static syntax and HTTP 200 do not establish runtime, visual, audio, or story acceptance.
5. On performance-related adjustments, verify whether a change alters authoritative state or only render quality. Cosmetic adaptive quality must not change game rules or accepted motion semantics.

## 11. Acceptance gates — conditional and bounded

| Gate | Applies when | PASS evidence |
|---|---|---|
| T0 — Ownership/time mode | All applications using this contract | Source inspection identifies time modes, owners, bridges and no duplicate logical clock |
| T1 — Film seek invariance | Seekable authored film/scene | A→B→A, direct seek, reset→A, boundary timestamps reproduce declared state/tolerance |
| T2 — Fixed-step logic | Simulation used | Input/tick ordering, bounded catch-up, pause/resume, finite state, no double integration |
| T3 — Replay provenance | Replay promised | Checkpoint/record schema, versions/seeds, complete ordered log or exact blockers |
| T4 — Replay equivalence | Replay promised | Replay from checkpoint matches selected authoritative state/tolerances and detects incompatibility |
| T5 — Side-effect gating | Timed sound/events/UI effects used | No duplicates/historical cue floods across pause, seek, replay, or scene switch |
| T6 — Cross-domain sync | Camera/motion/environment/water/audio bridges changed | Actor/contact/camera/audio align at selected logical ticks/shot times with correct owner |
| T7 — Actual runtime & presentation | Production output requested | Browser paths exercised, no introduced exceptions, selected frames/interactions inspected |
| T8 — Scope/identity/regression | Every implementation patch | Tested build hash matches delivered file; affected known-good paths unchanged; scoped diff |

A documentary draft can undergo **static semantic review only**. Until executable fixture evidence exists, T1–T8 runtime gates remain `NOT_TESTED`, not PASS. Do not fabricate required gameplay, audio, or physics features in a film that does not use them.

## 12. Representative acceptance scenarios (illustrative, not auto-PASS)

1. **Film:** evaluate shot boundary and representative time `A`, seek to `B`, then back to `A`; compare character roots/poses, camera, visibility, lighting and scene state; ensure no old audio cues fire during seek.
2. **Game:** simulate same initial state and recorded accepted input sequence at fixed ticks with different render frame rates; compare authoritative state at named ticks; ensure pause prevents extra game-time progression.
3. **Replay:** serialize a short event/input stream with seed + checkpoint, recreate it under recorded runtime version, compare state at midpoint and end; a missing event or changed version must be detected as incompatible.
4. **Water impact + audio:** one confirmed contact creates exactly one disturbance and one permitted SFX in the active playback epoch; after scene switch, late callbacks do nothing.
5. **Game-to-film:** replay an authorized recorded session into frame samples at the declared FPS and verify the resulting video length plus sampled audio synchronization separately.

Each scenario is required only if its domain is in scope; passing these demonstrations does not certify all gameplay rules or cinematic quality.

## 13. Governance and conflict prevention

- Contract version labels and filenames are **not sufficient** to determine recency or authority. Inspect actual contents/hash, semantic changes, provenance, adoption status, user approval, and companion references. A silent content update at the same version requires explicit reconciliation; do not assume older/newer from name alone.
- Motion v1.1.0 remains authoritative for character action/controller semantics; Spatial v1.1.0 for contact; Film Execution and the accepted HTML Film Runtime for film time APIs and scene ownership; Gameplay contract (when adopted) for game rules.
- When a project has an existing tested temporal policy, prefer a thin bridge. Select `REUSE`, `EXTEND`, or `BUILD` with paths/symbols and evidence. Do not write a new universal scheduler to satisfy this paper alone.
- A contradictory PDF example is design evidence only. Adopt a mechanism after matching the real task and testing it, not by copying a per-game timestep, engine, or file-delivery constraint into a global contract.
- If time/authority collision remains unresolved, stop **the affected path** as `BLOCKED`; do not degrade known-good film or game behavior.

## 14. Required execution report and STOP

```text
OBJECTIVE / MODE: ABSOLUTE_TIMELINE | FIXED_STEP_SIMULATION | RECORDED_REPLAY | HYBRID
SOURCE / HASH / ACTUAL SERVED BUILD:
GOVERNING CONTRACT HASHES / ADOPTION STATUS:
TIME OWNERS / TIME UNITS / BRIDGES:
REUSE | EXTEND | BUILD: cited paths, symbols, missing capabilities
CHECKPOINT / INPUT LOG / RNG (if replay):
FILES CHANGED:
T0–T8: PASS | FAIL | PARTIAL | BLOCKED | NOT_TESTED + exact evidence
RUNTIME / VISUAL / AUDIO LIMITATIONS:
STOP: REACHED | BLOCKED
```

**STOP condition:** stop when all in-scope gates pass on the identified implementation, or the earliest precise blocker/failure is documented. Do not add a speculative scheduler, irrelevant tests, or a new engine beyond the authorized goal.

## 15. Adoption rule

This contract is **PROPOSED**. To adopt: (1) reconcile content and provenance against actual current TSA files, not names alone; (2) verify non-conflicting ownership with Contract 01 and approved Film/Motion/Spatial/HTML Runtime rules; (3) run one bounded seekable film case and one bounded fixed-step game case; (4) if recorded replay is claimed, validate a recorded stream and backward restoration; (5) report any regression by source/build hash. Until then do not claim runtime capability or an improved TSA technical score.
