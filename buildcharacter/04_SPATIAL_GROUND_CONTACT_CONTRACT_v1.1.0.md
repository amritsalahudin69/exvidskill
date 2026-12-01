# TSA — UNIVERSAL SPATIAL & GROUND CONTACT CONTRACT

**Contract ID:** `TSA-UNIVERSAL-SPATIAL-GROUND-CONTACT`  
**Version:** 1.1.0  
**Status:** Revised production standard  
**Supersedes:** `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0.md`  
**Applies to:** Character assets, environment assets, adapters, and shared Three.js scene runtime.

---

## 1. PURPOSE AND SCOPE

Define the spatial handshake between characters and environments while separating geometric contact verification from optional physical-scale certification.

A character and environment may render correctly in isolation and still fail together through floating, sinking, clipping, scale mismatch, invalid support assumptions, or camera framing errors.

This contract does not require identical geometry, rigs, body plans, or modeling methods.

## 2. WORLD CONVENTIONS

Every production scene declares:
- up axis `+Y`;
- ground plane `X/Z`;
- Three.js default right-handed coordinates;
- project world-unit definition;
- actual character forward axis;
- environment and character transforms in the same world space.

Canonical assets with different axes, origins, or scale are adapted at the integration boundary. Do not silently deform canonical internal geometry.

### 2.1 Units and scale

Declare separately:

1. `worldUnitDefinition`: meaning of one world unit inside the project.
2. `physicalScale`: optional mapping to metres/centimetres, only when supported by a known reference dimension or explicit user-approved scale.
3. `scaleEvidence`: `SOURCE_VERIFIED`, `USER_DECLARED`, `INFERRED`, or `UNKNOWN`.

Project-relative units are sufficient for geometric contact checks. Physical conversion is not required to measure gap, penetration, drift, or support stability.

Do not infer physical scale from appearance. If no reference exists, declare `physicalScale: UNKNOWN`; this does not block world-unit geometric checks.

## 3. CHARACTER-SIDE REQUIREMENTS

Every character declares:
- stable root;
- local-origin meaning;
- forward/up axes;
- units and nominal reference dimension;
- actual local bounds;
- contact mode;
- authored support/contact definition;
- support probes where required;
- animation contact policy;
- readiness and bounds from actual loaded geometry.

The root is not automatically the foot/base point. Preserve canonical origins and expose a reversible adapter offset when necessary.

The character contact profile must identify support points or a documented root-to-contact offset. For moving articulated characters, contact phases identify planted, swing, airborne, and free-motion states where applicable.

## 4. ENVIRONMENT-SIDE REQUIREMENTS

Every interactive environment declares:
- environment root and transform;
- world units and axes;
- actual bounds;
- walkable versus decorative geometry;
- world-space surface point and normal query;
- obstacle/collision boundaries where required;
- excluded areas (holes, cliffs, water, etc.);
- moving-platform behavior;
- surface types where relevant;
- shadow-receiving support surfaces.

Decorative geometry is not automatically walkable. A visual floor is not proof that support/collision geometry matches it.

## 5. SURFACE PROVIDER

An environment intended for grounded characters exposes a provider conceptually equivalent to:

```js
const surfaceProvider = {
  ready,
  sampleSurface(worldX, worldZ, options = {}) {
    return null; // or { point, normal, surfaceId, surfaceType, walkable, timeDependent }
  },
  raycastSurface(origin, direction, options = {}),
  getWalkableBounds(),
  dispose() // provider-owned resources only
};
```

Returned points and normals are world-space values. `null` or `walkable:false` means no support may be assumed.

The implementation may use raycasting, authored collision meshes, heightfields, navmeshes, or another suitable method. Use multiple samples where slopes, steps, uneven terrain, or multi-point support make one sample insufficient.

Provider ownership must be explicit. Disposing a character must not dispose environment-owned provider resources.

## 6. RESPONSIBILITY BOUNDARIES

| Responsibility | Owner |
|---|---|
| Geometry, rig, local bounds, contact profile | Character |
| Terrain, walkable regions, surface samples, obstacles | Environment |
| Placement, grounding solver, collision response, coordination | Scene/integration |
| Camera and shot composition | Scene/camera |
| Lighting and shadows | Scene/render |
| Character gait and articulated action | Character adapter |
| World trajectory and cinematic timing | Scene orchestrator |

No scene-specific terrain coordinates inside reusable characters. No environment guessing character-specific support points. No duplicate root-motion owner.

## 7. GROUNDING RULES

- Grounding uses actual contact profile, not assumed root Y.
- Integration computes root placement from support points and sampled surface.
- Never scale a character to conceal contact error.
- Never move environment to compensate for character-origin error.
- Respect surface normals and declared slope limits.
- No arbitrary snap when no walkable surface exists.
- Multi-point support uses a documented stable policy.
- Moving platforms update support transforms over time.
- Planted, swing, airborne, and free-motion phases are explicit.
- Floating gaps, penetration, persistent sliding, and unexplained root jumps are defects.
- Grounding must not overwrite the character's pose/gait controller; define an explicit order of operations.

Non-grounded characters define their own support/attachment medium and do not inherit floor assumptions.

## 8. CAMERA, SCALE, AND COMPOSITION

Inspect:
- contextual wide view;
- character-level view;
- three-quarter view;
- intended production camera;
- close support/contact view.

Compare character scale to actual environment references. Camera framing must not conceal scale errors. A distant wide shot cannot prove contact.

## 9. VALIDATION LAYERS

### C — Character-only

Verify root, axes, units, origin, bounds, contact mode/profile, neutral pose, and support points against actual geometry.

### E — Environment-only

Verify axes, units, bounds, walkable regions, surface query point/normal, excluded areas, and unsupported terrain features.

### I — Combined integration

Verify scale plausibility, root placement, contact, multi-point support, locomotion/landing, camera visibility, shadows, and repeat placement/reset.

Character-only PASS plus environment-only PASS does not imply integration PASS.

## 10. CONTACT MEASUREMENT AND TOLERANCES

Report measurements in:
- native project world units;
- normalized units relative to a declared character reference dimension.

Physical units may be added only when physical scale is established.

Before quantitative validation, declare:
- maximum support gap;
- maximum penetration;
- maximum planted-point drift;
- permitted slope/normal deviation;
- sample locations and interval;
- whether values are instantaneous, peak, or averaged.

There is no universal millimetre threshold for every body plan and scale. Thresholds must be chosen from project requirements and declared before testing. Do not relax them after observing failure.

If thresholds are absent, qualitative inspection may be reported, but quantitative contact certification is `BLOCKED`. If physical scale is unknown but world-unit tolerances are declared, geometric contact validation may still PASS; only physical-scale certification remains `NOT_TESTED`.

## 11. EVIDENCE AND FAILURE CLASSIFICATION

Record:
- character/environment IDs and source hashes;
- provider identity/version;
- sampled surface points and normals;
- contact points and root transforms;
- bounds and scale reference;
- gap, penetration, and drift in world and normalized units;
- close and contextual screenshots;
- runtime errors and reset/replay evidence.

Failure labels:
- `CHARACTER_ORIGIN_ERROR`
- `CHARACTER_BOUNDS_ERROR`
- `CHARACTER_CONTACT_PROFILE_ERROR`
- `ENVIRONMENT_SURFACE_DATA_ERROR`
- `ENVIRONMENT_SCALE_OR_TRANSFORM_ERROR`
- `GROUNDING_SOLVER_ERROR`
- `ANIMATION_CONTACT_ERROR`
- `CAMERA_VALIDATION_GAP`
- `SHADOW_OR_RENDERING_ILLUSION`
- `CONTACT_TOLERANCE_UNDEFINED`

## 12. CHANGE CONTROL AND STOP CONDITIONS

Inspect actual sources before assigning root cause. Preserve canonical assets and adapt at integration boundaries. Patch the smallest responsible layer. Never claim visual/runtime PASS without execution and inspection.

Missing surface provider means `BLOCKED`/`NOT_TESTED`, not PASS. Unknown physical scale does not block world-unit geometric checks. Missing numeric tolerances block quantitative certification, not all qualitative review.

### Integration finish line

Stop when:
1. character and environment profiles are documented;
2. provider returns valid world-space samples;
3. declared contact tests are complete;
4. camera exposes contact and context;
5. tolerances and measurements are recorded;
6. failures are assigned to responsible layers;
7. no unresolved critical defect remains for the declared integration.

Do not extend the test matrix beyond declared targets/actions without a specific failure or changed requirement.

**Invariant:** The character declares how it contacts the world; the environment declares where support exists; the scene reconciles them. Geometric contact may be certified in project units without pretending an unknown physical scale is known.
