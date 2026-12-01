# TSA — INPUT, AI & PHYSICS HANDLING CONTRACT

**Contract ID:** `TSA-GAMEPLAY-INPUT-AI-PHYSICS-HANDLING`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Scope:** Playable browser games, interactive simulations, autonomous demonstrations, and game-to-film interaction capture where input, AI, game rules and/or physical world state participate.  
**Parent workflow:** `01_GAMEPLAY_EXECUTION_CONTRACT.md` (candidate).  
**Cross-domain companions:** `../corehandling/01_SHARED_CONTROL_EVENT_CONTRACT.md`, `../corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md`, `../corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md` (candidates, never activated merely by being present).  
**Preserved domain authorities:** Approved project/game rules; TSA Character Motion v1.1.0 and Spatial/Ground Contact v1.1.0 when relevant; canonical assets and actual runtime contracts.  
**Activation:** Only by explicit adoption/selection for the project. A file name or version string is not proof of authority.

## 0. Goal and exclusions

Define a **reusable handling boundary** from human/AI input to approved game action, world movement, collision/contact, feedback and reset. Prevent conflicting state writers, rule bypass, apparent hits without legitimate contact, stuck AI, repeated inputs and non-reproducible gameplay.

This contract defines **ownership, handoff, acceptance and failure behavior**, not a universal physics solver, universal sport rulebook, mandatory AI algorithm, navmesh generator, animation system, ECS, event bus or input library. A simple game can implement all responsibilities in one file as long as ownership is unambiguous.

**Never** import a project's example physics constants, keyboard mapping, tactics, collision shapes, renderer, effects, scoring or AI behavior as universal rules from the PROMPTS PDF. Reuse a **pattern** only after comparing it with the actual game brief, source implementation and target runtime.

## 1. Source-first execution and applicability

Apply TSA order: **Goal → approved brief/current baseline → small dependency-cone audit → REUSE / EXTEND / BUILD → explicit owners/thresholds → smallest reversible change → targeted logic/browser/visual check → evidence → STOP**.

Before implementation, record the actual:

1. Game/interaction objective, available platform(s) and required input devices.
2. Existing input dispatch, key bindings, touch mapping and focus/gesture behavior.
3. Authoritative game rules, game state graph, legal action predicates and result ownership.
4. Whether AI is required, its controlled actors and how it accesses observations.
5. World/trajectory authority; physics solver, collision representation, integration timestep and related existing modules.
6. Canonical character capability, motion root policy, contact profile and environment `surfaceProvider` when relevant.
7. Camera mode, UI feedback, audio effects and optional water/weather reaction ownership.
8. Existing test harness, current known-good outcome, relevant source hashes and output artifact.
9. Which sections are **NOT_APPLICABLE** for this task (e.g. no AI, no collision, purely cinematic authored sequence).

Classify changes as `REUSE`, `EXTEND`, or `BUILD` with inspected paths/symbols and concrete gap. A missing branch in one HTML file does **not** prove there is no shared functionality elsewhere. Do not scan unrelated repositories.

## 2. Single-writer ownership — hard invariant

| Domain/state | Authoritative writer | Read-only/intent participants | Forbidden overlap |
|---|---|---|---|
| Device input state | Input adapter | Human device and platform events | Raw input directly writes score or teleports actor |
| Legal actions, turns, score, win/lose | Gameplay/rules owner | Human input, AI proposals, physics facts | AI or UI invents a committed result |
| AI plan/intent | AI decision owner | Read-only accepted world snapshot | AI bypasses laws or forces own result |
| Collision response/impulse | Declared physics/integration owner | Colliders, commands, surface samples | Two solvers apply the same displacement |
| World/root trajectory | **Exactly one owner per active action** | Game rules, path planner, motion adapter | Physics AND scene AND animation each apply movement |
| Character rig/pose | Actual canonical adapter/shared motion semantics | Authorized actions, locomotion speed, contact phase | Rebuild canonical rig or substitute root-only gait |
| Ground/walkability data | Environment provider | Game physics/scene integrator | A visual floor equals an assumed `y=0` |
| Camera, audio, visual effects, UI | Respective presentation/effect owner | Committed state and events | Presentation becomes a rules/physics writer |

For platformers, physics may own the trajectory while the character adapter animates locomotion **in place**. For authored/path-driven movement, the scene may own the trajectory and physics acts as validated constraint/contact authority. A hybrid is permitted only with an explicit, non-overlapping handoff per action/state.

**Contact is not permission to transfer ownership arbitrarily.** A moving platform, rigid-body character, kinematic pawn, airborne controller and replay may each require a different declared ownership policy.

## 3. One authoritative action transaction

**Conceptual** (not an instruction to implement a new bus or specific classes):

`DEVICE / AI OBSERVATION → NORMALIZED INTENT → RULE PRECONDITIONS → ACCEPT / REJECT / QUEUE → SIMULATION/TRAJECTORY COMMIT → PHYSICS CONTACT FACTS → GAME OUTCOME COMMIT → PRESENTATION EFFECTS`

1. An intent is only a **request** (`JUMP`, `MOVE`, `SWING`, `INTERACT`, `USE`, `CAMERA_LOOK`); not evidence of completion.
2. The rules owner checks action eligibility at the relevant tick/phase; record rejection/queue reason where needed.
3. Accepted commands are applied by their declared authoritative owners; do not claim `HIT`, `COLLECTED`, `GOAL` or `LANDED` before confirmed contact/conditions.
4. A physical fact can arrive later than the originating intent. A rules transition must use the actual committed fact, not a predicted contact or animation pose.
5. After commit, effects such as audio, water ripple, camera response, particles and UI may consume event identity and state snapshot. They cannot silently change gameplay truth.
6. A command can be accepted without success; an attempted jump can be blocked by collision and a swing can miss. Game rules define the legitimate outcome.
7. Identity/ordering/epoch semantics follow the selected Shared Control & Event companion. Repeating a retry, replay tick or callback must not create duplicate non-idempotent outcomes.

Define which owner resolves ambiguity when contact and rule changes occur in the same tick (e.g., score before timeout, collision before landing). The choice is **project-specific** and must be testable.

## 4. Human input adapter

Normalize required input methods into comparable semantic intents without pretending every gesture is equivalent.

- **Discrete input:** key/button press, release, debounced tap, double-tap, one-shot action.
- **Continuous input:** held movement, steering, drag/pointer displacement, thumbstick axis, aim.
- **Lifecycle input:** focus loss/restore, pointer cancel, device disconnect, pause, scene switch.
- **Context-sensitive input:** the same key may mean `SERVE` while ready and `SWING` during a rally; mode is decided using accepted game state.

Requirements:

1. Declare map per device and active mode; preserve browser-reserved behavior unless project explicitly handles it.
2. Convert coordinates with actual viewport/canvas transform, device pixel ratio and camera when raycasts or hit tests require it; no unproven screen-to-world shortcut.
3. Track held/released states; on focus loss/scene switch, clear or revalidate stale held inputs so movement does not persist forever.
4. Handle key repeat, pointer capture/cancel, touch gesture competition and accidental double submission.
5. Queue inputs only with a bounded window and explicit expiry; validate again when executing queued actions if state may have changed.
6. Respect appropriate touch target sizes, visible control affordances and keyboard access where requested; do not automatically force on-screen controls into clean film capture.
7. Input timestamps are mapped to the **declared game tick/order** under the Time Contract; raw wall time is not simulation authority.
8. UI shows requested/accepted/rejected effects accurately; display state is derived from the authoritative game model.

## 5. AI authority and decision interface

AI controllers consume a **snapshot of observations** (own pose/state, relevant world state, legal action set, target data) and propose the same class of intent as a human controller.

- The AI may predict trajectory/ball path, plan with navmesh/A*, select action by score or policy, or run an approved scripted demonstration. **Predictions are not confirmed events.**
- An AI must never directly adjust a game score, mark an object collected, or force collision success merely because a plan expected it.
- Each AI actor uses the same accepted action preconditions, collision/world constraints, speed limits and state transitions as an equivalent human actor unless explicitly authorized asymmetry exists.
- If AI evaluates plans at lower frequency than simulation, its last legal intent is held/expired by an explicit policy; outdated plans must not commit after relevant state has changed.
- When multiple AI agents compete for one target, define assignment/hysteresis or equivalent arbitration to avoid rapid switching and duplicate ownership.
- Avoid perpetual think loops, impossible goals and unbounded search. Declare a bounded search budget, fallback and stuck-state criterion relevant to the game.
- AI observation must be derived from committed state. A visual animation or UI label is not reliable simulation truth.
- Non-deterministic AI is permitted for live game modes; **promised replay fidelity** requires compatible seeds/recorded decisions or events as specified in the Time Contract.
- Do not create AI when simple scripted motion already satisfies the approved interactive toy or film requirement.

## 6. Physics, movement and collision handoff

### 6.1 Model selection

Use actual project needs: raycast/overlap, authored collision meshes, heightfields, simple kinematic controller, rigid-body solver, fixed-step ball mechanics, soft-body XPBD, shallow-water surface solver, or no physics where deliberately nonphysical.

The choice must be supported by the game brief and actual renderer/runtime. **Real volumetric geometry is not automatically a collision collider**, and an SDF/soft-body source is not proof of contact behavior.

### 6.2 Integration invariants

1. Declare units, up/forward axes, scale evidence, timestep, collision layers/masks and owner before solving.
2. Use stable `dt` for simulation when time progression requires it; presentation frame rate must not independently advance physics.
3. Define collision shape/body representation, broad-phase and narrow-phase responsibility as needed. No collision acceptance from decorative geometry alone.
4. Surface provider is authoritative for walkable height/normal/support; `null` and `walkable:false` cannot become imaginary ground.
5. Define intended response for solid contact, trigger zones, one-way surfaces, moving platforms, water entry, boundaries and out-of-world conditions **only when present in the brief**.
6. Avoid tunnelling for fast/small objects using a project-appropriate method (e.g. bounded substeps or continuous collision detection), not one global default.
7. Contacts must be consistent across gameplay rules, movement permissions, animation support phases and sound/FX. Distinguish `TOUCH`, `TRIGGER`, `SOLID_COLLISION`, `HIT`, `LANDING` and `WATER_IMPACT` when their meanings differ.
8. Clamp or reject nonfinite positions/velocities/forces and document failure; do not silently teleport/resize/disable colliders to hide a bug.
9. Support/penetration/drift tolerances must be **declared before testing**, in project world units and normalized units when relevant. Do not invent universal physical millimetres.
10. Reset must restore physics state, active contacts and accumulated forces consistently; remove duplicate impulses/contacts after rewind or session restart.

### 6.3 Character locomotion handshake

- Motion adapter generates body-plan-appropriate pose/propulsion, not merely root translation.
- The **single trajectory owner** controls world displacement; the locomotion pose is driven by committed velocity/phase where appropriate.
- Planted/swing/airborne/contact metadata are supplied by the character; terrain/support samples by environment; scene/physics reconcile them according to existing Spatial Contract.
- A run cycle must reflect actual movement; stationary root + run animation is acceptable only when intentionally declared `IN_PLACE` (e.g., film thinking hold).
- Distinguish `JUMP_REQUESTED`, `JUMP_STARTED`, `AIRBORNE`, `LANDED`, `RECOVERED`; visually playing a landing clip does not prove a legal physical landing.
- No animation-to-physics or physics-to-animation override without an explicit controlled handoff.

## 7. Specialized domain examples — conditional, not universal

| Example from PDF family | Useful pattern | **Not** imported as universal rule |
|---|---|---|
| Pixel Padel / tennis / volleyball | Shared ball predictor & solver, action contact windows, AI legal-position planning | Sport scoring, restitution constants, particular 1/60 or 1/120 timestep |
| Tide Atlas / White Pass | Game-relative camera and movement input, interactive scene/object handoff | Flight speed, camera distance or fixed keys |
| Octopus / Whale / Jelly Dice | Fixed-step deformation, local grabbing, constraint damping, numeric stability | XPBD for all characters, fixed particle counts |
| Bloom Pool / Mangrove | Disturbance/contact event → water state update → render/audio projection | All projects require water grid, refraction or shader effects |
| Nautilus / Architeuthis | Deterministic authored action and camera timeline | Live gameplay must offer arbitrary `setTime(t)` |

An `IMPACT` event may be consumed by water and audio. Its collision authority remains physics; a visible splash must not certify physical hit. A `SCORE_CHANGED` UI animation must follow a committed rules change, not cause it.

## 8. Gameplay time and replay boundary

Use `FIXED_STEP_SIMULATION` for live simulation when required; do not couple game rules to uncontrolled `requestAnimationFrame` deltas. A pure authored interactive sequence may use another justified timing mode.

- Inputs/AI decisions are accepted for declared ticks and deterministic tie-break order where replay is promised.
- Render interpolation uses snapshots/alpha and does not commit new game positions.
- Pause freezes relevant logical progression while permitting UI/render updates as declared.
- Reset clears tick, input queues, AI plans, contact caches and owned event epoch consistently.
- Replay reconstruction requires source version/hash, initial state/checkpoint, RNG seed/AI event provenance, input or authoritative command log, tick ordering and compatible numerical mode.
- Arbitrary backward seek is **not required** for live unrecorded games; film/recorded replay seeking follows the separate Time Contract.
- Frame capture must not re-trigger UI purchases, score increments, sounds or other irreversible actions.

## 9. Failure classification and debugging boundary

| Class | Check first | Never treat as the fix |
|---|---|---|
| `INPUT_MAPPING_ERROR` | Device event → normalized intent, focus/held state | Change physics |
| `RULE_AUTHORITY_ERROR` | Accepted action, legal conditions, resulting state | Edit camera/UI to hide score |
| `AI_PLAN_ERROR` | Observations, legality, reachability, stale plan | Teleport AI to target |
| `ROOT_OWNER_COLLISION` | All transforms applied to same root/action | Disable grounded animation |
| `PHYSICS_CONTACT_ERROR` | Collider, timestep, sample, collision response | Animate a fake impact |
| `SURFACE_PROVIDER_ERROR` | World-space sample, walkability, support probe | Assume ground y=0 |
| `CHARACTER_POSE_ERROR` | Canonical rig/adapter, cadence, contact phase | Replace canonical asset |
| `REPLAY_DIVERGENCE` | Seed, tick/order, checkpoint, runtime version | Ignore failed frames |
| `PRESENTATION_PROJECTION_ERROR` | Camera, UI, audio/FX consuming actual state | Rewrite game rules |

Find the **first unique reproducible failure** in the narrowest relevant source path, assign an owner, patch once, run the affected regression and STOP. Incomplete source access means `BLOCKED`, not permission to guess.

## 10. Minimum bounded validation gates

Select **applicable** gates before implementation; `NOT_APPLICABLE` needs a reason. All `PASS` require executed evidence, not just a declaration.

| Gate | Verification for PASS |
|---|---|
| **H0 — Source and owners** | Actual entry/source inspected; input/rules/AI/physics/trajectory/contact responsibilities and required thresholds identified |
| **H1 — Input mapping** | Required keyboard/pointer/touch/etc controls produce expected intents; held/release/focus-loss/duplicate behavior verified where applicable |
| **H2 — Legal action commit** | Valid/invalid inputs result in correct accept/reject/queue; outcome changes only on accepted authoritative facts |
| **H3 — AI conformance** | Required AI follows legal moves, bounded search and non-stuck conditions; stale plans cannot commit |
| **H4 — Physics/contact** | Required collision, boundaries, terrain, moving support/impacts verified against declared criteria; no false contact |
| **H5 — Motion/trajectory handshake** | One root owner, articulated action where required, propulsion speed contact and presentation agree |
| **H6 — Event/effect reconciliation** | One gameplay fact triggers expected UI/audio/water/camera reaction without duplicate side effects or state inversion |
| **H7 — Time/restart/replay** | Tick ordering, pause/reset and optional recorded replay consistent; no state or input leakage |
| **H8 — Browser/visual/device** | Actual runtime confirms input, contact, legible feedback/camera and console behavior on required viewport/device |
| **H9 — Regression and delivered identity** | Targeted changed-dependency tests pass, source/delivered hash match, accepted behavior unchanged |

No automatic requirement to run a full sports-season simulation, thousands of GPU seeks, broad device matrices or general physics fuzzing. Use cheap logic tests first; use browser/visual checks for claims that require real rendering.

### 10.1 Representative scenario selection

- **Player-controlled character:** move, release/focus-loss, blocked path, valid jump/land, pause/reset; camera and contact evidence where required.
- **Sports:** one legal and one illegal hit/serve/contact, scoring transition, AI reaction and round restart.
- **Exploration:** navigation, terrain boundary, object interaction, camera following and collision.
- **Soft body:** grab/release, impact, settling, no NaNs, reset, visually plausible deformation.
- **Water:** physically valid disturbance, visible surface effect, event duplication guard.
- **Autoplay:** bounded progression, goal selection and recovery from blocked action.
- **Game-to-video:** deterministic replay provenance, sampled visual states, no duplicate irreversible effects.

Pick the smallest cases that exercise actual changes. Add broader tests only when a concrete observed failure warrants them.

## 11. Acceptance evidence and reporting

Use statuses `PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT_TESTED`, and `NOT_APPLICABLE` with scope and artifact identity.

```text
OBJECTIVE / GAME MODE:
SOURCE / ENTRY / SOURCE HASH:
GOVERNING CONTRACTS + CONTENT HASH / ADOPTION STATUS:
REUSE | EXTEND | BUILD + EXACT INSPECTED PATHS:
INPUT MODES / REQUIRED CONTROLS:
OWNERS (rules / AI / physics / root / surface / motion / camera / effects):
TIME MODE / SIMULATION STEP / REPLAY POLICY:
LEGAL ACTION & CONTACT CONDITIONS:
TOLERANCES / STUCK STATE LIMITS (predeclared):
TESTED SCENARIOS + BROWSER/DEVICE:
H0–H9 (PASS | FAIL | PARTIAL | BLOCKED | NOT_TESTED | NOT_APPLICABLE):
FIRST ERROR / RESPONSIBLE LAYER:
FILES CHANGED / OUTPUT HASH:
REGRESSION STATUS:
STOP: REACHED | BLOCKED
```

Acceptance is **scope-specific**. Logic PASS ≠ browser control PASS ≠ physics contact PASS ≠ visual PASS ≠ final game acceptance. Do not claim a solver or AI feature works merely because it is described by this contract.

## 12. Conflict precedence, revision trace and adoption

1. Highest authority: current explicit user approval and actual accepted project brief/rules; canonical geometry/identity remains authoritative for that asset.
2. Specialized approved Character Motion and Spatial/Ground contracts govern their subject. This candidate describes the gameplay **handoff** and cannot replace those rules.
3. Three `corehandling/` candidates define event/time/lifecycle semantics **if separately selected/adopted**; no implied mandatory new shared engine or runtime APIs.
4. `01_GAMEPLAY_EXECUTION_CONTRACT.md` governs overall game-production workflow when selected; this contract governs only **input/AI/physics handling**.
5. A PDF prompt example is a technical reference, not precedence over approved project code/behavior.
6. **Do not infer contract recency solely from file name or version header.** Compare actual content hashes, semantic differences, provenance, user approval, and dependency references. A changed file with unchanged version is still a distinct content revision requiring reconciliation.
7. An equivalent existing implementation is reused; only missing capability is extended or built. A conceptual interface is not permission to insert dead methods or rewrite the project.

**Adoption gate:** cross-review against actual source and selected active TSA contracts; validate one bounded input→rule→physics→motion→effect chain on an existing game/fixture; test required devices and restart; confirm film-only production does not acquire unwanted live-game constraints. Document results, hashes and explicit adoption decision.

**End of candidate draft. No repo, canonical asset, existing production contract or runtime is modified by this document.**
