# TSA — NUMBERBLOCKS VISUAL, MOTION & RUNTIME REGRESSION CONTRACT

**Version:** 1.0.0  
**Status:** LOCKED — user-approved corrections, implementation subject to validation  
**Scope:** Numberblocks Three.js films, especially `film/eps 4/NUMBERBLOCKS_EP04.html`; adapt episode-specific narrative conditions only when relevant  
**Authority:** This document is a regression-prevention supplement to the existing TSA production, motion, cinematic, spatial-ground-contact, and Story Bible contracts. It does **not** override the episode Story Bible or authorize changes to canonical assets.

## 0. Objective and execution discipline

Preserve previously working behavior while making a **small, reversible change**. Never treat a rendering success or a JavaScript syntax check as proof of film quality. Validate the exact behavior touched by a patch. Use the functioning `film/eps 1/NUMBERBLOCKS_EP01.html` as an architectural implementation reference, not as a replacement storyline. Do not scan or rewrite the whole repository. Do not modify unrelated episodes, canonical character sources, or the canonical environment to hide an integration defect.

**Working root:** repository `root`.  
**EP04 target:** `film/eps 4/NUMBERBLOCKS_EP04.html`  
**Story source:** `film/eps 4/NUMBERBLOCKS_EP04_STORY_BIBLE.md`  
**VO source:** `film/eps 4/NUMBERBLOCKS_EP04_VO_SCRIPT.md`  
**Canonical environment:** `asset3dhtmll/assetenv/tsa_lookaround_scene_tsa_lookaround_environment.html` (use its flatter, verified walkable area).  
**Animal source directory:** `asset3dhtmll/hewan`.  
**Numberblocks source directory:** `asset3dhtmll/numbeblock`.  
**Binding:** `python3 -m http.server 8765 --bind 127.0.0.1`.  
**Output:** clean 1920×1080 / 16:9 cinema frame; no visible HUD, debug panel, cards, or development indicators.

## 1. Locked EP04 narrative invariant — one active collector

- Exactly **one active collecting hero: Numberblock 1**. Unlock rewards are not additional collectors.
- Exactly **18 distinct animals**, each with a stable unique ID: **3 goats**, **5 cows**, **10 chickens**.
- At scene start, animals are **scattered at different, genuinely separated positions** in the existing environment; they are not pre-assembled at collection points.
- One animal at a time: Numberblock 1 **runs/walks to it**, comes within a verified approach distance, visibly gestures to invite it, and **physically escorts that individual animal** to its assigned gathering slot.
- The animal **must not autonomously move toward the gathering location before that visit**. Position updates must be causally tied to the escort and actual progression, not merely an elapsed-time interpolation from spawn to slot.
- After delivery, that animal remains collected; it cannot respawn at the scattered location, duplicate, or be counted twice.
- Do not skip visible journeys by teleportation, cut-only movement, or implausibly accelerated timeline. The story duration is **flexible**; do not sacrifice 18 readable retrievals to fit an arbitrary fixed runtime.

**Per-animal lifecycle (mandatory):**

`SCATTERED → DISCOVERED → APPROACHED → FOLLOWING → DELIVERED → COUNTED`

Guards:
1. `DISCOVERED` requires proximity / credible on-screen discovery; `APPROACHED` requires a completed hero approach.
2. `FOLLOWING` requires the approach and invitation; no premature auto-follow.
3. `DELIVERED` requires actual arrival at the collection slot after `FOLLOWING`.
4. `COUNTED` is reached only after **all animals of that species** have been delivered, with each one visibly counted once.
5. Unlock requires the exact species count to be `COUNTED`, **not a timestamp**.

**Strict order:** goats 3 → count → unlock canonical Numberblock 3; cows 5 → count → unlock canonical Numberblock 5; chickens 10 → count → unlock canonical Numberblock 10. Newly unlocked Numberblocks may appear as achievements but **do not take over the collection mission**.

## 2. Authentic character and animal movement

- Hero motion must translate through world coordinates while locomotion cycles match movement speed. No running-in-place during actual travel.
- Orient the character along its actual route; test the model's genuine forward axis before introducing any yaw correction. For the inspected EP04 Numberblock 1 source, the Agent reported canonical forward `+Z`; **verify this in the running scene when modifying orientation**. Do not blindly apply a 180° offset.
- Turn direction smoothly where possible; avoid instantaneous orientation snaps or unnecessary pivoting.
- Idle must be grounded, stable, and natural: no unintended hopping, flight, foot penetration, or long-distance sliding.
- Each picked-up animal must visibly follow the hero with real movement, species-appropriate walk/run, safe spacing, and no bodily overlap.
- Maintain walkable surface verification and foot contact; use the existing ground/contact contract and motion engine rather than inventing a replacement.

## 3. Mandatory diorama cinematography and hero readability

**The miniature-diorama look is non-negotiable.** Favor elevated three-quarter angles, usually medium-wide/wide, with enough environment visible to understand geography and travel.

- **Search:** wide/elevated 3/4 shot with Numberblock 1, target animal, and route context visible.
- **Approach:** medium-wide 3/4 showing the full body of the hero and the animal, including an observable invitation.
- **Escort:** front-three-quarter or side-three-quarter tracking. Show hero leading and the animal following in the **same legible frame**. Do not continuously show the hero's back.
- **Count:** 3/4 or frontal framing showing the hero and every animal being counted, without crowding or hiding individuals.
- **Unlock:** visible result, front/3/4 presentation, canonical body numeral readable.
- **Finale:** frame all collected groups and unlocked rewards with generous spacing.

Keep the hero's face and identity numeral readable whenever reasonably possible. The hero should **face the direction of genuine travel**, not be twisted artificially toward the camera while the feet run another way. Move/orbit the camera toward the hero's front/side instead. Allow only brief natural rear views when the story demands them. Avoid animal foreground occlusion, tight zooms, excessive negative space, body overlap, and sudden camera flip/cuts without storytelling purpose.

**Do not equate “diorama” with a tiny distant character:** framing must preserve a usable character size and readable action. Verify on actual video frames, not only by camera position formulas.

## 4. Canonical visual fidelity — material, color, number identity

- Reuse canonical character and animal geometry, material and texture appearance. Do not generate/lookalike-replace Numberblocks, animals, or environment.
- No speculative manual `material.color` overrides, arbitrary recoloring, blanket conversion to unlit materials, or global renderer exposure changes to disguise wrong colors.
- When bringing objects from iframe / separate Three.js runtime into the environment renderer, examine `CanvasTexture` transfer, texture `colorSpace`, original material properties, and renderer `outputColorSpace` / tone mapping **with source-versus-integrated visual comparison**. Inconsistent colors are a defect to diagnose, not permission to redesign the assets.
- Preserve every Numberblock's visible canonical numeral/`numberling` asset through moving, counting, and unlock scenes.
- Changing any color pipeline must be justified by a reproducer and compared against canonical standalone rendering; avoid modifying global scene lighting simply to hide a character-transfer issue.

## 5. Cross-version Three.js renderer compatibility — no shim cascade

**Observed failure class:** `Uncaught TypeError: object.onBeforeShadow is not a function` during `WebGLShadowMap.render` after foreign/legacy objects are inserted in the environment scene.

- Check relevant objects/materials for renderer-required function hooks, including `onBeforeRender`, `onAfterRender`, `onBeforeShadow`, and `onAfterShadow`, while respecting the actual Three.js version(s) in use.
- Critically, **apply/verify compatibility after final material or object cloning/texture transfer**. A post-shim clone can discard added functions and reintroduce the identical render error.
- Check that any legacy object reparenting still preserves correct scene graph semantics; do not mutate canonical source files.
- Do **not** add a growing series of arbitrary no-op shims as new errors appear. Identify the exact object/material and version boundary responsible; use the smallest provable fix, then run a fresh render smoke test.
- Repeated console error counts are symptoms, not separate root causes. Capture the **first unique exception** with stack and associated asset integration stage.

## 6. Camera smoothing/time-step scope — mandatory regression gate

**Observed concrete EP04 regression:** a patch to camera smoothing stopped the entire animation because variables were referenced outside their scopes.

- In `animationTick(now)`, the defined local is `delta`; the call must use **`renderFrame(delta)`**, not undefined `renderFrame(deltaSeconds)`.
- In `applyTime(seconds)`, neither `delta` nor `deltaSeconds` exists; use **`renderFrame(0)`** (or another explicitly defined seek-safe value), not `renderFrame(delta)`.
- `renderFrame(deltaSeconds = 0)` and `cameraLookAt(..., deltaSeconds = 0)` may accept a delta parameter, but every **caller** must pass a variable declared in its current lexical scope.
- Verify `play()`, `pause()`, `setTime()`/seeking, `reset()`, and film completion remain operational after any camera or animation-timing patch.
- Verify frame-to-frame smoothing works in playback without causing an abrupt first-frame jump after seek/reset. Seeking should not silently use a stale elapsed-time delta.
- **JavaScript syntax PASS does not catch undefined runtime variables.** A browser runtime smoke test or executed path test is mandatory before marking PASS.

## 7. Controlled patch sequence

1. Reproduce the first **actual failing behavior** (console stack or visual frame). Identify the impacted function and asset.
2. Preserve the current working file and existing worktree; patch **only** the specific EP04 fault. Do not touch Story Bible, VO, canonical sources, or other episodes.
3. For material/render issues, verify compatibility **after all cloning**. For camera issues, check orientation + shot composition + lexical time-step variable scope.
4. Run lightweight syntax/static checks, followed by runtime playback/seek verification, followed by representative visual sampling.
5. If the new patch introduces a regression, revert **only that patch**, not unrelated user changes. Never claim a working production film from a clean syntax check alone.
6. Stop as soon as the relevant acceptance gate is met; don't stack unrelated improvements in the same iteration.

## 8. Acceptance gates and evidence

| Gate | Required evidence | PASS condition |
|---|---|---|
| G1 — Runtime | Actual browser play + console | No newly introduced exceptions, including `onBeforeShadow` or undefined `deltaSeconds` |
| G2 — Replay/seek | Run `play`, `pause`, `setTime`, `reset` | Animation progresses and recovers correctly after seek/reset |
| G3 — Collector | Sample first, middle, final retrieval | Exactly NB1 retrieves each animal through full journey |
| G4 — Census | Inspect IDs and states | 3 goats + 5 cows + 10 chickens; no duplicates or phantom deliveries |
| G5 — Count/unlock | State/visual sequence | Counting follows physical deliveries, unlocks 3/5/10 only after correct tally |
| G6 — Diorama camera | Screenshots/videos from search, approach, cow escort, chicken escort, count, unlock | Character face/number and relevant animal visible, with readable three-quarter framing |
| G7 — Fidelity | Standalone vs integrated model frames | Canonical material/texture colors and numerals retained |
| G8 — Contact/clearance | Multiple moving and stationary frames | No obvious floating, ground penetration, clipping, or severe occlusion |
| G9 — Scope | File diff and `git status --short` | EP04-only intentional change; no source-asset/other-episode modification |

**Status vocabulary:** `PASS` only with observed evidence; `FAIL` when tested and failed; `NOT VERIFIED` if browser/visual verification was not possible; `BLOCKED` for a concrete documented impediment. Never treat `PATCHED`, `SYNTAX PASS`, or `SERVER RUNNING` as `VISUAL PASS`.

## 9. Minimal Agent report

Report only:

- **ROOT CAUSE:** unique error and affected function/asset, or observed visual defect
- **FILES CHANGED:** exact EP04 files
- **PATCH:** concise behavior changed
- **VALIDATION:** G1–G9 with PASS / FAIL / NOT VERIFIED as applicable
- **STATUS:** DONE / BLOCKED
- **STOP:** no unrelated edits

## 10. Precedence and portability

This contract records **confirmed user-approved production expectations** and **observed EP04 regression patterns**. It does not claim that a specific patch is already runtime-validated. For future episodes, reuse the universal camera, canonical-asset, ground-contact, color fidelity, renderer compatibility, and regression principles; do **not** automatically impose the EP04-specific 18-animal plot, cast, or unlock ledger on unrelated films.

**End of contract — v1.0.0**
