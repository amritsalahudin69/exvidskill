# TSA R2 — Motion authority and profile routing

**Status:** Reconciliation candidate — documentation-level routing; no runtime certification or blanket profile adoption.

## Required reading

- [Universal Motion and Animation v1.1.0](../execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md) — normative shared semantic baseline when adopted by the project. Its location under execution does not transfer ownership of character geometry or rig to execution.
- [Procedural humanoid articulation v1.2](profiles/HUMANOID_PROCEDURAL_ARTICULATION_PROFILE_v1.2.md) — byte-preserved R1 source, conditional implementation profile.
- [Spatial and Ground Contact v1.1.0](04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md) — world and support/contact authority when adopted.
- [Cross-contract matrix](05_CROSS_CONTRACT_MATRIX_AND_FINISH_LINE.md) — ownership and targeted acceptance.

The former Build Character path 03_CHARACTER_MOTION_CONTRACT_v1.1.0.md is a compatibility pointer, not a second universal contract. Do not interpret its filename as the profile version. The actual v1.2 source has been preserved under profiles/.

## Authority

| Layer | Owns | Does not own |
| --- | --- | --- |
| Build Character / actual canonical asset | Geometry, identity, body plan, rig, neutral transforms, adapter capabilities and contact points | Scene placement, camera or another character's rig |
| Shared motion engine | Action semantics, tempo, state/transitions, coherent evaluation and lifecycle | Canonical model reconstruction or universal anatomy |
| Character motion adapter | Mapping semantics to actual rig, local joint constraints and declared action motion | Duplicating scene placement or independently driving another animation clock |
| Execution / scene integration | Action selection, approved cues, world trajectory when selected policy assigns it, interaction and synchronization | Silent rig rebuild or applying root trajectory twice |
| Scene-production, if separately available | Scene implementation, renderer binding, camera/runtime coordination | Override of canonical character authority |
| Environment / spatial provider | Walkable surface and contact queries via real compatible interfaces | Character articulation or invented ground samples |

A single owner applies each world/root motion channel per action. Select IN_PLACE, ROOT_MOTION_INCLUDED or ROOT_MOTION_SEPARATED under the universal contract; document the actual transform spaces, action-local offsets, initial world transform, support queries and trajectory owner. Local pose evaluation must not reset scene-owned placement to origin. If a trajectory is included or exposed separately, do not also integrate it independently in the scene. Resolve ownership before blending or switching actions.

## Profile activation

Use the v1.2 profile only when the actual canonical rig has the compatible procedural humanoid topology (pelvis hub with torso and both leg chains) and the project explicitly selects or has already adopted this profile. Existing project contracts take priority. Do not force this topology on quadrupeds, rigid characters, wheel-based characters, block characters or skinned rigs with incompatible hierarchies. Do not rebuild a canonical rig solely to match this reference.

For a matching profile preserve the anti-dislocation rule: pelvis, torso and leg motion remain coherent in a single kinematic hierarchy, and the world/root trajectory and local compression operate on distinct declared channels. For different rigs, preserve the equivalent integrity and ownership invariants via the actual joint/bone map.

The old profile's 0.560 m pelvis height, 0.54 m jump height, 0.35 m dodge, 1 s action duration and ±0.001 m neutral contact tolerance describe its reference geometry and timing. They are not universal defaults. Establish scale, neutral transforms, support points, action timing and tolerances from the actual asset and approved brief.

## Known reference-code limitations (not runtime findings)

The preserved v1.2 text is illustrative, not a complete engine. Its jump code uses a sinusoidal height curve, not a physical parabola; it does not demonstrate a full reset of prior action channels on each evaluation, nor a continuity blend between the phase poses. The root reset examples assume a local origin and can erase scene placement if applied directly to a scene-owned transform. A fixed pelvis offset or knee angle alone does not prove sole contact. Validate from actual transformed support geometry, not from assumed constants. The profile is not certified and no existing engine is replaced here.

## Conformance plan

1. Audit actual rig topology, source hash and applicable motion requirements.
2. Identify existing shared engine and adapter; REUSE, EXTEND or BUILD only after inspecting relevant source.
3. Declare body plan, supported/unsupported/not-applicable actions, scale, contact profile, root policy and owner.
4. Select compatible profile only when needed. Preserve canonical source.
5. Inspect neutral pose, hip continuity, planted/swing/airborne phases, landing recovery, action transitions and repeat/reset. Verify same initial state and timestamp produce the same pose within declared thresholds.
6. Test nonzero world placement, seek forwards/backwards, different frame rates, phase boundaries and repeated actions without duplicate displacement. Verify contact against actual environment support where applicable.
7. Use universal Level E, C and S evidence separately. No inherited PASS; documentation routing does not certify runtime or visual behavior.

Block a required action when the existing rig or adopted contracts conflict and an adapter cannot preserve the requested behavior. Do not silently substitute a profile or loosen contact thresholds.
