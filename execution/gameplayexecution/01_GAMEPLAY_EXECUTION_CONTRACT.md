# TSA — HTML GAMEPLAY EXECUTION CONTRACT

**Contract ID:** `TSA-HTML-GAMEPLAY-EXECUTION`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Scope:** Browser-based playable HTML games and interactive real-time experiences (Canvas 2D, Three.js/WebGL, WebGPU, or an explicitly chosen implementation).  
**Companions (candidates, not automatically active):** `../corehandling/01_SHARED_CONTROL_EVENT_CONTRACT.md`, `../corehandling/02_TIME_SIMULATION_REPLAY_CONTRACT.md`, `../corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md`.  
**Preserved authorities:** Actual project requirements and accepted source; TSA canonical asset, Character Motion, Spatial/Ground Contact, asset-conversion, film and project-specific rules **when relevant**.  
**Activation:** Explicit project selection or future user-approved adoption after cross-contract and runtime validation. File presence alone does not activate this draft.

## 0. Objective, boundaries and non-goals

Translate an approved game brief into a **playable, source-faithful, verifiable HTML game**, while preserving known-good code, canonical assets, and repository architecture. A successful page load or attractive screenshot does not prove playable gameplay; a successful rules simulation does not prove correct rendering or controls.

This document owns the **game production workflow and deliverable acceptance**, not the internals of character rigging, physics solvers, water shaders, sound synthesis, camera algorithms, or UI frameworks. Specialized contracts and actual repository interfaces own those details. Do not create an ECS, new engine, event bus, physics engine, global scheduler, or all-purpose gameplay framework merely to comply with this contract.

Game execution is **not Film Execution with different buttons**. Film may have an authoritative shot timeline; live game state is driven by accepted input/AI decisions and simulation ticks. Film generation from a recorded game is a separate optional operation using an evidenced replay/capture boundary.

## 1. Required TSA working method

**Goal → approved brief → inspect current baseline and relevant dependency cone → classify REUSE/EXTEND/BUILD → declare ownership and acceptance → smallest reversible production steps → targeted logic/runtime/visual tests → record evidence → STOP.**

1. Preserve the actual repository, working tree, package/dependency decisions, canonical models, and existing gameplay rules unless the user explicitly authorizes change.
2. Do not infer missing capabilities or files from a single HTML file; inspect relevant imports, shared modules, harnesses and concrete entry points, not an unrestricted full-repo search.
3. Classify conclusions as `FACT`, `INFERENCE`, `HYPOTHESIS`, `PROPOSED`, or `UNKNOWN`. Never represent a prompt from the PROMPTS PDF as a tested feature.
4. An explicitly approved game-specific brief supersedes generic example gameplay mechanics. Never copy sport rules, controls, physics constants, UI layout, resolution or renderer choice from a different PDF game by default.
5. A user request for a standalone/offline HTML must be tested for **actual** dependency independence. A CDN importmap is not offline merely because the game is in one HTML file. Declare whether deliverable means `SINGLE_FILE_OFFLINE`, `SINGLE_FILE_NETWORKED`, or `MODULAR_WEB_APP`; do not silently substitute.
6. State project-specific resource/performance constraints before optimization; do not claim universal FPS compatibility without measuring target hardware.

## 2. Production configuration — explicit but lightweight

Record actual values (in existing project configuration or a concise task report; no mandatory new manifest):

| Field | Meaning |
|---|---|
| `projectId`, `projectRoot`, `entryPoint`, `outputPath` | Real paths and delivery target; do not invent |
| `inputAuthority` | Approved brief, existing game source, or reference material |
| `gameType` | Simulation, arcade, puzzle, sport, exploration, interactive diorama, or user-defined |
| `platformAndInput` | Desktop/mobile, keyboard, pointer, touch, gamepad if required |
| `rendererMode`, `assetPolicy` | Canvas, Three.js, WebGPU; canonical source and legal dependencies |
| `executionMode` | Live interactive, autoplay demo, scripted film, or recorded replay |
| `timeMode`, `timeOwner` | Usually fixed-step game logic; declare actual architecture |
| `rulesOwner`, `physicsOwner`, `trajectoryOwner`, `cameraOwner` | Unique authoritative state writers |
| `gameStates`, `winLossOrLoopCondition` | Core gameplay loop and termination/restart semantics |
| `requiredInteractions`, `requiredViews` | Testable player actions and presentation requirements |
| `acceptanceThresholds`, `constraints` | Measurable project-relative tolerances, performance budget, offline requirement |

Fields that do not apply may be `NOT_APPLICABLE` with reason. Do not fabricate an objective or win state for open-ended toys; a coherent continuous/playful loop is valid where authorized.

## 3. Scope and production mode selection

Choose the actual operation, not a blanket game-building pipeline:

- `NEW_GAME`: build the smallest complete playable loop satisfying the approved brief.
- `EXISTING_GAME_PATCH`: preserve known-good behavior, isolate the defect and edit the smallest affected module.
- `GAME_FEATURE_EXTENSION`: extend existing system using established interfaces; validate affected rules/controls.
- `GAME_SIMULATION_STUDY`: focus on simulation and interaction mechanics; visuals still need requested acceptance.
- `GAME_AUTOPLAY_DEMO`: AI or scripted agents demonstrate gameplay; autonomous behavior must be observable and non-stuck.
- `GAME_TO_FILM_CAPTURE`: derive video from a declared deterministic/scripted source or evidenced recorded gameplay; do not promise arbitrary live-game seeking.

Production mode is separate from visual style and renderer. Pixel-art 3D still uses real 3D geometry when specified; stylized 2D, 2.5D, and volumetric 3D must not be conflated.

## 4. Authoritative responsibilities and handshake

| Responsibility | Owner / scope | Forbidden shortcut |
|---|---|---|
| Player input | Input adapter normalizes device actions to intent | Directly mutate camera, physics and score independently |
| Game rules, score, state transitions | Gameplay/rules authority | A UI button asserts a score or win before rules validate |
| AI decisions | AI controller generates intents using observable game state | AI bypasses legal moves, teleport or physics contacts |
| Physics/collision | Declared simulation/integration authority | Multiple solvers commit the same position/impulse |
| Character animation | Canonical character adapter/shared motion semantics | Replace rig or use root-only locomotion when articulated movement required |
| Root/world trajectory | Exactly one declared writer per action | Add physics displacement on top of independently authored scene displacement |
| Terrain and walkability | Environment surface provider | Treat decorative polygons or absent sample as valid ground |
| Camera | Game camera owner for live play, film director for scripted export | Both drive camera transforms in the same frame |
| Water/weather | Domain owner reacts to committed disturbances | Ripple effect reclassifies collision or warps rules |
| Audio | Audio owner consumes committed cues, handles gesture/suspension | Duplicate sounds on tick retry, reset, or scene switch |
| Rendering/materials | Render integration owner | Modify canonical character identity to conceal renderer mismatch |
| UI | Projection and intent surface | Become a second authority for game state |

For small projects, multiple responsibilities may reside in one file, **but single-writer semantics still apply**. The shared control/event draft owns command-vs-fact distinctions; this document only requires that actual implementation respect those semantics if it is selected.

## 5. Gameplay loop and state machine

A gameplay brief must define the minimal state graph that gives a meaningful user experience. Suggested semantic stages (not mandatory enum or code structure): `BOOT/LOADING → READY → PLAYING ↔ PAUSED → ROUND_END / COMPLETE → RESTART or NEXT_ROUND`, with `FAILED/BLOCKED` when needed.

1. An intent is **requested**, validated, then committed by the rule/physics owner; a failed intent must not be announced as successful gameplay.
2. For every required mechanic, describe allowed inputs, preconditions, transition, authoritative state change, visible/audio feedback, and success/failure behavior.
3. Define collisions, out-of-bounds, death/respawn, resets, level transitions and invalid input only where they occur.
4. UI scoreboard, character action and camera are derived from the same accepted state, not independent guesses.
5. Autoplay/AI must follow the same game rules as human input unless an explicitly approved asymmetric mode exists.
6. Avoid infinite waiting on startup, transitions, serve/turn/action completion, or asynchronous loading. Define project-specific stuck-state thresholds before testing.
7. Do not introduce mandatory win/loss mechanics into an endless simulation, sandbox or visual toy that intentionally has none.

## 6. Control handling and AI integration

- Normalize `keyboard`, `pointer`, `touch`, and any requested controller into equivalent semantic intents where appropriate; preserve intentionally different platform affordances.
- Distinguish key-down, key-held, key-up, gesture begin/update/end, and focus loss when their difference affects gameplay.
- Inputs may be buffered, rejected, or queued by the **gameplay owner**, using declared ordering relative to simulation ticks; unbounded queues and accidental input repeats are defects.
- An AI's plan/prediction is **not a fact** until authoritative game state confirms the move/contact/outcome.
- AI movement must respect navigability, collisions, speed and contact; no magic success state or entity teleport to satisfy a demo.
- Accessibility and mobile usability are project requirements when requested: readable interaction affordances, appropriately sized controls, and no unintended page gestures during play.
- Detailed policies for AI planning, input latency, and physical interaction belong to candidate `02_INPUT_AI_PHYSICS_HANDLING.md`, not this workflow master.

## 7. Time, simulation, and recorded play

- Declare `FIXED_STEP_SIMULATION` for authoritative game physics/rules when required; rendering may interpolate without becoming a second simulation clock.
- Record step size, input-to-tick assignment, bounded catch-up/backlog and RNG strategy appropriate to the game. Specific rates in the PROMPTS PDF are **examples**, not universal settings.
- `pause()` freezes gameplay time and relevant simulation progression; optional UI/renderer updates may continue as defined.
- `reset()` restores declared initial state and clears owned pending events, controller state, audio and session epoch as appropriate.
- An unrecorded live game is not required to implement arbitrary `setTime(t)` or backward seeking.
- A promised replay requires reproducible initial/checkpoint state, ordered accepted inputs/events, version/seed where applicable, and a defined state comparison tolerance. The time/replay companion specifies these boundaries.
- A game-to-film export must validate duration, frames and audio against the actual produced output. Producing an MP4 is not evidence of deterministic game replay.

## 8. Canonical assets, physics, spatial and visual integrity

1. Inspect actual asset hierarchy, geometry/materials, rig controls, axes/origin/bounds, source/dependency identity and capability manifest where applicable.
2. Preserve canonical identity; adapt scale/origin/axes at a reversible integration boundary. Never silently recreate a supplied 3D character with approximate primitives, sprites or a flattened billboard.
3. Respect the active Spatial Contract for walkable surfaces, support/contact profiles and grounded movement. A screenshot of an idle actor does not prove foot contact during movement.
4. Preserve ownership of mutable physics, rigid vs soft-body and interaction state. XPBD, SDF, spring mesh, heightfield, IK and particular shaders are **optional technical choices**, not mandatory universal policies.
5. Water, materials, atmospheric FX and sound designs from the PROMPTS PDF may be reused as technical patterns only when the project's required interaction and renderer support them.
6. Rendering quality must be inspected on real frames: legible scene, correct layering, camera clearance, color pipeline, no critical clipping/transparency artifacts, no invisible UI.
7. Gameplay correctness and visual correctness are independent acceptance axes. A decorative animation cannot substitute for a game mechanic with real state/collision requirements.

## 9. Camera, UI, audio and rendering interfaces

**Camera:** establish game camera goals (player visibility, obstacle clearance, target tracking, zoom limits and transition policy). The camera reacts to accepted state; it does not relocate a player to keep the subject centered. Scripted cinematic shots may be layered only with an explicit control-mode handoff.

**UI:** show accurate current state and control feedback; user actions dispatch intent; provide loading/paused/failed/complete states only when relevant. Responsive layout is validated at actual target dimensions; no forced dashboard or permanent debug overlay in clean cinematic capture.

**Audio:** synthesize or use authorized sources as scoped by project. Browser audio activation follows user gesture requirements. Make SFX event-identified and suppress duplicates; scene exit must stop scene-owned audio. A film's user-approved VO policy is not overwritten by game audio examples.

**Rendering/materials:** select pipeline from actual style, canonical assets and target devices. Optimize quality only after correctness; adaptive DPR, bloom, tone mapping and post-processing must not alter authoritative gameplay state. Custom shaders require their own runtime compile/visual evidence.

## 10. Incremental build sequence — no premature full game

| Gate | Work item | Exit rule |
|---|---|---|
| G0 — Source/brief | Identify approved objective, real entry point, assets, output/offline mode and existing implementation | Stop on missing source authority that materially blocks implementation |
| G1 — Playable vertical slice | Implement/check one complete input → rules → state → feedback loop | No feature proliferation until playable loop works |
| G2 — Control and physics | Exercise required human/AI inputs, collisions, camera and transitions on the slice | Fix owning layer only; record precise blocker |
| G3 — Required content | Add authorized worlds, entities, levels, rules, effects and UI using proven pattern | No unapproved mechanics or source replacements |
| G4 — Logic validation | Deterministic rule/state/physics checks where feasible, including reset, finite values and non-stuck state | Test only applicable game rules and modes |
| G5 — Browser & visual | Run actual HTML, controls, gameplay, camera, audio behavior, representative screenshots and console checks | Syntax/HTTP 200 alone cannot PASS |
| G6 — Delivery acceptance | Verify output mode, packaged dependencies, actual file/build hash, user-requested experience | Stop at declared finished scope |

Do not build a separate proof prototype if the existing implementation already provides an appropriate vertical slice and the requested patch can be verified directly.

## 11. Bounded validation — gameplay acceptance gates

| Gate | Applicability | Required evidence for PASS |
|---|---|---|
| V0 — Source authority | Every task | Inspected paths/files/hashes and approved brief; scope and ownership recorded |
| V1 — Startup and dependency mode | Every deliverable | Actual browser load, asset resolution, console status; offline test if promised |
| V2 — Playable loop | Every game | Human or authorized autoplay can cause the declared meaningful transitions |
| V3 — Rules/state invariants | Stateful gameplay | Correct outcomes, no invalid score/state, nonfinite values or stuck states in bounded scenarios |
| V4 — Input and AI | Required devices/AI | Requested controls work; AI respects accepted rules and interaction constraints |
| V5 — Physics/spatial | Physics/contact in scope | Relevant collision/contact and root-motion ownership proven at selected scenarios |
| V6 — Temporal/lifecycle | Every running game | Pause/resume/reset/scene switch and related tick ordering work without duplicates/leaks |
| V7 — Camera/UI/audio | Features in scope | Actual player-visible framing, accurate UI and cue behavior verified |
| V8 — Visual/performance | Target platform in scope | Representative frames, critical effects and declared performance budget evaluated |
| V9 — Delivery/regression | Every patch/delivery | Tested build hash matches delivered build; affected previously passing behavior remains correct |

Use `PASS`, `FAIL`, `PARTIAL`, `BLOCKED`, `NOT_TESTED`; when a feature is absent by design, use `NOT_APPLICABLE` with documented reason rather than a fabricated PASS. Quantitative thresholds are declared **before** tests, not borrowed blindly from another game's FPS, contact tolerance or AI behavior.

Static documentation review does **not** establish V1–V9 runtime PASS. Distinguish user-reported prior acceptance from independently executed current tests.

## 12. Minimum scenario set by game type

Select **only relevant scenarios**; examples are not mandatory test content:

- **Arcade/exploration:** start, move/turn, obstacle, pause, reset, fail/recover, camera and touch (if requested).
- **Sports:** serve/start, scoring, legal/illegal contact, state transition, end/new match, AI/human handoff when provided.
- **Interactive diorama/toy:** primary manipulation, repeat manipulation, release, reset, bounds, alternate input, effects and visual feedback.
- **Soft-body/water simulation:** initial stability, impulse/grab, collision/contact, settling, numerical health, visual deformation/ripple and reset.
- **Autoplay:** progression through multiple cycles with bounded stuck-state criteria; validate that behavior is genuinely rule-driven if claimed.
- **Game-to-film:** record/replay provenance, sampled frames, final duration, A/V sync and clean export view.

Headless non-GL simulation tests may be used for broad invariants where the code supports it. Targeted browser tests remain necessary for actual rendering/input; avoid thousands of expensive render seeks as a substitute for cheap state verification.

## 13. Failure classification, conflict resolution and evidence

| Failure class | First responsible boundary |
|---|---|
| `INPUT_MAPPING_FAILURE` | Input adapter |
| `RULE_STATE_FAILURE` | Gameplay authority |
| `AI_DECISION_FAILURE` | AI intent/planning |
| `PHYSICS_COLLISION_FAILURE` | Physics/integration authority |
| `CHARACTER_MOTION_FAILURE` | Character adapter/shared motion boundary |
| `GROUND_CONTACT_FAILURE` | Scene/Spatial environment boundary |
| `TIME_REPLAY_FAILURE` | Time/replay ownership |
| `LIFECYCLE_RESOURCE_FAILURE` | Scene/host/domain lifecycle |
| `CAMERA_PRESENTATION_FAILURE` | Camera director |
| `AUDIO_DUPLICATION_OR_SYNC_FAILURE` | Audio cue owner |
| `CANONICAL_OR_RENDER_FIDELITY_FAILURE` | Asset/render integration |
| `OUTPUT_DEPENDENCY_FAILURE` | Packaging/build entry point |

Classify the **first real failing mechanism** with evidence; don't stack speculative fixes or hide error by changing unrelated systems.

**Governance:** filenames and version headers alone never establish recency or authority. Inspect content/hash, semantic diff, provenance, actual user approval and active references. Equal version with different content is not automatically identical; a draft does not supersede an accepted runtime contract. If an existing accepted project-specific game rule conflicts with a PDF pattern, preserve approved project rule.

**Cross-contract precedence:** explicit user/project requirements first; canonical source assets for identity; actual approved domain contracts for specialized rules; selected candidate companions only when explicitly activated; then documented implementation design. Do not silently overwrite another domain's accepted ownership. If precedence is unresolved and material, mark affected work `BLOCKED`.

## 14. Agent report and finish line

```text
OBJECTIVE / PRODUCTION MODE / EXPECTED GAMEPLAY:
SOURCE / REPO / ENTRY POINT / HASH:
GOVERNING CONTRACT IDS + HASHES + ACTIVATION:
REUSE | EXTEND | BUILD: inspected paths and symbols, reason:
OWNERS: game rules / input / AI / physics / root / camera / audio / renderer:
TIME MODE / INPUT DEVICES / OUTPUT DEPENDENCY MODE:
REQUIRED GAME STATES / KEY INTERACTIONS:
FILES CHANGED:
G0–G6: scope-specific status + evidence:
V0–V9: PASS | FAIL | PARTIAL | BLOCKED | NOT_TESTED | NOT_APPLICABLE + evidence:
ACTUAL BROWSER / VISUAL / INPUT / AUDIO RESULTS:
REMAINING DEFECTS OR LIMITATIONS:
STOP: REACHED | BLOCKED
```

Stop when the authorized playable game/feature and its **applicable** gates pass against the identified deliverable, or when a precise earliest blocker is documented. Do not expand into unrelated content, hypothetical optimizations, new shared systems or open-ended test matrices.

## 15. Proposed adoption gate

This contract remains **PROPOSED**. Before general activation:

1. Reconcile against actual current TSA repository/source and approved game/film contracts by **content hash and semantics**, not filename/version alone.
2. Cross-review the three `corehandling/` drafts to avoid duplicated ownership and incompatible lifecycle/time semantics.
3. Run one bounded **existing-game patch or small playable game** case, testing actual input/rules/physics or interaction as applicable, plus browser visual and restart.
4. Confirm a known-good film/character workflow is not accidentally redirected through gameplay rules or an unwanted game clock.
5. Record adoption decision, scope, test artifacts/hashes and any excluded capabilities before claiming production readiness or a higher TSA score.

**End of draft — no project runtime, canonical asset or existing contract is modified by authoring this document.**
