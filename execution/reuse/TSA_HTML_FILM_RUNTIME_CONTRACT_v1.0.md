# TSA HTML FILM RUNTIME CONTRACT v1.0

**Version:** 1.0  
**Status:** REUSABLE / ADOPTED FROM EP08 ACCEPTED BASELINE  
**Scope:** Standalone HTML/Three.js episodic films using immutable canonical characters and an environment provider.  
**Purpose:** Prevent repeated trial-and-error by making interfaces, invariants, targeted tests, cost limits, and STOP conditions explicit.

## 0. Evidence and limitations

- **Accepted reference:** `NUMBERBLOCKS_EP08.html`, manually smoke-tested from beginning to end; user accepted eight of eight gates.
- **Reference file SHA-256:** `4465bc3db932c34fe1983bd053f5a71f321268f7f1de1a3b1f8b7c233e96409b` (uploaded `NUMBERBLOCKS_EP08(4).html`).
- **Evidence level:** EP08 manual end-to-end acceptance; **not** a guarantee for other episodes, environments, browsers or devices.
- The specific grid positions, film duration (505 s), pace, cast size (25), arithmetic script, and island IDs from EP08 are **episode parameters, not universal constants**.

## 1. Ownership and immutability

| Owner | Source of truth | Permitted episode responsibility |
|---|---|---|
| Canonical character asset | Character's `TSACharacter` API | Load, inspect contract, position, set motion action/tempo/time; **do not rewrite rig, mesh or action** |
| Environment asset | `surfaceProvider.sampleSurface(x,z)` and its surface semantics | Query surfaces, ground actors, plan within walkable regions; **do not change terrain** |
| Episode HTML | Storyboard, staging, routes, time schedule, camera, overlays | Edit episode implementation only, with a minimal reversible patch |
| Acceptance record | Tested file hash, check results, visual evidence | Never claim PASS for a different file or untested film |

Canonical paths in the EP08 repository example: `asset3dhtmll/numbeblock/nb_*.html` and `asset3dhtmll/assetenv/floating_islands.html`. Adapt paths only when a new episode has a verified different repository layout.

## 2. Input contracts (must be checked before creating a long episode)

**Character capability:** `ready`, `root`, `getBounds()`, `getContactProfile()`, `playAction()`, `setTempoProfile()`, `setTime()`, with optional `update()`, `reset()`, `pause()` and state helpers. Reject malformed bounds, nonfinite probes or missing grounded support data. Obtain actor scale from the episode configuration and apply consistently to collision and grounding.

**Environment capability:** provider is ready; `sampleSurface(x,z)` returns a finite `point.y`, `walkable === true` and a grounded `surfaceId` where relevant. Never interpret a missing or invalid sample as ground height zero. Verify availability of bridges/connected regions if routing requires them.

**Character orientation:** establish canonical front-axis versus world yaw with a one-character preview before cinematography. Do not assume forward-facing camera is `yaw + π` or a constant universal camera offset.

## 3. Grounding invariant — one definition across all phases

Given actor A, root position P and actual orientation yaw θ, transform the following to world coordinates using A's scaled bounds/contact profile:

- footprint center;
- four oriented footprint corners;
- **every** canonical contact probe.

All required samples must be walkable and return a finite support height. Check surface identity/continuity where required. Validate **the same pose (P, θ)** in staging, route planning, route simplification and runtime grounding. A route segment is accepted only when its entire tested interval passes. A center-only PASS is insufficient.

**EP08 reference:** grid step `0.25`, footprint route sample step `0.05` world units. **Not a universal physical tolerance**: choose a tighter value if thin hazards, character dimensions or environment resolution require it; use the same interval or stronger validation for audit and planner. For continuous mathematical certainty, sampling alone is not a formal proof: use explicit clearance margins or provider geometry if available.

**On failure:** record actor ID, film timestamp, event, instance (actor/clone), root position, yaw, probe kind/index, probe position, `surfaceId`, and walkability. Fail visibly; do not fake floor, teleport, disable probes or silently swallow exceptions.

## 4. Navigation and collision contract

1. Validate **start, destination, connector edges, every route edge, turns and simplification** with oriented footprint at actual path heading.
2. Check intermediate positions, not just grid nodes. Preserve turn behavior expected at runtime, especially if headings jump at path vertices.
3. Distinguish **surface walkability** from **other-actor clearance**. Never solve one by disabling the other.
4. A circular blocker is a broad-phase approximation, not a universal clearance truth. If rejected despite an available path, verify using oriented boxes/geometry; EP08 NB400 required oriented-bounds clearance. No arbitrary size reduction.
5. Keep the routing plan bounded and explain failures with actor, endpoints and explored node count. If unreachable, inspect staging/scene blocking before changing terrain or canonical assets.
6. For moving actors, account for simultaneous occupancy if they could actually collide; static endpoint checks alone do not establish dynamic collision freedom.

## 5. Timeline and motion contract

- A move event duration comes from route length and planned speed; **verify it finishes before the next required pose/action**.
- For every actor, test event intervals for overlap, gaps, continuity of root position, yaw transitions and action ownership. If the allotted time is infeasible, adjust episode blocking or schedule explicitly; **do not teleport or silently rush**.
- Keep world-space translation and canonical walk/run cadence coherent. Using height to approximate stride is a provisional heuristic, not proof of natural gait. User-visible motion must be assessed visually.
- Prefer deterministic behavior for `setTime(t)`, play, pause, reset and replay. Seek/reset may reinitialize animation states; this is not a reason to run thousands of full WebGL seeks for geometry checks.
- Ensure both ordinary actors and episode-created clones satisfy support/camera/visibility invariants.

## 6. Camera and story contract

- Review the character's actual forward axis. Prove front/three-quarter framing with sample frames; do not rely solely on numeric yaw offsets.
- Test near/far framing and scale of small/very large numberlings; face and numeral must be legible in the intended export aspect ratio.
- Check object/character occlusion, clipping, unwanted reverse angles and jump cuts.
- Arithmetic captions and visible story beats must match the approved episode story. A mathematically correct caption does not alone establish that the story visually demonstrates the operation.
- Canonical cast may remain staged in the world, but prevent irrelevant actors from obstructing active shots.

## 7. TSA build sequence — gates before expansion

| Gate | Required demonstration | Exit / stop rule |
|---|---|---|
| G0 Contract | 1 character, 1 environment, APIs and front-axis verified | Stop on incompatibility; no full cast |
| G1 Staging | Initial/goal/operation spots fully grounded for intended actors | No long route planning until PASS |
| G2 Pilot navigation | 1 small actor + 1 largest/most constrained actor, with oriented-footprint collision | Stop on mechanism-level failure; no character-by-character random patches |
| G3 Pilot timeline | One complete story beat: move → pose → reveal → exit, without overlap or teleport | Stop on infeasible durations |
| G4 Camera/motion | Visual screenshots of approach, action, answer and transition | Stop on unreadable face/number/unnatural gait |
| G5 Full cast/story | Expand to all operations; audit routes/events using **non-rendering** checks where possible | Stop on first categorized regression |
| G6 Targeted Chromium | Startup, transitions, known hazards, small/large cast, representative shots | Do not claim full coverage |
| G7 End-to-end smoke | Watch actual video/HTML from first frame to last, check playback and visual story | User manual acceptance decides stable baseline |

Do not turn a single successful scene or integer-second sweep into `PRODUCTION PASS`.

## 8. Test-cost contract

**Validation tiers:**
1. **Static/data:** syntax, asset mapping, math, source paths, event arrays, hashes (cheap).
2. **Geometry/state:** all route samples, event boundaries, root/yaw, footprint/clearance, no WebGL per sample when separable.
3. **Chromium targeted:** start/play/pause/reset/seek, known problem timestamps, representative frame captures.
4. **Manual end-to-end:** film viewed from start to finish with visual/motion acceptance.

**Budget rules:** bound node searches and sample counts; batch progress and label the last completed checkpoint; one controlled validation run per patch, with a time/resource limit agreed for that runner. If work stalls, stop the affected test process, preserve partial results, and report `BLOCKED`/`NOT VERIFIED` — **no indefinite waiting and no automatic reruns**.

**File identity gate:** record the SHA-256 and actual served URL/path for **the file Chromium opened** and compare with the modified file. Confirm browser freshness where necessary. Do not state PASS if test file identity is ambiguous.

## 9. Agent working rules

- Goal-first; smallest change necessary; target episode file only unless authorization explicitly changes scope.
- No whole-repository scan, architectural rewrite, asset/terrain/rig modifications, arbitrary coordinate patch, synthetic ground or error suppression.
- Collect evidence → classify root cause as FACT / INFERENCE / UNKNOWN → patch once → targeted regression → STOP.
- Preserve known-good navigation and camera improvements when fixing an unrelated issue.
- If a new failure belongs to a different mechanism, report it and stop; seek new authorization rather than starting a speculative chain.
- Never hide a failed test in a generic summary or replace a screenshot with a claim.

## 10. Report and acceptance schema

```text
Episode / source file:
Source hash:
Served Chromium URL + executed hash:
Canonical/environment unchanged: YES / NO / NOT VERIFIED
Cast & mathematical/story operations: PASS / FAIL / NOT VERIFIED
Staging + route footprint: PASS / FAIL / NOT VERIFIED
Timeline continuity: PASS / FAIL / NOT VERIFIED
Camera + action visibility: PASS / FAIL / NOT VERIFIED
Motion and gait: PASS / FAIL / NOT VERIFIED
Runtime errors (tested window): count + timestamps
Targeted Chromium checkpoints: list + screenshots
End-to-end manual smoke: PASS / FAIL / NOT RUN
Remaining issues:
STOP: ACCEPTED STABLE BASELINE / FAIL / BLOCKED / NOT VERIFIED
```

**Production acceptance:** all eight user acceptance gates confirmed for the **same version**: immutable assets/environment, complete cast/story, safe grounded navigation, continuous timeline, legible motion/camera, complete smoke test, no errors during the accepted playback, and traceable tested-file evidence. Pass is scoped to the accepted environment/browser/test conditions, not a universal guarantee.

## 11. EP08 source lessons — do not cargo-cult

| Finding | Reusable rule | Avoid copying blindly |
|---|---|---|
| NB60 crystal near route heading | Actual rotated probes, not yaw=0 route checks | Hazard coordinates/one-character exception |
| NB400 no path from circular blocker | Use collision geometry appropriate to actor and context | Hard-coded NB400 special case as universal design |
| NB20 false-pass after coarse audit | Match planner/audit precision; inspect real runtime subsecond failures | Fixed 0.05 for every future world |
| Thousands of seeks exhausted test cost | Geometry/event testing separated from full motion/render | Exhaustive WebGL seeking by default |
| User accepted EP08 after real playback | Manual start-to-end smoke is final product gate | Assuming static validity equals visual success |

**Change control:** v1.0 is documentation-only. It does **not** authorize touching the accepted EP08 implementation. Future evolution belongs in an explicit contract revision with evidence.
