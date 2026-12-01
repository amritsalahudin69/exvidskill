# TSA — NB CHARACTER, MATH, MOTION & ENVIRONMENT RENDER CONTRACT

**Version:** 3.1.0  
**Status:** Proposed reusable contract update; v3.1.0 supersedes v3.0.0 only after explicit adoption and a verified reference integration.  
**Scope:** Reusable 3D canonical NB characters across mathematical operators, scenes, and interchangeable environments.  
**Invocation:** Applies only when explicitly referenced by the production task.  
**Compatibility:** Preserves approved story/timeline, immutable canonical assets, existing motion engine, and TSA incremental execution rules.  
**Core change from v2:** Replace recurring environment-specific color diagnosis with a **stable rendering boundary, declared environment profiles, and reusable compatibility evidence**.
**v3.1 update:** Add operator/shot cast completeness, scene-owned actor transforms, projected visibility and adaptive camera/spacing acceptance; retain existing render and motion invariants.

## 0 — TSA method and evidence discipline

**Goal → known-good baseline → smallest dependency cone → isolate cause → minimal reversible change → browser + visual proof → record reusable knowledge → STOP.**

- **FACT:** demonstrated in source, runtime, measurements, or controlled screenshots.
- **INFERENCE:** plausible explanation not yet causally isolated.
- **HYPOTHESIS:** test before any production patch; never encode an unverified workaround as a global rule.
- Report `PASS`, `FAIL`, and `NOT VERIFIED` independently. Startup, motion, math, intrinsic material, and scene appearance are separate gates.
- Preserve already-passing behavior; no full-repo audit, speculative rewrite, or per-episode duplicated fixes.

## 1 — Contract defect learned from EP06

The v2.0.0 contract enforces visual comparison but leaves **who owns rendering, lighting, and environment adaptation** under-specified. A new environment can therefore reproduce an old bug even though character HTML files remain untouched.

**Evidence:** EP06 adds supplemental lights and layer membership, and transfers textures between HTML/Three.js contexts. Users observed a visual color mismatch; its precise causal mechanism is **NOT YET PROVEN**. Do **not** universalize “remove extra lights” as the fix.

**Architectural invariant:** changing the environment must not silently reimplement the canonical-character renderer or mutate canonical material state. Environment differences are declared inputs to one controlled integration boundary, not excuses for ad hoc fixes scattered through episodes.

## 2 — Authority and responsibilities

| Boundary | Owns | Must not own |
|---|---|---|
| Canonical Character | Geometry, identity, material/texture defaults, numberling, rig and motion API | Episode-specific recoloring or environment patches |
| Character Render Integration | How canonical meshes/materials/textures are transferred/instantiated; renderer compatibility and color management; lighting interaction policy | Storyboard, math, choreography, proprietary new character designs |
| Environment Profile/Adapter | Scene reference, surfaces, camera compatibility, scene lighting/exposure/atmosphere declarations and limitations | Mutating canonical colors or silently injecting character-specific correction |
| Episode | Math, timeline, action assignment, blocking, shot camera and approved narrative | Reimplementing renderer/material conversion for each environment |

The table defines **logical responsibilities**, not an instruction to create four new frameworks or files. Reuse existing modules if available; extract a shared adapter only after proven cross-episode duplication and with explicit scope authorization.

## 3 — Renderer ownership and compatibility (HARD GATE)

1. There must be **one authoritative renderer configuration for the final composite**, or a documented compositing boundary if multiple renderers truly are necessary.
2. Declare engine/Three.js versions, realm/context, output color space, tone mapping, exposure, shadow settings and canvas texture handling at the integration boundary.
3. `material.color`, texture content, texture encoding/colorSpace, transparency, alpha, emissive, map connections, face and numberling are preserved unless a specific authorized conversion is proven necessary.
4. When transferring source objects across Three.js versions/realms, verify textures, materials and geometry, not only API readiness. Use the minimum verified interoperability adapter; never use silently lossy fallbacks.
5. Environment must **not instantiate a second uncontrolled character lighting path**. Declare whether character lighting is `SCENE_SHARED` or `CHARACTER_DEDICATED`; explicit isolation/layers are required in the latter case.
6. `layers.enable(n)` is additive. The effective intersection of camera, object and light layers must be inspected whenever a lighting layer is changed.
7. Do not force one universal Three.js version or renderer setting when canonical assets need adapters; document supported combinations instead.

**STOP:** If renderer owner, transfer semantics or light ownership is ambiguous, mark `INTEGRATION NOT VERIFIED`; do not scale to the whole cast.

## 4 — Intrinsic identity vs environment-dependent appearance

**Invariant A — intrinsic canonical fidelity:** numerical material values, textures, material classes, key accents, and character identity survive integration. Verify by source-vs-integrated state inspection and an equivalent neutral/reference render.

**Invariant B — environment presentation:** outdoor, dusk, indoor, colored lights and shadows **may legitimately change the visible pixels**. No rule requires identical screenshots across different lighting. The scene must retain legible faces/numberlings and recognizable color identity under its declared profile.

**Forbidden:** global per-character tint to mask incompatible color management; replacement textures; synthetic flat materials; copying source screenshot RGB values onto a scene model; asserting fidelity from a screenshot under unmatched lighting.

**Acceptance:** independent `INTRINSIC FIDELITY PASS` and `ENVIRONMENT APPEARANCE PASS` under a documented environment profile. Neither replaces the other.

## 5 — Reusable environment profile contract (ENV-01)

Every distinct environment **integration configuration** declares only the data relevant to the scene, in a small manifest or equivalent existing configuration:

```yaml
profile_id: <stable-environment-id>
profile_version: <version-or-content-hash>
environment_source: <canonical-path-or-ref>
renderer_owner: <existing-renderer-id>
threejs_version: <version-or-known-compatibility-range>
color_pipeline:
  output_color_space: <value>
  tone_mapping: <value>
  exposure: <value>
lighting:
  policy: SCENE_SHARED | CHARACTER_DEDICATED
  effective_layers: <documented camera/object/light interaction>
  atmosphere: <daylight | sunset | night | other; descriptive only>
surface_camera:
  walkable_surface_api: <actual contract>
  camera_driver_api: <actual contract>
compatibility_evidence:
  neutral_character_test: PASS | FAIL | NOT_VERIFIED
  scene_character_test: PASS | FAIL | NOT_VERIFIED
  tested_character_classes: <small representative list>
  browser_renderer: <tested runtime>
```

No need to create a separate YAML file if this metadata can be declared in an existing manifest. **A profile is evidence of compatibility, not a magic preset that guarantees equivalent lighting everywhere.**

### Cache/reuse rule

- If **canonical render adapter + environment profile + relevant material class + runtime version** are unchanged, reuse the existing compatibility result and perform a *small scene smoke check*; do not repeat full color diagnosis.
- If the environment's lighting/settings/source change, invalidate only its affected compatibility evidence; do not invalidate unrelated environments, motion, or math.
- If a new canonical material class appears, add one representative class test rather than retesting the entire cast.
- A distinct scene with a known compatible profile still needs a quick actual shot check for shadows, exposure, legibility and occlusion.

## 6 — Environment onboarding: bounded proof, not repeated trial-and-error

**For a NEW environment only:**

1. Read source/profile boundary and existing known-good adapter; identify lighting, color, renderer, camera, and walkable surface interfaces.
2. Perform **neutral/reference comparison** with one representative canonical character; inspect intrinsic material/texture values.
3. Perform **environment scene comparison** using the same character; assess recognizable colors, face/numberling, lighting, effective layers and clipping. Do not demand pixel identity across lighting conditions.
4. Cover another material class only if the new environment or asset inventory actually uses it (e.g., canvas texture, transparency, multi-material).
5. Record profile and minimal compatibility evidence. If incompatible, isolate **one variable** and patch only the owning adapter/episode integration boundary as authorized.
6. Confirm runtime and previously passing scene behavior, then stop.

**For a KNOWN environment:** validate profile identity, reuse existing proof, smoke-test one representative rendered shot, and continue. No mandatory rediscovery of renderer mechanics.

**For a CUSTOM environment:** require the same small environment interface (renderer/color profile, lighting policy, surface API and camera driver or supported fallback). Missing fields → `PROFILE INCOMPLETE`, with a precise blocker, not speculative fixes.

## 7 — Math operator and cinematic behavior (retained invariant)

For `+`, `×`, `−`, `÷` and future approved operators when the scene includes a question/reveal:

`OPERAND_ENTER → QUESTION_VISIBLE → THINKING_HOLD → ANSWER_REVEAL → GROUP_CELEBRATION → LANDING_RECOVERY → TRANSITION`

- All visible operand characters animate during thinking hold; reveal/result character motion does **not** substitute for operand motion.
- Duplicate operand instances have independent controllers/phases and intentional variation. No one-shot held as a frozen pose.
- Use canonical-supported actions and deterministic absolute-time seeking. Jump/fall/land/recover must have observable contact/recovery, without double root/body displacement.
- For scenes without a hold, still use approved expressive motion, without inventing an unplanned math event.
- Mathematical demonstration and result introduction are different pedagogic goals; an operand pair alone does not necessarily prove multiplication grouping.
- Preserve approved maths, scene duration, storyboard and existing motion baseline. An environment fix must not rewrite behavior.

## 8 — Cast completeness, scene ownership, spacing and adaptive camera (HARD GATES)

### 8.1 CAST-01 — Complete visual operands and result

- For **every authored expression**, derive an expected cast manifest: `scene_id`, `start/end`, `operator`, ordered operand values, required per-value instance counts, result ID/representation, and expected visibility phase (`hold`, `reveal`, `transition`). Do not assume only three or four actors: derive slots from the expression, including repeated values.
- Before production, check each referenced canonical asset path, **successful load**, instance count and mapping to the intended `scene_id`/slot. Differentiate `MISSING_ASSET`, `LOAD_FAILURE`, `INSTANCE_SHORTAGE`, `PLACEMENT_WRONG`, `OCCLUDED`, `OUT_OF_FRAME`, and `TOO_SMALL_TO_READ`; a declared ID alone is **not** a visual PASS.
- During the thinking hold, all **intended visible operands** must be present and identifiable; at answer reveal, show the approved result representation. Never silently drop or substitute operands, or infer missing assets solely from an invisible actor.
- Runtime diagnostic must compare `expected actor slots` with **actually active and on-screen** slots for representative shots and each distinct cast layout class. Audit the arithmetic data for every expression cheaply; expand visual sampling only when a shared layout failure is found.

### 8.2 CAST-02 — Transform ownership across scenes

- Actor pools may reuse one identity across scenes, but **each scene owns its own slot coordinates and placement specification**, not a mutable world transform left over from another scene.
- Resolve/apply the active scene's slot transforms **when rendering that scene** (including seek, replay, scene entry and re-entry), or maintain isolated per-scene instances. A one-time startup placement pass over **all scenes** is insufficient when actors are reused: the last scene can overwrite earlier coordinates.
- Acceptance: `setTime(A) → setTime(B) → setTime(A)` shows the **same cast and placements** at A; beginning playback and seeking directly to a scene must agree. Missing/wrong-place actors fail CAST even if `play()`, `setTime()` and WebGL report no errors.
- Retain each actor's independent motion controller, timeline, materials and canonical geometry when correcting transforms. No actor-pool rewrite without evidence of necessity.

### 8.3 BLOCK-01 — World spacing is not screen spacing

- Position slots using actual **posed or conservative animated bounding volumes**, not nominal `width + fixed gap` alone. Include body depth, arms, gestures, jump envelope, and numeral/face clearance.
- After projecting representative actor bounds through the **active camera**, verify no unintended screen-space occlusion, overlap, clipping or unreadable operands. A world-space 1D gap can disappear in elevated 3/4 projection; depth ordering must be accounted for.
- Preserve an intentional minimum **projected separation** appropriate to the shot, and readable face/numberling. Avoid a universal hardcoded world gap; derive a safe gap from relevant bounds and current camera, with explicit limits to available walkable surface.
- If projected spacing fails, first adjust **blocking within verified walkable terrain** or appropriate camera azimuth/elevation, then framing. Do not shrink unrelated characters or distort canonical scale to force-fit.

### 8.4 CAMERA-02 — Shot-aware occupancy, fit and visibility

- Camera framing must be computed/validated against **visible actors in the active phase**: operands during thinking hold, operands + result during reveal, including jump envelopes and equation safe zones. **Fixed distance across different cast sizes is not a default reusable strategy.**
- Measure at actual output aspect ratio: projected bounding rectangle and per-character screen occupancy, legibility of face/numberling, full group fit, headroom/footroom and equation occlusion. Use configurable, approved **readability thresholds** per shot/profile; do not invent a universal zoom number or claim PASS merely from camera position.
- **Small cast/characters:** tighten framing (camera distance/FOV/target) to improve readability, while preserving ground contact and cinematic 3/4 direction. **Large/mixed-scale cast:** fit the whole group and verify small operands remain identifiable; one giant result must not force tiny operands to vanish.
- When both group-fit and individual readability cannot pass in the same frame, mark `COMPOSITION_CONFLICT`: use an **approved within-shot camera transition, focus sequence, or alternate blocking** without changing math, canonical scale, overall duration or revealing results early. If no approved layout exists, STOP with explicit evidence rather than silently dropping actors.
- Respect environment's documented camera and walkable-surface interface; one camera owner; do not add hidden independent camera control or arbitrary floor offsets.

### 8.5 Evidence, validation and STOP

- Per representative scene class, record `expected slots`, `loaded slots`, `visible slots`, `on-screen slots`, `active scene positions`, `screen-space overlap`, and `occupancy/readability` at a thinking-hold frame and reveal frame. Include **small-only**, **large/mixed**, **repeated-ID**, and **cross-scene reused-ID** cases when present.
- Verify with actual Chromium rendered frames or short captures, not text/console visibility flags alone. Screenshots establish appearance at an instant; motion and seek stability need frame sequences or paired seek observations.
- `CAST`, `BLOCKING` and `CAMERA` each receive independent `PASS/FAIL/NOT VERIFIED`. A correct formula, valid file, successful preload, or visible answer cannot compensate for a missing/hidden operand. A character entirely hidden, outside the frame, or too small to identify is a **visual FAIL**.
- Patch the **earliest proven ownership or geometry failure** in a minimal episode/adapter cone; preserve known-good environment/render profile and motion. Do not preemptively rewrite cast loader, camera system or assets.

## 9 — Separate release gates

| Gate | Proof | Failure consequence |
|---|---|---|
| G0 Canonical source | Correct ID, geometry, material/texture classes, motion API | BLOCK integration |
| G1 Render adapter | Renderer owner, color pipeline, transfer behavior documented | BLOCK visual fidelity claim |
| G2 Environment profile | Lighting/layers/surface/camera compatibility declared | BLOCK new environment reuse |
| G3 Intrinsic fidelity | Source vs integration under comparable neutral conditions | FAIL → no production visual PASS |
| G4 Environment appearance | Representative actual shot preserves recognizable colors and readability | FAIL → no scene visual PASS |
| G5 Math/motion | Operator-agnostic hold/reveal, independent instances, landing, deterministic replay | FAIL → no motion/story PASS |
| G6 Cinematic | Projected bounds, readable occupancy, no overlap/crop/hidden numberling; ground contact across hold/reveal | FAIL → no cinematic PASS |
| G9 Cast & placement **NEW HARD GATE** | All expected operand/result slots loaded, mapped, placed in active scene and confirmed on-screen; revisit/seek stable | FAIL/NOT VERIFIED → no scene/film PASS |
| G7 Runtime | Real browser WebGL/startup/play/pause/setTime/reset/no uncaught errors | PASS does not imply G3–G6 |
| G8 Scope/regression | Immutable canonical and unchanged previously passing behavior | Revert unauthorized regression |

**Promotion policy:** No overall `PASS` unless mandatory gates G0–G9 relevant to the task pass. `NOT VERIFIED` must not be promoted to `PASS`. Existing approved profile evidence can satisfy G1–G3 on reuse when its validity conditions still hold, but G4 still needs a small scene check.

## 10 — Failure handling and TSA learning

- Do not assume “double lighting” is the sole cause of EP06; controlled investigation still required.
- First isolate: source material/texture changed? renderer color pipeline changed? supplemental lights/layer intersection? shadow/tonemapping? Compare under equivalent conditions.
- If known profile works but one episode fails, diagnose **episode override first**, not the entire environment.
- Record a short case: `symptom | observed evidence | cause PROVEN/UNKNOWN | owning boundary | patch | before/after | regression | validity of reuse`.
- Promote **cross-environment rules** only when evidenced; retain episode-specific details as examples.
- One reversible patch at a time. No automatic new iterations or invented approval.

**EP06 case note:** user observed color mismatch with motion working. Code includes supplemental character lights and cross-realm texture transfer. **Root cause UNKNOWN;** new contract forbids undeclared lighting ownership and requires profile-based intrinsic-vs-environment validation. Do not claim EP06 fixed by changing this document.

## 11 — Minimal agent report and stop

```text
Objective / scope:
Canonical IDs / material classes:
Adapter version / environment profile ID:
FACT / INFERENCE / HYPOTHESIS:
Root cause: PROVEN | UNKNOWN
Files changed:
Gates G0-G9: PASS | FAIL | NOT VERIFIED + evidence
Previously-passing behavior regression:
Reusable learning / profile validity:
STOP: REACHED | BLOCKED | FAIL
```

**STOP REACHED:** required gates satisfied with runtime/visual evidence and no scope regression.  
**STOP BLOCKED:** missing profile or proof; report precise earliest blocker and do not guess.  
**STOP FAIL:** observed regression; preserve/revert to last-known-good baseline.

## 12 — Migration from v2.0.0 (incremental, not a rewrite mandate)

1. Retain all existing math/motion/camera invariants; preserve stable episodes and canonical files.
2. For current integrations, first document the *actual* renderer owner, effective light/layer policy and color pipeline; no code changes until evidence identifies a defect.
3. Treat the EP06 color mismatch as an **unresolved case**, not as a proven lighting fix.
4. Once an adapter/profile combination is validated, reuse its evidence for later environments/episodes subject to the cache validity rules. Implement a shared adapter **only if** needed and explicitly authorized; this document alone does not authorize refactoring.
5. Archive v2.0.0 after explicit adoption of v3.0.0; do not run conflicting versions simultaneously.

**Reuse invocation:** `Apply TSA_NB_CHARACTER_MATH_MOTION_CINEMATIC_CONTRACT_v3.1.0.md using approved math/story, canonical assets, existing render adapter, environment profile, timeline, and runtime evidence. Preserve already-PASS behavior; validate only changed boundaries and representative actual shots.`

## 13 — EP07 case note: cast completeness and scene-transform ownership (evidence-limited)

- **FACT (source `index.html`):** example `23 + 80 + 32 = 135` declares all three operands and one result; declaration does not prove rendered completeness. The same source uses a static `SHOTS` camera distance across many scenes of different sizes.
- **FACT (source):** `stageCast()` positions actor pools sequentially for intro, question and pattern scenes, while `renderAt()` does not re-apply each active scene's positions. Actor IDs shared across scenes can retain **last-assigned positions**, so intro scenes may point a camera at a location where their actors no longer are.
- **INFERENCE (not yet a rendered measurement):** projected overlap, off-frame placement, or inadequate screen occupancy could explain some reported missing characters. `MISSING_ASSET` remains **NOT VERIFIED** until the canonical asset directory/load results are checked.
- **GENERAL RULES:** active-scene transforms, cast manifest reconciliation, screen-space visibility/occlusion, occupancy-based framing, and explicit composition-conflict handling. Do not assume zoom alone solves placement ownership or that new assets are needed.
- This case note adds **no permission** to edit canonical source, change approved arithmetic, mass-generate missing characters, or rewrite previously passing math/motion.
