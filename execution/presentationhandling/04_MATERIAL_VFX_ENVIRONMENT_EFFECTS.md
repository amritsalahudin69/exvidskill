# TSA — MATERIAL, VFX & ENVIRONMENT EFFECTS HANDLING CONTRACT

**Contract ID:** `TSA-PRESENTATION-MATERIAL-VFX-ENVIRONMENT-EFFECTS`  
**Draft revision:** `0.1.0-candidate`  
**Status:** `PROPOSED / NOT ADOPTED`  
**Intended path:** `TSA protocol/presentationhandling/04_MATERIAL_VFX_ENVIRONMENT_EFFECTS.md`  
**Scope:** HTML film, interactive HTML games, Three.js/WebGL/WebGPU/Canvas scenes, character previews, and controlled game-to-video capture; only visual domains requested by the approved brief.  
**Sibling drafts:** `01_UI_INTERACTION_FEEDBACK_CONTRACT.md`; `02_AUDIO_SFX_MUSIC_HANDLING_CONTRACT.md`; `03_CAMERA_INTERACTIVE_CINEMATIC_HANDLING.md`.  
**Companion drafts:** `../corehandling/{01_SHARED_CONTROL_EVENT_CONTRACT,02_TIME_SIMULATION_REPLAY_CONTRACT,03_DOMAIN_LIFECYCLE_HANDSHAKE}.md`, relevant `../gameplay/` execution and quality contracts.  
**Existing domain authority:** Canonical character/material source, TSA Native Three.js asset contract where applicable, Spatial & Ground Contact Contract v1.1.0, Character Motion Contract v1.1.0, Film Visual & Cinematic Quality Breakdown, Film Execution, NB material/color regression and environment-profile knowledge when explicitly applicable.  
**Adoption:** Does **not** activate automatically through its filename, location or version.

## 0. PURPOSE AND NON-GOALS

Define the **presentation/render boundary** for materials, lighting, shaders, particles, postprocessing and visual environmental responses. Support reusable fidelity across gameplay and film without confusing **physical world simulation** with its **visible projection**.

**Hard principles:**

1. Canonical character or imported asset appearance is sourced from its **actual geometry/material/texture data**; a lookalike, arbitrary recolor, or simplified stand-in is not an authorized fix.
2. Exactly one declared owner changes any runtime material state, renderer/global color pipeline, visual-effect instance or environment simulation state at a given boundary.
3. A VFX trigger is a confirmed domain event or approved authored timeline cue. The effect is **not** itself proof of a collision, score, landing, water depth or other physical fact.
4. Preserve the established render baseline. Shader quality, water simulation, postprocessing and particles are *conditional capabilities*, never prerequisites for all games or films.
5. A running WebGL/WebGPU scene or syntax PASS is **not** visual-fidelity, compositing, performance or cinematic PASS.
6. If a technique from the reference PROMPTS PDF contradicts existing project/source/contract behavior, it remains a **case-specific option**, not a universal replacement.
7. Reuse existing Three.js/rendering/FX code; choose `REUSE`, `EXTEND`, `BUILD` from observed source gaps. Do not add new frameworks or render loops by assumption.

**Non-goals:** no compulsory PBR for low-poly/2D/cartoon projects; no universal water solver, particle engine, SDF renderer, XPBD library, material editor, ECS, global render graph or postprocessing chain. This document does **not** define physics/gameplay truth or supersede asset-conversion contracts.

## 1. SOURCE-FIRST AUDIT / INPUT MANIFEST

Follow **Goal → baseline → minimal dependency cone → evidence → diagnosis → smallest reversible patch → targeted runtime/visual validation → recorded learning → STOP**.

Inspect, as applicable:

- Approved art direction: film/game/preview target, output resolution/aspect, performance target, authorized environment and reference material.
- Canonical asset source and **actual** mesh/material/texture/UV/vertex-color hierarchy, shader type, material classes, transparency, normal/occlusion maps and source hash.
- Existing Three.js/renderer versions, render context/realm, renderer owner, `outputColorSpace`, tone mapping, exposure, shadow pipeline, antialiasing, pixel ratio, rendering/compositing stages and active light layers.
- Existing shader/material constructors, clone/transfer adapters, render effects, environment state providers and asset-owned vs scene-owned resources.
- Actual surface, physics/contact and water interface where effects are connected to physical interactions; distinguish visuals from collision/support geometry.
- Clock/timestep mode, event identity, scene/session epoch, authored timeline effect cue and reset/seek semantics.
- Current browser/target GPU, relevant performance evidence, screenshots of neutral canonical source and integrated scene under controlled lighting.
- Existing tests/harnesses and actual served file/hash. Version headers alone do not prove freshness: examine content hash, semantic changes, provenance and approval, including edits made without version bumps.

Record exact paths/symbols and `REUSE`, `EXTEND`, or `BUILD` decision with the smallest missing capability. Incomplete access → `BLOCKED`, not speculative refactoring.

## 2. OWNERSHIP MATRIX — ONE AUTHORITY PER STATE

| Concern | Authoritative owner | Visual effects may | Must not |
|---|---|---|---|
| Canonical intrinsic geometry/materials/textures | Canonical asset/source and authorized asset adapter | Render/transfer without intrinsic identity loss | Recolor, replace mesh, flatten texture, rewrite source to conceal integration error |
| Renderer/color pipeline | Host scene/render integration | Query/apply approved settings and composite | Secretly initialize competing renderers or override global exposure per asset |
| Scene light/atmosphere state | Environment/scene lighting owner | Animate approved lighting/fog state | Inject duplicate lights per character without declared policy |
| Physical water/soft-body/fluid/world state | Environment physics/simulation owner | Read simulation snapshots/surface displacement | Let visual ripples change collider/ground truth without explicit handoff |
| Contact, hit, score, movement | Physics/game rules and declared world trajectory owner | Respond to confirmed events | Treat particle, bloom or splash as authoritative contact |
| Effect playback/emitter lifecycle | Scene/effects owner | Create, update and dispose its owned FX | Dispose shared textures/materials/renderer or leave orphaned loops |
| Camera and shot framing | Film shot director / game camera controller | Read current camera and output safe visual presentation | Move camera or character root as a material/VFX shortcut |
| Sound | Audio owner | Send/consume approved matching cue identity | Spawn second audio player from arbitrary particle callback |
| UI | UI presentation owner | Render event feedback and labels | Count FX activation as game score |

**Boundary exception:** A specialized simulation may directly render its own surface mesh and shader. It must still declare separate authority for *simulation state* and *presentation parameters*, even when implemented in one module. Architectural separation does not require separate files.

## 3. CANONICAL MATERIAL FIDELITY AND ENVIRONMENT PROFILES

1. Preserve intrinsic material values, texture pixels/UV mapping, material type, vertex colors, alpha handling, face/numbering, accessory colors and geometry silhouette according to the actual source.
2. Distinguish **INTRINSIC FIDELITY** (same material identity under equivalent reference conditions) from **ENVIRONMENT APPEARANCE** (legitimate lighting-dependent pixels). Daylight, sunset, fog and colored lights may alter rendered RGB without violating source fidelity.
3. Audit `colorSpace`, texture transfer/cloning, alpha blending, tone mapping, exposure, light layers and shader/renderer compatibility **before** attributing a color mismatch to source materials.
4. For cross-realm or cross-version Three.js objects, validate transferred `material`, `map`, `CanvasTexture`, geometry and renderer callbacks **after final clone/transfer**, including the specific `onBeforeShadow` failure boundary when applicable. Do not accumulate arbitrary no-op compatibility shims.
5. Declare a small environment profile **in an existing configuration where possible**: environment ID/hash; renderer and Three.js versions; output color space/tone/exposure; light policy and layer mapping; atmosphere; known material classes; neutral and integrated comparison evidence.
6. Reuse a previous neutral and scene compatibility result only when adapter implementation/content, environment profile, relevant material class, browser/renderer and dependency identity are unchanged. A new environment or material class requires targeted onboarding, not all-cast retesting.
7. If compatibility cannot be established, report `INTRINSIC_FIDELITY_NOT_VERIFIED` or `ENVIRONMENT_PRESENTATION_NOT_VERIFIED` separately. Never force identical screenshots across different lighting conditions.

**Model fidelity rule:** A native Three.js conversion cannot be declared faithful merely because a GLB viewer renders the original asset. Follow the appropriate source/native conversion contract and its native-runtime independence gates if that task is in scope.

## 4. MATERIALS, SHADERS AND VISUAL STYLE

- Visual style is selected by the approved project/Story Bible/brief. Material choice must follow that style and the supplied canonical source; PBR is suitable for specified realistic 3D but not mandatory for cutout/voxel/toon looks.
- Declare any custom shader's required uniforms, time source, spatial reference, texture and light dependencies, fallbacks, transparency/render-order assumptions and disposal ownership.
- Test approximate derivative/browser support for WebGL/WebGPU features actually used; provide a user-approved fallback or a precise `BLOCKED` when unavailable, **not** an unnoticed downgrade from the requested fidelity.
- For procedural visual assets, use seeded randomness or absolute-time evaluation when deterministic film seek/replay is required. Mutable accumulation can remain for live game FX under the declared simulation/replay policy.
- Avoid excessive bloom, fog, depth-of-field, glow, refractive distortion and particles obscuring facial features, numerals, intended actions or interactive targets.
- No automatic normal-map, AO, shadow or high-cost shader multiplication merely for visual complexity. Measure benefit and target-hardware cost when significant.

## 5. FX EVENT HANDSHAKE — SOURCE FACT → VISIBLE RESPONSE

Conceptual chain:

`INPUT / SCRIPT → ACCEPTED ACTION → WORLD/CONTACT FACT OR APPROVED SHOT CUE → EFFECT REQUEST → FX INSTANCE → PRESENTATION FRAME → CLEANUP`

1. A command may be accepted but not succeed; e.g. a swing without contact produces no confirmed `HIT` event.
2. Confirmed `WATER_IMPACT`, `LANDING`, `HIT`, `COLLECTED`, `WEATHER_CHANGED` or approved film cue carries event identity, authoritative timestamp/tick, scene/session epoch and required position/normal/intensity when grounded.
3. FX consumer maps that event to a declared visual cue, respecting local policy (one-shot, loop, continuous, delayed, pooled, throttled). A duplicate delivery of the same occurrence cannot produce repeated non-idempotent effects.
4. The effect system owns visible instances and their parameters, not gameplay truth, original environment physics or character root translation.
5. A scene switch/reset invalidates prior epoch callbacks. Effects cannot appear late in a new scene because an old texture/shader/load completed asynchronously.
6. Visible effect lifetime, fade, cleanup and state reconstruction are explicit; audio and camera may respond to the same event through their own owners.
7. An original authored effect can be a standalone visual (e.g. ambient mist) without physics fact; label it **PRESENTATION_CUE**, not verified collision.

## 6. WATER AND ENVIRONMENT EFFECTS — HARD SEPARATION

Water has at least three possible levels; choose from approved need rather than forcing the strongest level:

| Level | Source of truth | Typical implementation | Acceptance claim |
|---|---|---|---|
| `VISUAL_ONLY` | Shot/effect owner | Shader wave, ripple decal, fake surface distortion | Appearance only; **not** water dynamics or buoyancy |
| `INTERACTIVE_SURFACE` | Explicit surface/simulation owner | Heightfield/wave solver, disturbance field, contact-driven ripple | Bounded propagation and reset/timing behavior for surface state |
| `PHYSICAL_FLUID` | Physics/simulation owner | Particle/fluid/volume/surface dynamics as genuinely implemented | Physical behavior only for properties and tolerances actually tested |

**Required boundary for any level:**

- The ground/surface provider remains authoritative for valid support, walkability, exclusions and world-space contact. A rendered water plane is not a walkable floor.
- For physical coupling, the physics owner defines *when* an object enters water and what force/buoyancy/drag applies, if any. FX receives an impact fact; it cannot add hidden impulses unless explicitly acting through the approved physics interface.
- A water simulation may use fixed-step updates while the material shader uses continuous presentation time. Seeking/replay needs checkpoint/log/absolute-time reconstruction according to the Time Contract.
- Changing the water mesh visually does not automatically update collision/support geometry. If coupling is required, define exactly which simulation surface values feed the collision or buoyancy solver and in what order.
- No hard-coded global wave amplitude, gravity, water grid resolution, color or solver family across projects. PDF examples (e.g. Bloom Pool, Koi Jelly, Mangrove) are implementation references, not mandated constants.
- On reset/seek, no stale ripples, old splash emitter, duplicated impact callback, NaN field value or ghost collision. If exact replay fidelity is promised, declare seed/step/order/precision bounds.
- Surface appearance may be visually tested even if physics is unavailable, but the physics gate must remain `NOT_TESTED`/`NOT_APPLICABLE`/`BLOCKED` as appropriate; do not promote a nice render into verified fluid behavior.

Other environment effects (rain, snow, wind visualizations, leaves, dust, clouds, fire, smoke) follow the same rule: visual projection is not automatically physical wind/heat/collision data.

## 7. PARTICLES, SECONDARY FX, TRANSPARENCY AND COMPOSITING

- Declare emitter ownership, maximum lifetime/active instances, pooling only when beneficial, event attachment point, local/world coordinates, depth ordering and intentional contact behavior.
- For particle spawn based on hit/contact, use confirmed event coordinates in declared world units; do not guess contact from camera projection.
- Handle alpha sorting/transparency, depth-write, premultiplication and overlapping effects where they affect intended appearance. Test at actual production camera/viewport.
- Postprocessing order and renderer owner are explicit. An extra bloom/outline pass must not silently erase canonical color identity or UI clarity.
- Prefer bounded reuse of effect systems and targeted performance sampling. Never optimize by destructively simplifying canonical assets or silently mutating scene physics.
- A rendered effect's fade and visibility must remain reproducible for timeline-seek film when promised. For live gameplay, stable runtime and event correctness are sufficient absent replay requirement.

## 8. CLOCK, REPLAY AND LIFECYCLE

- `ABSOLUTE_TIMELINE`: effect appearance at `setTime(t)` must be reproducible when the film requires deterministic seek. Seek is a **state reconstruction**, not retroactive repeated event playback.
- `FIXED_STEP_SIMULATION`: physics/water state evolves using its own authoritative simulation tick. The render loop samples/interpolates; it must not integrate physics again.
- `RECORDED_REPLAY`: reconstruct simulation and effect state from approved checkpoint/input/event seed and timing provenance. Replay presentation effects must not commit score/contact again.
- Pause policy distinguishes frozen simulation, render-only animation and UI preview effects; declare which is permitted. Do not let shader wall time continue when the film/game is logically paused unless intentionally allowed.
- On scene switch, mark old generation inactive, stop/expire owned effect instances and callbacks, then activate the target scene. Never dispose shared renderer, canonical textures or environment-owned resources from a single departing FX emitter.
- `reset()` restores owned state and clears stale buffers/impulses/particles. `dispose()` releases **owned** GPU buffers/material clones/texture clones/listeners/worker or timer handles when applicable; preserve host-shared resources.
- Avoid duplicate `requestAnimationFrame` loops and side-effectful `setTime()` callbacks. Browser play/pause/seek/reset smoke remains required after camera/material timing patches.

## 9. RENDERING AND PERFORMANCE PROFILES

Declare project-specific, evidence-based visual targets before quantitative performance acceptance:

- Target browser/device/GPU, intended canvas output resolution/aspect, pixel ratio and supported renderer API.
- Visual requirements: fidelity against canonical/reference, readable characters/interactive targets, lighting continuity, transparent effect quality, intended shadow behavior.
- Performance metrics appropriate to actual task: median/p95 frame time, long frames, effect instance count, texture/memory footprint and cold-start/loading where measurable.
- Optional scene quality levels for noncanonical effects (particle density, wave grid, shadow resolution, postprocessing strength) only if the approved brief permits adjustment.
- Prefer measuring isolated effects and the integrated shot/level. A shader microbenchmark alone is not proof of production FPS.
- No universal FPS, GPU or memory threshold invented across office MX150, home GTX1650, mobile devices or unknown targets; declare targets for the named runtime and report results.

## 10. BOUNDED ACCEPTANCE GATES V0–V11

`PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT_TESTED`, `NOT_APPLICABLE` must match **actual evidence**. Determine applicability and thresholds before testing.

| Gate | PASS evidence (when applicable) |
|---|---|
| **V0 — Source & authority** | Inspected canonical assets, approved style, active renderer/source versions, target output, actual dependencies and source hashes |
| **V1 — Canonical material** | Neutral source-versus-integrated inspection confirms geometry/material/texture identity without unexplained intrinsic changes |
| **V2 — Environment profile** | Renderer/color-space/tone/exposure/light-layers declared, scene appearance and readable subject checked under actual environment |
| **V3 — Rendering compatibility** | Supported shader/material/texture/clone/transparency paths run on target browser with no material hook or runtime exception |
| **V4 — Event & ownership** | Confirmed event triggers correct FX once per logical occurrence; effects never commit physics/score/trajectory |
| **V5 — Water/physical interface** | Only applicable water/simulation mode tested; visual-only does not claim physical validity; required contact/support coupling verified |
| **V6 — FX lifecycle** | Reset, pause, scene switch, dispose remove owned stale effects with no duplicate loops/resource leakage |
| **V7 — Seek/replay** | Required film/replay state matches declared absolute time/tick; backward seek does not accumulate particles/ripples or commit events |
| **V8 — Cinematic/interactive readability** | Real output frames show required action, face/numeral/targets/UI without unintended occlusion, overglow or clipping |
| **V9 — Visual quality** | Material response, lighting, shadows, water/particles/transparent passes inspected against approved art brief at representative moments |
| **V10 — Performance** | Named target device/browser measured against **predeclared** budget; no unsupported hardware claims |
| **V11 — Regression & delivery identity** | Affected-path tests and screenshots match actual served/delivered file hash; prior accepted behavior preserved |

**Hard gate:** Do not claim visual production readiness if required canonical fidelity, runtime, visual readability or crucial effect-event correctness is unverified/failed. A missing numeric tolerance blocks only the related quantitative claim, not unrelated qualitative review.

### Minimal representative tests

- **Canonical character + environment:** compare standalone/reference-neutral and integrated 3/4 shots, check face/number, texture color spaces, fog/light layers and shadow compatibility.
- **Game impact:** one valid collision + one invalid/no-contact attempt; effect and SFX from validated event only; no repeated score or ripple after reset.
- **Water:** one disturbance, surface propagation/settling where simulated, time-step reset and visual appearance; clear distinction between cosmetic and physical modes.
- **Film shot:** opening/action/camera midpoint/transition/outro sample frames plus backward seek; compare same-timestamp visual state.
- **Device performance:** one constrained representative action/effect burst and one sustained scene at actual named target resolution/hardware.

Run only cases required for the requested job and changed dependency cone. Do not rerun full motion-engine tests for a lighting-only documentation change.

## 11. FAILURE CLASSIFICATION

| Finding | Primary owner/check | Disallowed shortcut |
|---|---|---|
| `CANONICAL_MATERIAL_MISMATCH` | Source vs integrated material values, cloned texture handling | Manual recolor or flat material replacement |
| `RENDERER_COLOR_PIPELINE_ERROR` | `outputColorSpace`, tone mapping, exposure, material class | Change all canonical sources |
| `THREEJS_REALM_COMPATIBILITY_ERROR` | Actual renderer/material hooks and transferred objects | Add unlimited no-op shims |
| `SHADOW_OR_LIGHT_LAYER_ERROR` | Effective camera/object/light layer intersection | Insert secret per-character lighting |
| `TRANSPARENCY_ORDER_ERROR` | Alpha sorting/depth/pre-multiplication | Remove all transparent details |
| `FX_FALSE_CONTACT` | Committed event owner, collider, world coordinates | Make visual splash prove collision |
| `WATER_SIMULATION_DIVERGENCE` | Step/order/seed/checkpoint, coupling | Reset water from arbitrary wall time |
| `FX_DUPLICATE_AFTER_SEEK` | Event occurrence identity, generation/epoch, reconstruction | Disable seek altogether |
| `STALE_FX_OR_RESOURCE_LEAK` | FX lifecycle, owned resources, callback cancellation | Dispose the entire host renderer |
| `UNREADABLE_RENDER` | Camera/frustum, light/FX intensity, silhouette | Resize canonical character silently |
| `PERFORMANCE_REGRESSION` | Measured postprocessing/shader/particles cost | Blind engine rewrite or hidden fidelity downgrade |

Assign the first reproducible cause, patch only the owning module, run focused regression, record measured difference and STOP.

## 12. REPORT / STOP CONDITIONS

```text
TSA MATERIAL/VFX/ENVIRONMENT EFFECT REPORT
Objective / game-or-film mode:
Approved style and source:
Inspected source paths / hashes:
Active contract content hashes / adoption status:
Renderer owner, Three.js version, color pipeline, lighting policy:
Canonical material / transfer boundary:
Water mode: NONE | VISUAL_ONLY | INTERACTIVE_SURFACE | PHYSICAL_FLUID
Physical-state owner / visual-effect owner:
Event identity, trigger, clock mode, reset/replay policy:
REUSE | EXTEND | BUILD decision (evidence):
Applicable V0–V11 gates + actual evidence:
Target browser/GPU/viewport and predeclared thresholds:
Tested URL / executed artifact hash / delivered artifact hash:
Exact changed files:
First failure, owning layer, remaining blocker:
Result: PRODUCTION_READY | PARTIAL | FAIL | BLOCKED | NOT_VERIFIED
STOP: REACHED | BLOCKED
```

A task is complete only when the **requested visual/material/effects work** passes its applicable declared gates or the earliest concrete blocker is precisely reported. Do not expand to new engine creation, unrelated environment reconstruction or speculative special effects after that finish line.

## 13. CROSS-CONTRACT PRECEDENCE, PROVENANCE AND ADOPTION

1. The user's latest explicit approved brief/Story Bible and actual canonical asset sources determine intended appearance, story and project behavior.
2. Specialized approved motion, spatial, native-asset, film and NB-regression contracts retain authority over their domains. This document governs **material/render/effect handling**, not their replacement.
3. Core Handling candidate contracts govern event/time/lifecycle *only if separately selected*. Gameplay candidates govern game rules, physics and their evidence when selected. Audio, UI and Camera sibling drafts retain their own ownership.
4. The PROMPTS PDF is **pattern/reference evidence**, not an adopted contract or universal algorithm specification.
5. Never establish precedence using only filename or numeric version. **Compare actual content hash, semantic diff, approval/provenance and dependency links**, especially for changes made without version increment.
6. Adoption requires a bounded content cross-review, named source/renderer material and water-mode integration test where applicable, before/after visual comparison, browser smoke, source hashes and an explicit user adoption decision.
7. **Documentation drafted ≠ implementation built ≠ runtime verified ≠ user-adopted contract.**

**End of candidate draft. No active TSA source, canonical asset, browser runtime or repository was modified.**
