# TSA — AGENT CHARACTER MASTER v2.2.0 AMENDMENT

**Target:** Existing TSA Agent Character Master (expected baseline v2.1.0; verify actual source version before applying).  
**Output:** Full Agent Character Master v2.2.0.  
**Change type:** Additive amendment. Preserve every unaffected source section.

## A. Header and companion updates

Update the master version to `2.2.0` after confirming the source baseline. Add companion references to:

- `TSA_UNIVERSAL_CHARACTER_MOTION_AND_ANIMATION_CONTRACT_v1.1.0.md`
- `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md`
- the corresponding TSA Web Character Master v2.2.0.

Keep relevant GLB/Three.js conversion contracts and existing source-authority rules.

## B. Mandatory production-role declaration

Before building/adapting a character, declare exactly one:

- `MOTION_CAPABLE_CHARACTER`
- `STATIC_CHARACTER_ASSET`
- `NON_GROUNDED_CHARACTER`

Do not assume every asset needs a rig. Do not classify a character as static when the requested scene requires it to walk, run, jump, dodge, or interact. Motion-capable work must follow Motion Contract v1.1.0 from construction onward.

## C. Mandatory source-first motion architecture audit

Before creating or modifying a motion system, inspect only the relevant source dependency cone and identify:

1. existing shared motion engine/controller;
2. character-specific animation/update functions;
3. action/state definitions;
4. tempo and speed controls;
5. root-motion ownership;
6. character rig/articulation map;
7. environment surface provider and grounding solver;
8. current tests/harnesses and evidence.

Classify the implementation as exactly one:

- `REUSE` — existing shared engine already provides required semantics; integrate/adapt only.
- `EXTEND` — shared engine exists but a specific required capability is absent; extend the smallest responsible module.
- `BUILD` — no suitable shared engine exists after relevant source inspection; create one only after recording evidence and exact missing capabilities.

Do not choose `BUILD` from absence in a single character HTML. Inspect imports, shared runtime, package entry points, and existing harnesses before deciding. Do not claim repository-wide absence without an inventory of the relevant source scope. If source inspection is incomplete, report `BLOCKED`.

## D. Engine, adapter, scene, and environment ownership

- Shared engine: reusable action/state/tempo/blending/determinism semantics.
- Character adapter: maps semantic actions to actual rig controls.
- Scene orchestrator: world trajectory, environment query, camera, timing, and interaction.
- Environment provider: walkable surface and obstacle data.

Exactly one owner controls root/world translation per action. Identify that owner before implementation. Duplicate root motion is a blocking defect.

## E. Motion-ready-by-construction rule

For motion-capable characters:
- inspect actual body plan and hierarchy;
- define required action profile;
- verify articulation exists for those actions;
- add only the smallest necessary pivots/bones/deformers/procedural controls;
- preserve canonical geometry, silhouette, face, proportions, and materials;
- expose a capability manifest;
- do not use root-only translation as a substitute for locomotion.

A character with only idle/wave is not motion-ready for a production brief requiring locomotion.

## F. Required capability manifest

Produce actual values for:

```json
{
  "characterId": "ACTUAL_ID",
  "productionRole": "MOTION_CAPABLE_CHARACTER",
  "bodyPlan": "ACTUAL_BODY_PLAN",
  "rigMode": "PROCEDURAL_RIG | SKELETAL_RIG | HYBRID_RIG",
  "supportedActions": [],
  "notApplicableActions": {},
  "unsupportedActions": {},
  "articulationMap": {},
  "rootMotionPolicy": "IN_PLACE | ROOT_MOTION_INCLUDED | ROOT_MOTION_SEPARATED",
  "contactMode": "ACTUAL_MODE",
  "spatialProfileId": "ACTUAL_PROFILE",
  "motionAdapterVersion": "ACTUAL_VERSION"
}
```

Do not copy example values into production manifests. Manifest declarations are not runtime evidence.

## G. Bounded validation levels and explicit finish line

### E — Shared Engine Certification

Run when the shared engine is introduced or materially changed. Test shared action semantics, tempo, acceleration/deceleration, blending, determinism, lifecycle, and shared-module regressions once per relevant engine version.

### C — Character Adapter Conformance

Run for each character. Verify source/rig mapping, required actions, articulated locomotion, tempo mapping, transitions, deterministic evaluation, canonical identity, and reset.

### S — Scene Integration

Run for each materially distinct character/environment pairing or changed grounding integration. Verify provider, contact, scale, terrain behavior, camera visibility, and action/contact readability.

Do not rerun the entire engine suite for every character unless shared engine code/dependencies changed. Do not inherit NB_02's PASS for other characters.

### Agent stop condition

A character task is finished when:
1. source and rig audit are recorded;
2. required capability manifest is complete;
3. required actions are implemented or explicitly blocked;
4. character-level conformance checks are complete;
5. required scene integration checks are complete when in scope;
6. evidence and limitations are recorded;
7. canonical integrity and changed files are reported;
8. no unresolved critical defect remains for the declared readiness state.

Stop at that point. Do not extend the matrix with unrelated experiments or theoretical improvements.

If source inspection proves the requested action cannot be achieved without destructive canonical changes, stop `BLOCKED` and request the specific decision. If runtime/visual validation is unavailable, report `NOT_TESTED`; never invent PASS.

## H. Required before/after report

**Before:** REUSE/EXTEND/BUILD decision and evidence; exact files inspected; engine version/dependency cone; character body plan/rig/action gaps; root-motion owner; environment provider; exact files allowed to change; acceptance and stop condition.

**After:** readiness state per layer; engine/adapter version; supported/not-applicable/unsupported actions; evidence for each required action and tempo; contact measurements and provider identity; deterministic/lifecycle results; source hashes and canonical preservation; exact remaining blockers.

Reports must be concise and evidence-based.

## I. Change control

Preserve all unaffected master instructions, incremental/reversible change, source authority, minimal dependency cone, and no unrelated repository scans. This amendment does not authorize full-cast propagation, canonical rebuild, or a new engine without the REUSE/EXTEND/BUILD decision.
