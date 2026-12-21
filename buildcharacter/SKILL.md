---
name: buildcharacter
description: Construct, audit, convert, or integrate canonical character assets and their rig, articulation, motion, spatial contact, and export capabilities; use for character source preservation, native Three.js conversion, and character adapter work in a production project.
---

# Build Character

Own the reusable character and its declared capabilities, not the scene's story, camera, timeline, or renderer. Work from approved source material and actual project interfaces. This skill is contract-based guidance, not an automatic rigging engine or renderer.

## Select only relevant contracts

- Read [Motion authority](MOTION_AUTHORITY.md) for body plan, rig ownership, root policy and profile selection. Use [Universal Motion v1.1.0](../execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md) for adopted shared semantics; use the [v1.2 procedural humanoid profile](profiles/HUMANOID_PROCEDURAL_ARTICULATION_PROFILE_v1.2.md) only when compatible and explicitly selected/adopted. Do not impose humanoid geometry, fixed measurements or Three.js on an incompatible engine.
- Read [Spatial & Ground Contact](04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md) for adopted spatial/contact interfaces; inspect actual world coordinates and support geometry.
- For native Three.js conversion from actual GLB/glTF/BLEND source, read [native asset conversion](TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md). If this contract is selected, an asset viewer is not native construction. Verify actual geometry, hierarchy and materials rather than building a lookalike.
- For exporting Three.js to GLB, read [GLB export draft](TSA_UNIVERSAL_THREEJS_TO_GLB_CONTRACT_v1.0.0.md) only as proposed guidance unless explicitly adopted. Verify round-trip compatibility; do not assume current native/spatial revisions are approved companions.
- For master-document maintenance, read [migration guidance](00_README_AND_MIGRATION.md), [Web amendment](01_WEB_MASTER_v2.2.0_AMENDMENT.md), and [Agent amendment](02_AGENT_MASTER_v2.2.0_AMENDMENT.md). They are additive amendments, not complete masters. Obtain the actual expected baseline before changing it.
- Read [cross-contract matrix](05_CROSS_CONTRACT_MATRIX_AND_FINISH_LINE.md) for bounded acceptance. Use the [realistic production reference](MASTER%20PROMPT%20%E2%80%94%20REALISTIC%203D%20PRODUCTION.md) only when requested style and adopted contracts match. Film-specific reuse belongs to [Execution reuse routing](../execution/reuse/REUSE_AUTHORITY.md), not universal character construction.

## Workflow

1. Identify target project, approved character source, requested output and actual runtime. Record source path/hash where possible, existing asset identity, body plan, geometry, materials, hierarchy, rig and motion interfaces. If a critical input is absent, block or request it; do not invent canonical sources.
2. Inspect the relevant dependency cone and select REUSE, EXTEND or BUILD with evidence. Preserve the approved input; build or adapt only the missing capability.
3. Declare supported, unsupported and not-applicable actions, axes/units, root-origin, support points, adapter version and owner of each transform. Select exactly one applicable root-motion policy for each action. Preserve authored placement; do not apply root trajectory twice.
4. Bind the relevant contracts and actual engine interface. Invocation of this skill does not approve all bundled proposals or authorize a renderer migration. Respect explicit external engine and style choices. If the required implementation is unavailable, report BLOCKED.
5. Implement native output only when requested and supported. Review initialization, hierarchy, transforms, material ownership, deterministic pose/reset, transitions and resource lifecycle before runtime checks.
6. Validate source/build, shared engine (Level E if changed), character adapter (Level C), visual action readability and relevant scene/contact integration (Level S). Measure against declared tolerances; never infer readiness from syntax, a manifest or one screenshot.
7. Deliver actual artifact paths, run instructions, interfaces/capabilities, hashes where relevant, per-gate evidence, limitations and stop. Do not modify the skill package or promote contracts without explicit authorization.

For film/game/simulation integration hand off the character's canonical source, ownership, actual interfaces and verified capabilities to the [execution sibling](../execution/SKILL.md). Install both sibling packages together so relative paths remain valid. If the required sibling is unavailable, report the missing dependency rather than inventing motion semantics.
