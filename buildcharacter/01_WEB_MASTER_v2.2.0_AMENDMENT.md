# TSA — WEB CHARACTER MASTER v2.2.0 AMENDMENT

**Target:** Existing TSA Web Character Master (expected baseline v2.1.0; verify actual source version before applying).  
**Output:** Full Web Character Master v2.2.0.  
**Change type:** Additive amendment. Preserve every unaffected source section.

## A. Header and companion updates

Update the master version to `2.2.0` after confirming the source baseline. Add or align references to:

- `TSA_UNIVERSAL_CHARACTER_MOTION_AND_ANIMATION_CONTRACT_v1.1.0.md`
- `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md`
- the corresponding TSA Agent Character Master v2.2.0.

Preserve the existing document ID, purpose, source authority, and unrelated companion references. Do not remove GLB/Three.js conversion references where applicable.

## B. Replace or update the animation section

### Production role

Every character must declare one production role before construction:

- `MOTION_CAPABLE_CHARACTER` — expected to perform locomotion, actions, reactions, or scene interaction.
- `STATIC_CHARACTER_ASSET` — intentionally delivered without animation capability.
- `NON_GROUNDED_CHARACTER` — primary movement/contact is flying, floating, swimming, wall-attached, or another declared non-grounded mode.

For `MOTION_CAPABLE_CHARACTER`, motion capability is a construction requirement, not an optional enhancement deferred until scene production.

### Motion-capable construction requirements

The character build must establish:

1. an articulation map based on the actual body plan;
2. pivots, bones, deformers, morph targets, or procedural controls required by the declared action profile;
3. a reproducible neutral/rest pose;
4. a character-specific motion adapter compatible with Motion Contract v1.1.0;
5. exactly one declared owner for world/root translation per action;
6. spatial/contact metadata compatible with Spatial Contract v1.1.0;
7. deterministic update, reset, and disposal behavior.

Rig choice must follow source geometry and requested actions. Procedural, skeletal, and hybrid rigs are all valid. Do not force humanoid anatomy or identical skeletons onto different body plans.

A character must not be declared ready for walk/run/sprint merely because its root can translate. Grounded legged locomotion requires visible support/swing articulation, weight transfer, and propulsion appropriate to its body plan. Other body plans require their actual propulsion mechanism. Jump/landing require a coherent support-to-airborne-to-support sequence when applicable.

A `STATIC_CHARACTER_ASSET` is valid when explicitly requested or used only as a non-acting background/prop. It must not silently be treated as motion-capable.

## C. Add a production capability manifest

Every motion-capable character must publish a manifest containing actual values:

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
  "contactMode": "grounded | floating | flying | wallAttached | crawling | swimming | custom",
  "spatialProfileId": "ACTUAL_PROFILE_ID",
  "motionAdapterVersion": "ACTUAL_VERSION"
}
```

The manifest is a declaration, not proof of runtime success. Every declared supported action must map to actual controls and implementation. `NOT_APPLICABLE` requires a body-plan/role reason. It cannot conceal missing work.

## D. Add the universal motion adapter boundary

The character owns:
- canonical geometry, materials, identity, and visual hierarchy;
- its actual articulation and character-specific pose generation;
- its capability manifest and contact profile.

The shared motion engine owns:
- action semantics and state definitions;
- tempo-profile interpretation;
- reusable acceleration/deceleration and blending semantics;
- deterministic controller behavior.

The scene orchestrator owns:
- world trajectory and navigation/path decisions;
- environment queries and grounding coordination;
- camera, shot timing, scene interactions, and choreography.

A character adapter maps shared motion semantics to the actual character rig. It must not fork/duplicate the shared engine merely to accommodate a different character. It must not introduce a second root-translation owner.

Universal compatibility means shared semantics and adapter behavior, not identical skeletons or anatomy.

## E. Motion-ready by construction

For a motion-capable character, the requested action profile must be considered during hierarchy and rig construction. Do not finish an unarticulated static mesh and defer discovery of missing pivots until scene production.

Before construction is declared complete, inspect whether actual articulation can produce the declared actions. If not:
- add the smallest non-destructive articulation required;
- declare the action `NOT_APPLICABLE` with a valid body-plan reason;
- declare it `UNSUPPORTED` and block readiness if required; or
- report `BLOCKED` if the behavior would damage canonical identity or needs unapproved changes.

Do not create pivots for body parts that do not exist. Do not add rig complexity without a demonstrated action need.

## F. Conceptual HTML/runtime adapter interface

For motion-capable characters, the adapter exposes or maps equivalent behavior:

```js
const characterAdapter = {
  metadata,
  root,
  ready,
  capabilities,
  update(deltaSeconds, absoluteTime),
  playAction(actionId, options),
  setTempoProfile(profileId, overrides),
  getMotionState(),
  getBounds(),
  getContactProfile(),
  reset(),
  dispose()
};
```

This is a conceptual interface, not an instruction to add unsupported methods blindly. Inspect the existing canonical asset and use a thin adapter where possible. The character adapter must not own the scene render loop, camera, environment, or shared resources.

## G. Readiness reporting

Report these states separately:

- `CONSTRUCTION_READY` — hierarchy, articulation, manifest, adapter, spatial metadata, and lifecycle interface exist.
- `ENGINE_CERTIFIED` — shared motion engine passed its engine-level acceptance suite.
- `CHARACTER_MOTION_CONFORMANT` — this character's adapter/actions passed character-level conformance.
- `MOTION_VISUAL_VERIFIED` — requested actions were visually inspected.
- `SPATIAL_INTEGRATION_VERIFIED` — this character was tested against a named environment provider.
- `PRODUCTION_READY` — all states required for the declared production role and environment are satisfied.

Do not collapse these into one generic PASS.

## H. Change control

Preserve all unaffected source content, canonical identity, visual construction, standalone HTML, and lifecycle rules. This amendment does not certify any character or engine and does not authorize cast-wide propagation.
