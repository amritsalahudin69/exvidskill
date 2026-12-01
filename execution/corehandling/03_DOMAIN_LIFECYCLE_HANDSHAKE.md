# TSA — DOMAIN LIFECYCLE HANDSHAKE CONTRACT

**Contract ID:** `TSA-DOMAIN-LIFECYCLE-HANDSHAKE`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Scope:** HTML games, interactive simulations, standalone animations, and modular HTML films.  
**Companions:** `01_SHARED_CONTROL_EVENT_CONTRACT.md`, `02_TIME_SIMULATION_REPLAY_CONTRACT.md`, active TSA Film Execution, Character Motion, Spatial & Ground Contact, and HTML Film Runtime contracts.  
**Activation:** Only by explicit adoption or project selection. Does not supersede a proven project-specific runtime or require new framework modules.

## 0. Objective and boundaries

Define **when** domain owners become ready, update, suspend, restore, switch, and release resources, and **how** they acknowledge transitions without overwriting each other's state. A domain may be character/motion, gameplay/rules, physics, environment/surface, camera, water/weather, audio, rendering/material, UI, scene, or host. These are **responsibility boundaries**, not obligatory class names, source files, plugins, or a new application architecture.

Preserve canonical geometry, appearance, rig, material, approved story/game rules, existing scene APIs, and known-good browser behavior. Do not build a universal lifecycle engine or event bus merely to implement this contract. Inspect existing entry points and apply `REUSE / EXTEND / BUILD` to the smallest responsible boundary.

The first contract owns **command/event semantics and single-writer state**; the second owns **clock, fixed-step, seek, and replay semantics**; **this contract owns cross-domain lifecycle ordering, readiness barriers, handoff, cancellation, resource ownership, and teardown**. Do not repeat or redefine another contract's authority.

## 1. Source-first lifecycle inventory

Before changing implementation, inspect only the relevant dependency cone and record:

- Actual host entry point, main render/update loop, scene API, and global references (`window.TSA_SCENE`, `TSACharacter`, `window.SIM`, or their verified equivalents).
- Character adapters, action state, physics/gameplay controllers, environment surface provider, camera driver, audio manager, and UI subscribers actually used by the task.
- Which owner creates and destroys each `requestAnimationFrame`, browser listener, timer, promise continuation, audio node, renderer, render target, geometry, material, texture, worker, and dynamically mounted view.
- Initialization prerequisites and whether they are synchronous, asynchronous, shared, or scene-local.
- Current `play/pause/setTime/update/reset/dispose` behavior and which methods are unsupported; do **not** invent API availability from a prompt or manifest.
- Relevant source hashes, tested build identity, prior acceptance, and the exact change boundary.

If access is insufficient to identify ownership, mark the affected path `BLOCKED`, not `BUILD`.

## 2. Lifecycle states (semantic vocabulary)

| State | Meaning | Allowed behavior |
|---|---|---|
| `CREATED` | Instance created; dependencies not yet proven available | Set local initial values only |
| `INITIALIZING` | Resolving owned resources and declared dependencies | No published production-ready claim |
| `READY` | Dependencies, owned resources and required interfaces confirmed | May accept eligible actions; not necessarily playing |
| `ACTIVE` | Participating in the authoritative runtime progression | Exactly one declared update/clock path |
| `SUSPENDED` | Progression intentionally halted or context deactivated | No unapproved state advance or effects |
| `RESETTING` | Restoring a declared baseline/epoch or checkpoint | Suppress stale output; restore owners in declared order |
| `DISPOSING` | Preventing new work and releasing **owned** resources | No new production events or animation loops |
| `DISPOSED` | Instance no longer usable | Only safe no-op/rejection; no callback mutates it |
| `FAILED` | Required initialization or transition failed | Preserve evidence; prevent partially active production |

States are conceptual. Existing applications may use other names or fewer explicit flags if observable semantics remain equivalent. A film scene can be `READY` while inactive; a shared renderer can stay `ACTIVE` while a scene is `SUSPENDED`.

### 2.1 Valid transition expectations

- `CREATED → INITIALIZING → READY → ACTIVE` when each barrier passes.
- `ACTIVE ↔ SUSPENDED` for pause/resume or inactive scene; no duplicate registration on resume.
- `READY|ACTIVE|SUSPENDED → RESETTING → READY|ACTIVE|SUSPENDED` according to pre-reset run intent.
- `CREATED|INITIALIZING|READY|ACTIVE|SUSPENDED|RESETTING|FAILED → DISPOSING → DISPOSED` for owner-controlled teardown.
- Any step can enter `FAILED` when its required barrier/transition cannot complete. A failed instance must not be silently treated as `READY`.
- Reinitializing a disposed instance, if needed, creates an explicitly new instance/epoch unless the **actual** runtime safely supports another lifecycle.

## 3. Ownership matrix: what each domain may release

| Domain | Owns / may release | Must preserve without explicit ownership |
|---|---|---|
| Host/master player | Host loop, overall scene selection, epoch assignment, host-level listeners and mount points | Child canonical source data and shared dependencies still in use |
| Scene | Scene-local instances, shot staging, local animation/updater subscriptions and scene-owned effects | Host renderer, shared asset cache, imported canonical sources |
| Character/adapter | Instance-local rig controller, owned transient geometry/animation resources and its subscriptions | Scene camera, environment provider, shared motion engine used elsewhere |
| Shared motion engine | Its internal shared runtime only under its own reference/lifetime policy | Live adapters or their canonical meshes |
| Gameplay/rules | Rule state, command queue, AI decision lifecycle | Character pose, physics integration internals, camera rendering |
| Physics/integration | Owned solver state, collision subscriptions and contact results | Canonical geometry and environmental surface source |
| Environment/provider | Its authored terrain/surface data and own query resources | Character probes, scene-owned actor transforms |
| Camera | Its active target/easing state and subscriptions | Actor root transforms or game rules |
| Audio | Its scheduled cues, nodes, channels and active audio epoch | Narration/source files, shared device context owned by host |
| Rendering/material | Render targets/post passes and **owned** renderer resources | Shared textures/materials still referenced; canonical material identity |
| UI | Its DOM/input bindings, view state and listeners | Authoritative gameplay/film state; host scene lifecycle |

**Shared-resource rule:** document owner, lifetime and whether a resource is borrowed, shared/reference-counted, or exclusively owned. Never recursively dispose every mesh material/texture merely because a scene references it. A scene-local clone may be owned, but shared textures and cached canonical data may not be.

## 4. Readiness barrier and init ordering

1. Host establishes the selected mode (`ABSOLUTE_TIMELINE`, `FIXED_STEP_SIMULATION`, `RECORDED_REPLAY` or documented hybrid), ownership map, scene epoch, and available renderer/clock interface.
2. Resolve environment and canonical sources **as needed by the requested scene**. Do not require unused domains, game-only physics or unrelated assets to initialize for a film.
3. Await actual readiness for required character assets/adapters, environment provider, gameplay/physics components and render dependencies; record the dependency graph rather than relying on incidental completion order.
4. Validate required contracts: real bounds/contact profiles, surfaces where needed, supported action IDs, correct renderer/color compatibility and camera target authority.
5. Bind scene-local subscriptions, input/UI and optional audio **once per owner and epoch**. Browser audio unlocking may remain pending a permitted user gesture; it is not permission to claim active audio playback.
6. Mark scene `READY` only when **required** dependencies are satisfied. Optional features may be `DEGRADED` if the project explicitly allows them; enumerate what is missing.
7. Start progression only through the authorized host/game clock. A child character, camera, water system or audio module must not spawn an uncontrolled second loop.

A readiness promise resolving late for a superseded scene/epoch must be ignored/cancelled safely; never mount it into the newly active scene.

## 5. Update handshake and authoritative order

Use an order consistent with the actual engine, documented dependencies, and the single-writer policy. The following is a **logical dependency graph**, not a mandatory universal call sequence:

`clock or fixed tick → input/approved timeline intent → authoritative rule/state commit → motion/physics/contact resolution (with declared root owner) → committed events → scene camera/environment/effects/audio/UI projections → render`

Constraints:

- When physics determines authoritative position, a motion adapter cannot independently integrate the same root. When scene trajectory owns translation, physics/contact supplies allowed corrections or facts according to documented handoff.
- Camera and visual interpolation may update at render cadence without advancing physics/game rules a second time.
- Environment animated support/platform state must be sampled at the same logical time as its dependent contact solver; declare ordering if platforms move.
- Film `setTime(t)` reconstructs scene and actor state at **absolute** time through the current authorized path; do not create a new `requestAnimationFrame` inside it. Existing seek-safe `renderFrame(0)` patterns remain valid where verified.
- For paused simulations, rendering/resizing or inspecting UI may continue without incrementing gameplay ticks or emitting fresh gameplay-contact events.
- Apply event IDs/epochs and causal ordering from Contract 01. No event may be committed simply because a visual animation played.

## 6. Pause/resume and focus handling

- Declare whether pause is `FILM_PLAYBACK`, `GAME_SIMULATION`, `UI_ONLY`, `AUDIO_ONLY`, or coordinated host pause. They are not interchangeable.
- Host/scene issues pause once; affected owners suspend owned progression/cues without losing authoritative state. Repeated pause is safe.
- Resume continues the accepted state or recorded timeline; it must not restart an already active listener/loop, duplicate audio, reapply an earlier contact, or introduce a stale wall-clock delta spike.
- Visibility/tab-focus loss: apply an explicit policy to logical progression and audio. On resume, clamp or discard elapsed wall time only according to Contract 02; do not let an hours-long hidden-tab interval cause uncontrolled catch-up.
- A manual game pause need not freeze browser controls and rendering. Film scene pause need not destroy shared host renderer.

## 7. Reset and seeking handshake

**Reset is a coordinated state transition, not blind disposal.** Declare scope: `ACTOR_RESET`, `SCENE_RESET`, `GAME_SESSION_RESET`, `REPLAY_RESTORE`, or `HOST_RESET`.

1. Enter `RESETTING`; invalidate or suspend affected in-flight commands/effects and advance generation/epoch **when required**.
2. Stop/cancel only effects owned by the reset scope, especially scheduled audio and pending scene-local callbacks.
3. Restore authoritative state from its documented initial snapshot, film absolute timestamp or validated simulation checkpoint; restore RNG seed/event order for replay when applicable.
4. Re-derive character pose, object transforms, contact, camera, water/environment effects and UI projections from authoritative state rather than from stale interpolated frames.
5. Reconcile root ownership and placement; do not apply old and new translations together. Avoid stale camera smoothing and contact caches.
6. Restore run intent (paused/playing) through the single host loop; no duplicate updates, effects or listeners.

- **Film:** `setTime(A) → setTime(B) → setTime(A)` must reproduce the same scene state within declared tolerances, including camera and visible effects. Seeking backwards does not play historical audio cues.
- **Live game:** arbitrary `setTime` is **not** promised unless explicitly implemented. Reset restores the approved initial game state; backward replay is a separate recorded/ checkpointed operation.
- **Recorded replay:** reconstruct from accepted checkpoint + complete ordered input/event stream, verify version/seed compatibility, and suppress irreversible side effects during diagnostic reconstruction.
- **Partial reset:** actor reset cannot silently reset game score or discard shared environment; scene reset cannot invalidate host-owned renderer.

## 8. Scene switch and stale asynchronous work

Perform the following bounded handoff (specific order can differ if actual dependencies demand it, but ownership guarantees must be retained):

1. Host marks prior scene/epoch inactive, prevents new commands for it, and captures any expressly required handoff state.
2. Stop its logical progression and detach scene-local input/subscribers; cancel owned scheduled effects and invalidate pending asynchronous work.
3. Dispose scene-local actors/controls/temporary render targets **only when no longer referenced**, without destroying canonical source cache, host renderer, or shared environment still used by another scene.
4. Verify next scene's required dependencies and connect it to the existing authorized clock/render ownership.
5. Apply approved handoff state; do not let previous scene's actor transforms, camera easing, audio, weather or UI counters leak into the next scene unless specified.
6. Activate next scene once. Its first frame must not depend on a previously active scene's wall-clock delta.

**Stale callback guard:** asynchronous continuations (asset loads, promises, workers, network responses when applicable, delayed inputs) must check owning instance validity and generation/epoch before mutating state. Cancellation may be unavailable; rejecting a stale completion is still mandatory.

For modular film assembly, adjacent scene timecodes and entry/exit state must satisfy the approved Story Bible and Film Execution contract. For games, changing levels/scenes must preserve explicitly designated persistent state (e.g., score or inventory), not accidentally carry scene-local state.

## 9. Disposal, errors and failure recovery

- Disposal should be **safe when repeated** or explicitly reject duplicate calls without causing second cleanup damage. An object in `DISPOSING` cannot be reactivated via a late callback.
- Release in reverse ownership/dependency order where appropriate: stop producers/subscriptions → stop owned audio/physics jobs → release child-scene local objects → release scene-owned GPU resources → release host resources only on host teardown.
- Do not force-dispose borrowed geometries, textures, material instances, shared renderer or device context while another consumer references them.
- On failed initialization, clean up resources already acquired by the failing owner and report the original failure plus cleanup errors separately.
- Detect orphan loops, duplicated listeners/cues, advancing disposed state, dangling scene references, and asset/canonical mutation. A passing syntax check cannot establish disposal correctness.
- On WebGL context loss / external capability failure, identify which layer failed and whether a targeted retry is supported. Do not silently create a second renderer or replace source assets to hide the fault.
- In a partial failure, keep unaffected accepted production behavior running when safe; block only the affected scope and stop speculative retry cycles.

## 10. UI, camera, audio, water and material handling

The following are reusable **handshake patterns**, not a requirement for all domains to exist:

| Example | Owner interaction | Required protection |
|---|---|---|
| UI Jump button | UI emits `JUMP` intent → gameplay validates → motion/physics applies | UI does not mutate actor root directly |
| Character lands in pool | Contact owner confirms event → water sim creates disturbance → audio cue owner emits splash | One causal occurrence; no duplicate sound or ripple on replay seek |
| Cinematic camera cut | Film shot director applies shot at absolute time → camera reconstructs target/easing | No stale interpolation on direct seek or double camera driver |
| Game chase camera | Camera follows committed actor state at render cadence | Camera follows but does not change simulation actor position |
| Canonical material integration | Render owner maps documented material/color profile on instance | No destructive recolor or shared-texture disposal |
| Level switch | Host preserves persistent gameplay data, replaces scene-local content | Late loads and UI listeners from old level cannot mutate current level |

Domain-specific numeric solvers (IK, XPBD, water grid, custom shaders) stay optional and isolated. The PROMPTS PDF may inform a profile only after source-fit review; never import a project's unique rendering backend, timestep, asset restrictions or gameplay rules as a universal requirement.

## 11. Conditional acceptance gates — L0 to L9

| Gate | Scope | Evidence for PASS |
|---|---|---|
| **L0 — Ownership audit** | All applicable tasks | Actual source entry point, lifecycle owners, dependencies and shared resource lifetimes identified |
| **L1 — Init/readiness** | Initialization changes | Required assets/providers settle before use; failed or stale initialization cannot activate; no blank runtime |
| **L2 — Single progression** | All runtimes with progression | One authorized tick/scene update path; duplicate `play/resume` does not create additional loops |
| **L3 — Pause/resume** | Where supported | State does not progress while paused; resume has no duplicate listeners, ticks, cue or wall-time jump |
| **L4 — Reset/seek** | When reset or seek in scope | Film A→B→A, game reset, replay checkpoint restoration as applicable; no stale pose/contacts/camera/events |
| **L5 — Scene/level switch** | Multi-scene or multi-level work | Explicit handoff preserved; stale callbacks rejected; correct entry state without previous scene leakage |
| **L6 — Resource ownership** | Disposal or scene replacement | Owned resources released once; borrowed/shared/canonical objects survive while referenced; no orphan loop/listener/audio |
| **L7 — Error recovery** | Failure paths changed/testable | Failure state and cleanup recorded; no false READY; bounded recovery or accurate BLOCKED |
| **L8 — Visual/audio/cross-domain** | Domain bridge used | Representative frame/tick demonstrates intended actor/contact/camera/water/audio/UI response, no duplicates |
| **L9 — Identity/regression** | All patches | Source/build identity and scoped diff captured; affected known-good behaviors preserved; runtime evidence matches delivered hash |

**Conditional scope:** do not demand water, physics, audio, gameplay, backward seeking, or modular assembly gates from a project that does not use them. Do not certify an entire app from a unit fixture, static contract check, or HTTP 200 response. PASS is evidence-specific and requires executed implementation; unexecuted gates remain `NOT_TESTED`.

### 11.1 Minimal test scenarios

- **Film lifecycle:** open scene, play/pause/resume, seek A→B→A, reset, switch to next scene, dispose; verify one loop, clean camera pose, no audio echo or old scene updates.
- **Game lifecycle:** start game, simulate movement and pause with fixed ticks, resume, reset, change level, return; verify input bindings once, persistent vs scene-local data, contact and rule state.
- **Shared source:** instantiate two actors sharing canonical material/geometry, dispose one, verify the other still renders correctly.
- **Async race:** begin scene A async load, switch to B, resolve A; A cannot mount/update the B scene.
- **Water/audio:** one confirmed splash produces one disturbance and one cue; seek/reset or scene switch cannot replay it accidentally.

Run only relevant scenarios for the actual requested change, with predetermined scope and bounded time/cost.

## 12. Compatibility, document governance and adoption

1. Current user-approved project decisions, canonical source facts, accepted Story Bible and active contracts retain their respective authority. This proposal cannot silently override them.
2. **Do not rank files by filename/version label alone.** Inspect exact content, hash, semantic diff, provenance, user approvals, document adoption status, and effective dependencies. The same version may contain meaningful changes; note this and reconcile explicitly.
3. Companion 01 owns event vocabulary; companion 02 owns time/replay. This document owns lifecycle handshake. If rules overlap, use the narrower responsible contract; if a real contradiction remains, record it and stop affected adoption.
4. Existing Film Execution scene API (`duration`, `setTime`, `play`, `pause`, `update`, `reset`, `dispose`), Character Motion controller, and Spatial `surfaceProvider` may implement the required behavior through existing equivalents. Do not force an interface change or reparent canonical assets to match this document's examples.
5. `REUSE / EXTEND / BUILD` is mandatory before implementation; do not create a new host or plugin system merely because a new protocol folder exists.
6. No changes to active `buildcharacter`, `motionnadfilem`, `numberblocks`, EXVID or gameplay repo are authorized by this documentation draft.
7. Promote only generalizable, observed failures to universal lifecycle invariants. Keep episode-specific fixes (e.g., camera-smoothing lexical variable regression) as named regression cases unless they demonstrate an actual cross-domain failure class.

## 13. Required report and stop condition

```text
TASK / DOMAIN / PRODUCTION MODE:
ACTUAL SOURCE & SERVED BUILD HASH:
GOVERNING CONTRACT CONTENT HASHES / ADOPTION STATUS:
OWNERSHIP / RESOURCE LIFETIME / CLOCK OWNER:
REUSE | EXTEND | BUILD: inspected paths/symbols and decision:
SCOPED LIFECYCLE TRANSITIONS:
FILES CHANGED:
L0–L9: PASS | FAIL | PARTIAL | BLOCKED | NOT_TESTED + evidence:
BROWSER / GAME / FILM / VISUAL / AUDIO LIMITATIONS:
REGRESSIONS / ROOT CAUSE / NEXT SAFE STEP:
STOP: REACHED | BLOCKED
```

Stop when all **in-scope** acceptance gates have evidence or the first actionable blocking defect has been reported. Do not add unrelated tests, new engines, generalized refactors or continuing trial-and-error after the agreed finish line.

## 14. Proposed adoption gate

This document is a **candidate only**, not proof of runtime behavior. Before active adoption:

1. Verify document contents and hashes for contracts 01, 02 and active TSA source contracts; compare semantics, not just filenames.
2. Review ownership and overlap with Film Execution, Motion and Spatial against **actual** project APIs.
3. Execute one bounded film scene-switch/seek lifecycle case and one bounded game pause/reset/level-switch case. Add a shared-asset disposal or stale async case where actual risk warrants it.
4. Record source/test build hashes, browser observations, visible outcomes, failures, and scope-specific exceptions.
5. Approve an explicit adoption decision; only then update the registry/companion links and claim an improved technical score.
