# TSA — CAMERA INTERACTIVE & CINEMATIC HANDLING CONTRACT

**Contract ID:** `TSA-PRESENTATION-CAMERA-INTERACTIVE-CINEMATIC`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Intended path:** `TSA protocol/presentationhandling/03_CAMERA_INTERACTIVE_CINEMATIC_HANDLING.md`  
**Applies to:** HTML / Three.js / Canvas 2D games, films, interactive simulations, character previews and hybrid game-to-video capture, only to their applicable camera features.  
**Sibling candidates:** `01_UI_INTERACTION_FEEDBACK_CONTRACT.md`, `02_AUDIO_SFX_MUSIC_HANDLING_CONTRACT.md`.  
**Cross-domain companions:** Corehandling Event / Time / Lifecycle candidates; Gameplay Execution / Input-AI-Physics / Runtime Quality candidates.  
**Existing authorities preserved:** TSA Master Film Breakdown v1.0.0, Master Film Execution v2.0.0, Film Visual & Cinematic Quality Breakdown, Motion v1.1.0, Spatial/Ground Contact v1.1.0, Story Bible and named scene-specific regression contracts.  
**Activation:** Explicit approval / selection. An existing contract or camera implementation is not superseded merely by the presence of this file.

## 0. Objective and non-goals

Define a **camera control and integration handshake** for the different goals of interactive games, authored films and inspection tools. Preserve cinematic framing, player control, predictable transitions, identity/scale and real runtime safety. The camera is a presentation owner, **not** a substitute for character locomotion, physics, gameplay rules or world state.

**Non-goals:** This is not an instruction to create a universal camera engine, mandatory Three.js OrbitControls, new renderer, raycast library, camera shake, auto-zoom, scene editor or extra render loop. Reuse existing code; only extend a demonstrated capability gap.

A **film shot director** and an **interactive game camera** may share framing math, smoothing and spatial queries, but must retain distinct authority and determinism contracts. Do not turn a film into a gameplay camera or a game into a rigid shot timeline.

## 1. Evidence-first source inspection

Before implementation or modification, record only the relevant dependency cone:

1. Approved output: film, game, preview, editor or hybrid; story/game objective and intended aspect ratio.
2. Actual camera object(s), owner, update function, shot/timeline driver, UI input path, and renderer/viewport.
3. Source of subject pose, true forward/up axes, canonical bounds, character scale and actual environment coordinates.
4. Camera modes already supported; blending/smoothing behavior; control enable/disable and active listener references.
5. Environment occlusion/collision geometry and surface provider if present; do not equate decorative mesh with a collision surface.
6. Existing camera acceptance shots and known-good play/seek/reset evidence, tested URL, source hash, browser and representative viewport.
7. Audio spatial listener, world-anchored UI, subtitles and other consumers of camera transform.
8. Limitations, existing code paths, missing capabilities and `REUSE / EXTEND / BUILD` decision.

Do not infer source recency from filename or version alone. Use **actual content hash, semantic diff, provenance, adoption status and verified dependencies**. Some TSA contracts were updated without version increments.

## 2. Ownership matrix — exactly one active camera pose writer

| Concern | Authority | Allowed consumers | Forbidden overlap |
|---|---|---|---|
| Shot intent, composition and editorial timing | Approved Film Breakdown / Story Bible | Film shot director | Input camera silently overrides locked shot |
| Live follow/orbit/chase intent | Active game camera controller | Player input, gameplay state, AI target | Input adapter directly rewrites camera matrices |
| Active camera world pose and lens | **One selected camera owner per frame/mode** | Renderer, spatial audio listener, UI projection | Two active controllers concurrently writing position/target/FOV |
| Character/entity world motion | Declared scene or physics trajectory owner | Camera reads snapshot/transform | Camera moves character root to preserve framing |
| Environment queries | Environment/collision provider | Camera avoidance/framing | Camera invents navigable or collision-safe surfaces |
| UI buttons / drag / gestures | UI/input domain as commands | Camera owner authorizes camera mode/pose | UI modifies camera outside declared ownership |
| Spatial audio listener | Audio consumes host camera/scene pose | Audio mixer / positional cues | Audio moves camera to fix panning |
| Projection and rendering | Renderer/scene | Camera supplies actual view/projection | Separate unowned render loops |

**Single writer** may change when an explicit mode handoff occurs. During a transition, the authorized camera owner resolves blending and commits the final pose exactly once. An inactive camera controller may calculate a candidate pose but must not mutate the live camera.

## 3. Mode capabilities and applicability

Use existing modes or equivalent semantics, only when requested:

| Mode | Intent | Typical policy |
|---|---|---|
| `FILM_SHOT` | Authored composition and camera movement | Time-derived, seek/replay deterministic; user controls disabled during capture |
| `FOLLOW` | Keep live actor in view | Uses committed target transform, bounded lag and offset |
| `CHASE` | Show direction of travel/action | Uses actual forward/velocity, obstacle avoidance where needed |
| `ORBIT` | User inspection/exploration | Input-driven yaw/pitch/distance within declared limits |
| `FIXED` | Static world camera or locked view | No unexplained tracking or jitter |
| `TARGET_TRACK` | Follow moving subject/event | Actor/event source with explicit lost-target behavior |
| `PREVIEW_INSPECTION` | Canonical character front/side/three-quarter views | Inspector only; must not mutate canonical geometry |
| `REPLAY_CAMERA` | Recorded gameplay rendered as film | Camera policy reproducible from recorded commands or authored replay shot plan |

A game with a fixed 2D camera does **not** need world-space orbit, occlusion raycasting or cinematic film seeking. A film with no camera input does **not** need user drag controls.

## 4. Camera state and conceptual command boundary

A camera state may expose (where available):

`mode`, `cameraId`, `position`, `target`, `orientation`, `upAxis`, `fovOrOrthoScale`, `nearFar`, `focusSubjectId`, `viewport`, `transition`, `clockMode`, `generation`, `ready`.

Example commands (conceptual, not mandatory API names): `REQUEST_MODE`, `SET_TARGET`, `ORBIT_DELTA`, `ZOOM_INTENT`, `FRAME_GROUP`, `START_SHOT`, `RESET_CAMERA`, `SUSPEND_CONTROL`.

1. Input/UI sends an **intent**, not a direct authority to overwrite world/gameplay state.
2. The camera controller validates active mode and target availability, computes a candidate pose, applies declared constraints and commits one pose.
3. It emits mode/transition confirmation for UI and audio. A mere UI selection is not proof that the camera has switched successfully.
4. A denied mode change leaves active camera stable and reports a reason where useful.
5. The same command may have different semantics across film preview, gameplay and final capture; declare which control path is active.

## 5. Framing, orientation and visual readability

The film cinematic-quality contract requires actual shot purpose, camera height/angle, position/target, movement, FOV/perspective intent, subject priority and visible action. Reuse those requirements for **film**; do not impose film shot specifications on every game frame.

For relevant views, validate:

- Actual subject/group bounds **after transforms, pose and action envelopes**, not guessed object height.
- Intended output aspect ratio and projection; visible screen-space occupancy and room for gestures, jump, text and action path.
- Character face, canonical identity and numberling readability where required; camera may adapt, not deform/recolor canonical source.
- Near/far clipping, silhouette, limb visibility, terrain context, important objects, HUD and subtitle safe areas.
- Correct source-specific forward axis; **never assume one yaw offset for all character HTML assets**.
- Front/side/three-quarter viewing where contact or silhouette verification needs it; a wide shot alone does not prove grounding.
- Continuity of screen direction, subject movement and camera placement across edited film shots.

**Initial film composition guidance** from the existing cinematic contract (not hard laws): extreme wide roughly 5–15% subject height; wide 15–30%; full 30–55%; medium 45–70%; close-up 65–85%. Only adopt these when they serve the approved shot, not as an interactive game auto-zoom formula.

A game-specific framing profile should instead declare bounded viewport margins, minimum target visibility, follow offset/speed, FOV limits and permissible temporary occlusion before testing. Never choose a universal zoom number for different scales and body plans.

## 6. Interactive orbit, follow, chase and control

- Follow/chase reads the **committed world transform** (or documented predicted target), not an unrelated animated local pivot.
- Position damping, target damping and rotation smoothing have declared update semantics. Their values may depend on actual delta or fixed-step state; never use unbounded `dt` after tab suspension.
- Orbit input is normalized using actual viewport/canvas geometry, pointer/touch mapping and project control sensitivity. Maintain pitch/distance clamps when needed.
- A mode may be user-controlled, player-relative, target-relative, scripted or hybrid; mode ownership is explicit before inputs are accepted.
- On target loss/death/teleport/respawn, declare reacquire/fallback/cut policy rather than retaining a stale pointer or orbiting an invalid location.
- When orbiting small and large characters in the same preview, frame actual bounds, preserve realistic apparent proportions and avoid arbitrary canonical root rescaling.
- Camera-driven UI and positional audio consume the **final committed pose**; they do not independently calculate a second camera pose.

## 7. Occlusion, obstacles and spatial boundaries

Camera collision is **not** character/world collision. Only add camera avoidance when the actual task needs it.

- Inspect usable collision/raycast geometry; classify decorative assets separately from obstacles.
- When the intended line of sight to a tracked actor is blocked, use a declared strategy: shorten distance, slide along collision, shift framing, fade occluder when authorized, or mark unavoidable occlusion.
- Never move or teleport canonical characters/environment to make a camera shot pass.
- Avoid camera penetration of walls, terrain, props, water surface and actors when prohibited by the declared mode.
- Recover smoothly from constrained viewpoints without springing through solid geometry; preserve a valid minimum distance and near clipping.
- Film may intentionally allow temporary occlusion or rear angles to tell a story. A blanket “never behind subject” rule would contradict approved direction.
- Test start, middle, turn, tight passage, target loss, reset and representative environment transitions where relevant.

Do not claim collision-safe camera from a visual floor mesh alone. The environment provider is authoritative for relevant world queries.

## 8. Time model, transitions, seek and replay

### Film — `ABSOLUTE_TIMELINE`

- Evaluate camera pose, target, lens and transition from the requested absolute scene/shot time or a deterministic state model.
- `setTime(A) → setTime(B) → setTime(A)` must reconstruct camera A consistently within declared tolerances; previous frame history must not alter authoritative results.
- Scrubbing does not trigger a second interactive camera controller, unapproved orbit transition or audio one-shot.
- On a cut or direct seek, invalidate stale smoothing history or reconstruct it from approved timeline data; avoid large first-frame jumps.
- Camera motion must preserve authored story continuity and entry/exit frames.

### Live game — `FIXED_STEP_SIMULATION` or project-justified loop

- Camera can smooth in presentation time, but authoritative gameplay/physics time is determined by the selected Time Contract.
- Framerate variability must not double-integrate camera/character root movement. Smoothing is bounded, and pause/visibility policy is declared.
- Arbitrary backwards `setTime(t)` is **not required** of unrecorded gameplay.

### Recorded replay — `RECORDED_REPLAY`

- Reconstruct gameplay from the recording/checkpoints; derive camera pose from recorded camera controls or an **authored replay-camera script** with explicit provenance.
- Preserve same tick/shot results across repeated replay in supported runtime within declared tolerances. Do not infer camera replay fidelity merely from consistent score/state.
- Camera transitions must not create new gameplay facts or duplicate SFX/irreversible actions during capture.

## 9. Camera-specific regression learned from TSA EP04

**Observed failure class:** a camera smoothing patch halted animation by referencing delta variables outside caller scope.

- `animationTick()` had local `delta`; valid call was `renderFrame(delta)` — **not** undefined `deltaSeconds`.
- `applyTime()` lacked `delta` and `deltaSeconds`; valid seek-safe call was `renderFrame(0)` unless a new explicitly defined value is introduced.
- After modifying camera/time code, check actual lexical scope and run **browser runtime** paths `play`, `pause`, `setTime/seek`, `reset`, end-of-film. Syntax PASS does not prove undefined runtime paths are safe.
- Do **not** copy EP04 implementation variable names into unrelated projects. Transfer the invariant: **each caller supplies a defined time argument and seek-safe behavior**.
- Do not patch camera smoothing by introducing a second global animation loop or by rewriting character motion.

## 10. Lifecycle, focus, renderer and resource ownership

- Host/scene owns camera creation and render orchestration unless a verified different architecture is explicitly approved.
- Preview controls are disabled or disposed during film capture, and reenabled only when the active mode permits it.
- On scene switch, old subscriptions, input handlers, delayed transitions and async callbacks cannot update the new active camera. Use scene/epoch invalidation or an equivalent existing mechanism.
- Switching cameras does not close shared renderer/audio contexts or destroy canonical assets.
- Pause, reset and disposal affect only resources the responsible scope owns; keep global settings only when approved.
- FOV/projection updates synchronize with actual viewport and renderer resolution; don't accidentally preserve stale aspect after resizing.
- Renderer, world-anchored UI labels, picking/raycast and spatial audio listener all consume one **committed active camera snapshot** per frame (or documented synchronization boundary).
- Prevent double OrbitControls registration, wheel/touch listener duplication, repeated transitions, and detached disposed controls retaining input focus.

## 11. Diagnostic classes — patch the responsible layer

| Failure | Inspect first | Do not fix by |
|---|---|---|
| `CAMERA_OWNER_COLLISION` | Active controllers, pose writer, update order | Disabling all camera modes |
| `CAMERA_FACING_ERROR` | Actual canonical front axis and target orientation | Blind universal 180° yaw |
| `CAMERA_FRAMING_ERROR` | Actor/group bounds, FOV, aspect, viewport | Arbitrarily shrinking canonical actor |
| `CAMERA_OCCLUSION_ERROR` | Obstacle geometry, target path, avoidance | Removing environment meshes silently |
| `CAMERA_CLIP_ERROR` | Near/far, terrain intersection, lens | Moving all world assets |
| `CAMERA_TIME_DIVERGENCE` | Absolute-time evaluation, smoothing history, event ordering | Hiding seek control |
| `CAMERA_RUNTIME_SCOPE_ERROR` | Exact undefined delta caller, first exception stack | Repeated no-op shims |
| `CAMERA_LIFECYCLE_LEAK` | Transition subscriptions, controls, stale callback | Replacing entire scene engine |
| `CAMERA_AUDIO_UI_MISMATCH` | Committed pose and update ordering | Duplicating listener/camera transforms |

Use TSA flow: **Goal → Baseline → Minimal Evidence → Root Cause → Small Reversible Patch → Targeted Runtime/Visual Regression → Record → STOP**.

## 12. Acceptance gates K0–K10

Use `PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT_TESTED`, `NOT_APPLICABLE`. Declare applicable gates and any quantitative thresholds **before execution**. Every PASS must cite real evidence for the **tested build**.

| Gate | Required PASS evidence |
|---|---|
| **K0 — Source, mode and owner** | Actual camera source/owner, film/game mode, target identity, dependencies and tested file hash verified |
| **K1 — Startup and single-writer** | Correct camera active; no blank render, competing pose writer or critical exception |
| **K2 — Framing and identity** | Critical viewports/timestamps show intended actors, faces and actions within approved framing bounds |
| **K3 — Orientation and continuity** | Real forward axis, movement direction, handoff and intended cut/track continuity visibly verified |
| **K4 — Live controls** | Required orbit/follow/chase/zoom inputs work, obey constraints and do not overwrite gameplay state |
| **K5 — Occlusion and boundaries** | Required collision avoidance, target visibility and clipping pass actual scene checks |
| **K6 — Film seek / replay** | Relevant `setTime(A)→B→A`, pause/reset/replay yield reproducible camera state with no stale smoothing |
| **K7 — Camera transitions and focus** | Mode switch, target loss, reacquisition, scene entry/exit and resize behave as declared |
| **K8 — Camera + UI/audio agreement** | Picking/anchored labels and spatial listener reflect actual committed camera pose if used |
| **K9 — Runtime safety / lifecycle** | Play/seek/reset/scene switch exercise paths, listener cleanup and no undefined variables/double loops |
| **K10 — Regression and output identity** | Affected camera checks repeated, canonical source unchanged, served/tested/delivered hashes aligned |

**Gate discipline:** a screenshot proves a frame, not smooth tracking; a syntax check cannot prove browser play/seek/reset; `K6` is `NOT_APPLICABLE` for a live game with no promised replay or seek API. Missing required source/provider/approval means `BLOCKED`, not a speculative workaround. A missing predeclared numeric threshold blocks **quantitative** claims, while qualitative inspection can still be reported.

## 13. Bounded scenario matrix and performance

Select only the smallest scenarios that exercise required features:

- **Film:** establishing → action → transition → end, plus backward seek to a previously inspected shot.
- **Character preview:** front/side/three-quarter orbit, small/large bounds, reset and active control cleanup.
- **Arcade/third-person game:** start, movement, turn, obstacle, camera target loss/reacquire, pause and restart.
- **Sports:** ball/action tracking, valid hit, rapid change of direction, readable score/hud.
- **Exploration:** tight passage, wall occlusion, camera collision and recover.
- **Recorded replay:** restore checkpoint, seek/replay camera script, inspect representative poses and audio listener.

Record target hardware/browser/viewport where measuring frame pacing. Camera smoothing changes should avoid jitter, unwanted lag and unbounded `dt`; no universal 60 FPS or fixed smoothing constant is imposed across devices. Visual quality and technical stability are separate gates.

## 14. Required delivery report and adoption gate

```text
PROJECT / MODE / APPROVED BRIEF:
ACTUAL CAMERA OWNER & INSPECTED PATHS:
TESTED BUILD / URL / SOURCE HASH:
ACTIVE CONTRACT IDs, CONTENT HASHES, ADOPTION STATUS:
REUSE | EXTEND | BUILD + CONCRETE BASIS:
MODES, TARGETS, LENS, VIEWPORT, TIME MODEL:
FILM SHOT / LIVE GAME / REPLAY POLICY:
UI + SPATIAL AUDIO CONSUMERS:
DECLARED LIMITS/TOLERANCES:
TESTED SCENARIOS / BROWSER / ACTUAL FRAME EVIDENCE:
K0–K10 STATUS AND SUPPORT:
FIRST FAILURE + RESPONSIBLE LAYER:
EXACT CHANGED FILES AND OUTPUT HASH:
REMAINING LIMITATIONS / NOT_TESTED:
STOP: REACHED | BLOCKED
```

Before adopting this candidate: verify its actual content against existing TSA camera/film contracts (not file versions alone), audit the **minimum dependency cone** and run a **bounded film camera seek/reset fixture** plus one **interactive camera fixture** where applicable. Reject conflicts instead of silently overriding accepted story/character rules.

**Finish line:** relevant camera requirements pass with evidence for the tested build, or a precise blocker/failure is recorded. No full-repo rewrite, speculative camera framework, unbounded testing or existing TSA contract replacement is authorized by this draft.

**End — candidate contract only; no repository, canonical asset, accepted TSA runtime or existing contract modified.**
