# TSA — UNIVERSAL THREE.JS TO GLB EXPORT CONTRACT

**Contract ID:** `TSA-THREEJS-TO-GLB`  
**Version:** `1.0.0`  
**Status:** Draft for TSA adoption  
**Applies to:** Three.js `Object3D`, `Group`, `Scene`, `Mesh`, `SkinnedMesh`, skeletons, morph targets, and animation clips exported to `.glb`  
**Export modes:** `STATIC_ASSET` and `ANIMATED_ASSET`  
**Companion contracts (packaged candidates; adoption and compatibility unverified):**
- `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md`
- `04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md`

**Historical compatibility baseline:** The draft was authored against TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md and TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0.md. These old revisions are not bundled. The references above locate the newer packaged documents only; they do not establish compatibility or adopt either revision. Before using this export contract, obtain the approved binding and reconcile its import/export and spatial acceptance rules. Otherwise report BLOCKED.

---

## 0. PURPOSE

This contract defines a source-first, non-destructive, evidence-based workflow for exporting assets authored or assembled in Three.js into the binary glTF format (`.glb`).

It is the reverse-direction companion to the original import baseline identified above. Compatibility with the newer packaged native-construction contract must be established separately.

The goal is to produce reusable GLB assets that can be loaded by Three.js, Blender, and other glTF-compatible tools while preserving supported geometry, materials, textures, hierarchy, transforms, skinning, morph targets, and animation.

A successful file write is not proof of a correct export. The exported GLB MUST be parsed again, loaded in a clean Three.js runtime, and validated against the source according to the selected mode.

## 1. SCOPE AND NON-GOALS

### 1.1 In scope

- Export of a selected Three.js asset root or explicitly selected scene.
- Static asset export.
- Animated asset export.
- Geometry, material, texture, hierarchy, transform, skeleton, skinning, morph-target, and supported animation export.
- Spatial metadata and ground-contact interoperability.
- GLB inspection, round-trip loading, visual comparison, and evidence reporting.
- Optional TSA sidecar metadata.

### 1.2 Out of scope

- Reconstructing geometry from screenshots or rendered pixels.
- Replacing source geometry with approximate primitives.
- Exporting Three.js JavaScript behavior as if it were native GLB functionality.
- Guaranteeing support for arbitrary custom shaders, physics, collision solvers, event systems, procedural generators, or application logic.
- Treating a screenshot, canvas capture, or video as a 3D asset.
- Modifying or overwriting canonical source assets.

### 1.3 Format boundary

GLB/glTF is an interchange format for 3D scene data. It is not a container for the complete Three.js application.

The following are not automatically portable merely because they exist in a Three.js scene:

- JavaScript callbacks and `update()` functions;
- custom interaction logic and event listeners;
- physics simulation state and collision response;
- custom shader code and arbitrary render-pipeline effects;
- procedural geometry generation logic;
- custom constraints or runtime solvers;
- audio, application UI, and host-scene lifecycle.

Where a feature cannot be represented by glTF, the exporter MUST either omit it with an explicit report or convert its evaluated result into a supported representation through an authorized, documented bake.

## 2. CORE TSA PRINCIPLES

1. **Source-first:** inspect the actual Three.js object tree and its dependencies before export.
2. **Preserve, do not rebuild:** export the actual source geometry and supported scene data; do not recreate the asset from its appearance.
3. **Non-destructive:** the original Three.js scene, canonical asset, and source files remain unchanged.
4. **Export to a new path:** never overwrite the source or canonical asset.
5. **Explicit mode:** every export MUST declare `STATIC_ASSET` or `ANIMATED_ASSET`.
6. **No silent loss:** unsupported or omitted features MUST be listed.
7. **Spatial compatibility:** preserve and declare the conventions required by the Spatial & Ground Contact Contract.
8. **Evidence-based:** distinguish inspected, exported, parsed, runtime-loaded, and visually validated states.
9. **Round-trip required:** re-import the exported GLB in a clean runtime before claiming PASS.
10. **Reversible adaptation:** any conversion, baking, root wrapper, or metadata normalization must be documented and reproducible.
11. **No false equivalence:** a GLB export does not mean the original Three.js behavior has been preserved.
12. **Minimal scope:** export only the requested asset root or scene content; do not include unrelated host runtime objects.

## 3. SOURCE AUTHORITY AND EVIDENCE LABELS

Resolve conflicts in this order:

1. Explicit current user instruction.
2. Actual Three.js source scene/object hierarchy and canonical source assets.
3. Asset-specific metadata and project requirements.
4. `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0.md`.
5. `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md`.
6. Conservative inference, clearly labelled.

Use these evidence labels:

- `SOURCE_VERIFIED` — confirmed from the actual Three.js source objects/data.
- `EXPORT_VERIFIED` — confirmed by inspecting the written GLB.
- `ROUNDTRIP_VERIFIED` — confirmed after loading the GLB into a clean runtime.
- `RUNTIME_VERIFIED` — confirmed in the target runtime.
- `VISUAL_VERIFIED` — rendered result actually inspected.
- `INFERRED` — reasoned but not directly verified.
- `PROPOSED` — introduced implementation choice.
- `UNKNOWN` — cannot be established.
- `NOT_TESTED` — check was not run.

Do not promote `INFERRED`, `PROPOSED`, `UNKNOWN`, or `NOT_TESTED` to a verified status.

## 4. SOURCE AUDIT — THREE.JS INPUT

Before export, identify the exact export root and inspect only its dependency cone.

Record:

- source project and file path;
- selected root object name and type;
- Three.js version;
- exporter version/path;
- object count and hierarchy;
- mesh and primitive count;
- geometry types and vertex attributes;
- material types and texture dependencies;
- visibility and render order where relevant;
- local transforms and world transforms;
- parent relationships and meaningful pivots;
- instancing (`InstancedMesh`) and batching;
- skeletons, bones, skin attributes, bind matrices;
- morph targets and influence state;
- available `AnimationClip` objects and their tracks;
- runtime-generated or procedurally modified geometry;
- custom shaders, uniforms, callbacks, and external behavior;
- actual bounds and spatial/contact metadata;
- resources shared with objects outside the export root.

The export root MUST be explicit. Do not export the entire host `Scene` by default if it contains cameras, lights, helpers, debug meshes, controls, floor grids, UI proxies, or unrelated assets.

### 4.1 Source integrity snapshot

Before export, capture a source integrity snapshot sufficient to detect accidental mutation:

- hierarchy names and parent relationships;
- object transforms;
- geometry identity or stable geometry fingerprints where practical;
- material assignments;
- skeleton/bind-pose references where applicable;
- animation clip names and durations;
- source file hashes when source files exist.

After export, verify that the source scene remains unchanged. If exporter processing mutates source data, treat this as a failure and correct the workflow using clones or a reversible export copy.

## 5. EXPORT MODES

Every export MUST select exactly one primary mode. A project may create two separate outputs from the same source, one per mode, but MUST NOT blur their acceptance criteria.

### 5.1 Mode A — `STATIC_ASSET`

Purpose: export a reusable asset without animation playback.

Expected content, where supported:

- mesh geometry and attributes;
- materials and textures;
- object hierarchy and names;
- local transforms and pivots;
- static cameras/lights only when explicitly requested and supported;
- spatial metadata and contact profile.

Animation clips are not required in this mode. If clips are intentionally excluded, record them as `OMITTED_BY_MODE`, not as lost source data.

#### 5.1.1 Static pose policy

The export MUST declare one of these pose policies:

- `REST_OR_BIND_POSE` — export the original rest/bind state.
- `CURRENT_TRANSFORM_STATE` — export current object transforms at the capture time.
- `CURRENT_DEFORMED_POSE_BAKED` — export the currently evaluated deformed mesh as static geometry, without promising an editable skeleton or future animation.

A posed `SkinnedMesh` MUST NOT be assumed to retain its visible current pose when exported without animation. If the intended output is a frozen deformed pose, the evaluated deformation MUST be baked into static geometry using a non-destructive export copy, then verified after round-trip.

If the source is procedural, capture only the evaluated geometry state. The procedural generator itself is not part of the GLB unless separately represented through supported data.

#### 5.1.2 Static mode acceptance

- Exported GLB parses successfully.
- Expected visible meshes and materials exist.
- Hierarchy and transforms meet the preservation requirements.
- The selected pose policy is visibly correct after re-import.
- No animation is claimed unless clips are actually included and tested.
- Spatial metadata is available in the GLB extras and/or TSA sidecar.

### 5.2 Mode B — `ANIMATED_ASSET`

Purpose: export a reusable animated asset with supported skeleton, skinning, morph targets, and animation clips.

Expected content, where present and supported:

- mesh geometry and attributes;
- skeleton and bone hierarchy;
- skin weights and bind data;
- morph targets and supported morph animation;
- one or more named animation clips;
- translation, rotation, scale, and morph-weight tracks;
- hierarchy and transforms;
- spatial/contact metadata and animation contact policy.

#### 5.2.1 Animation source requirements

For every intended clip, record:

- stable clip name;
- duration;
- time range;
- target nodes/bones/morph targets;
- track names and property paths;
- intended playback mode (`loop`, `once`, or documented custom);
- intended root-motion policy;
- contact phases (`planted`, `locomotion`, `airborne`, `free-moving`) where applicable;
- reset/neutral-pose expectation.

Only actual supported `AnimationClip` data may be passed to the exporter as animation. Do not claim that arbitrary per-frame JavaScript mutations are automatically captured.

#### 5.2.2 Baking runtime-driven motion

When motion exists only in a custom `update(deltaSeconds, time)` loop:

1. Identify the exact source of motion and all affected nodes.
2. Define deterministic sampling times and a fixed sampling interval or explicit key times.
3. Evaluate from a reproducible initial state for every sample.
4. Capture the required node transforms and morph weights.
5. Construct supported animation tracks / `AnimationClip` data, or bake evaluated deformation when appropriate.
6. Export through the GLB exporter.
7. Re-import and play the exported clip independently of the original application code.
8. Compare timing, pose, trajectory, and contact behavior against the source.

Do not sample from accumulated wall-clock runtime without a deterministic reset. Do not silently reduce frame rate or omit secondary motion. Record sampling interval, duration, and any reduction.

#### 5.2.3 Root motion

Declare exactly one root-motion policy per clip:

- `IN_PLACE` — character locomotion is represented by limb/body animation; the host controls world translation.
- `ROOT_MOTION_INCLUDED` — root translation/rotation is part of the clip.
- `ROOT_MOTION_SEPARATED` — root trajectory is exported separately or represented through a documented track/data channel.

Avoid double movement. If root motion is included, the host must not independently apply the same trajectory.

#### 5.2.4 Animated mode acceptance

- Skeleton and skinning load correctly where present.
- Bone names and parent relationships remain usable.
- Each required clip exists with the expected name and duration.
- Clips play in a clean runtime using a new `AnimationMixer`.
- Reset and repeated playback are deterministic within the declared tolerance.
- Morph targets and their animation work where present.
- Root motion follows the declared policy.
- Planted/locomotion/airborne contact behavior is checked where relevant.
- No clip is claimed PASS solely because it appears in the exporter's output list.

## 6. THREE.JS EXPORT IMPLEMENTATION

Use the official `GLTFExporter` compatible with the project's installed Three.js version:

```js
import { GLTFExporter } from
  'three/addons/exporters/GLTFExporter.js';

const exporter = new GLTFExporter();

exporter.parse(
  exportRoot,
  (result) => {
    // With binary: true, result is an ArrayBuffer.
    const blob = new Blob(
      [result],
      { type: 'model/gltf-binary' }
    );

    // Save blob to a new .glb path.
  },
  (error) => {
    // Report the actual export failure.
  },
  {
    binary: true,
    // Include actual AnimationClip objects for Animated Asset mode.
    // animations: clips
  }
);
```

This is an implementation pattern, not a complete production exporter. The exact options MUST be checked against the installed Three.js version. Do not copy unsupported options from another version.

### 6.1 Export root preparation

- Export a dedicated root/group, not the host scene by accident.
- Update world matrices before calculating bounds or capturing transforms.
- Ensure intended objects are visible to the exporter; if `onlyVisible` is used, document its effect.
- Exclude debug helpers, editor controls, floor grids, UI elements, and unrelated host objects.
- Preserve meaningful parent-child relationships.
- Do not flatten hierarchy merely to make export easier.
- Do not mutate canonical source objects to prepare the export.
- Use cloned/export-only data for baking, material conversion, or temporary normalization.
- Keep source and export roots distinguishable.

### 6.2 Export errors

The exporter error callback and browser-level errors MUST be captured. A download prompt or created file is not enough to establish success.

If export fails:
- record the actual exception and affected object/feature;
- classify the failure;
- do not silently skip the failed object;
- stop if required geometry, materials, rigging, or clips are missing.

## 7. PRESERVATION REQUIREMENTS

### 7.1 Geometry

Preserve, where supported:

- positions and topology;
- normals and tangents where required;
- UV sets;
- vertex colors;
- indices;
- skin indices and weights;
- morph target data;
- mesh separation and meaningful object identity.

Do not merge, decimate, retopologize, simplify, or alter geometry unless explicitly authorized or technically required. Record every such change.

### 7.2 Materials and textures

Preserve supported glTF PBR material data, including:

- base color;
- metallic and roughness;
- normal, emissive, and occlusion maps;
- alpha mode and transparency;
- double-sided behavior;
- texture image data and UV mapping;
- color-space interpretation.

Three.js custom shader materials and non-standard render effects may not map to glTF PBR. They MUST be disclosed. A bake or material conversion is an adaptation, not exact preservation.

Texture dependencies MUST be embedded in the GLB where practical for a portable single-file asset. If any external dependency remains, document it and provide the required files/paths. Verify the GLB with no accidental dependency on the original development server.

### 7.3 Hierarchy and transforms

Preserve:

- meaningful node names;
- parent-child hierarchy;
- local transforms;
- stable pivots/origins where representable;
- asset root identity;
- separate mesh objects where semantically meaningful.

Do not silently apply transforms to geometry or change root origin. If an export-only wrapper is needed for axis or origin adaptation, document its exact transform and preserve the canonical internal geometry.

### 7.4 Instancing and unsupported object types

Audit `InstancedMesh`, lines, points, sprites, helper objects, and custom object subclasses. Do not assume all Three.js object types map to glTF. If unsupported:
- identify the affected objects;
- propose the smallest conversion to supported glTF primitives;
- perform it only when authorized by scope;
- record whether identity, instancing, or appearance changed.

## 8. SPATIAL AND GROUND-CONTACT INTEROPERABILITY

This section MUST remain compatible with `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0.md`. It supplements that contract; it does not redefine or weaken it.

### 8.1 Shared world convention

The export and metadata MUST preserve or explicitly declare:

- up axis: `+Y`;
- ground plane: `X/Z`;
- coordinate handedness: Three.js default right-handed coordinates;
- project-defined units and their real-world interpretation;
- actual forward axis (do not assume `-Z`);
- asset root and root transform;
- local origin meaning.

Do not silently convert axes, rotate internal geometry, or rescale the asset. Any required coordinate adaptation MUST be applied at a documented export/integration boundary and verified after round-trip.

glTF uses a right-handed coordinate system with `+Y` up. Verify the actual exported result and avoid applying a second conversion in the receiving application.

### 8.2 Bounds

Record both:

- `localBounds`: bounds in the asset's declared local space;
- `worldBounds`: bounds after all parent transforms are applied in the evaluated source scene.

Bounds MUST be computed from actual visible geometry, not guessed dimensions or raw untransformed vertex accessor ranges. For skinned/morphed assets, state whether bounds represent bind pose, current evaluated pose, or a conservative animation envelope.

The receiving Three.js runtime MUST recompute bounds after loading and applying the complete root/parent transform. Do not use raw POSITION accessor bounds as a substitute for evaluated world-space bounds.

### 8.3 Ground-contact profile

For grounded characters, preserve or provide:

- `contactMode`;
- `groundContact`;
- `contactProbes` where required;
- `rootToContactOffset`;
- `animationContactPolicy`;
- support-plane definition;
- relevant animation phases.

The root origin MUST NOT be assumed to be the foot/base point. The source contract's origin and contact semantics must be retained.

For environments, distinguish actual walkable surfaces from decorative floor meshes. This export contract does not infer collision geometry from visible geometry. Surface-provider data and collision behavior may require a separate companion asset or sidecar representation.

### 8.4 Animation contact

For animated characters, contact metadata MUST identify whether a clip is planted, locomotion, airborne, or free-moving. If contact is not authored or cannot be reliably derived, mark it `UNKNOWN` rather than inventing foot contact points.

The receiving scene remains responsible for grounding, surface sampling, collision response, and world placement. GLB export does not embed the TSA grounding solver.

## 9. TSA METADATA AND SIDECAR

Use glTF node/scene `extras` for compact metadata when supported by the exporter. Because exporter and importer handling of custom metadata can vary, a TSA sidecar JSON is REQUIRED for production exports that depend on spatial/contact semantics or detailed animation metadata.

Recommended companion name:

`<asset-name>.tsa.json`

The sidecar MUST identify the exact GLB filename and SHA-256 hash so that metadata cannot silently drift to a different asset.

### 9.1 Minimum manifest

```json
{
  "contract": "TSA-THREEJS-TO-GLB",
  "contractVersion": "1.0.0",
  "asset": {
    "id": "stable-asset-id",
    "file": "character.glb",
    "sha256": "actual-export-hash",
    "exportMode": "STATIC_ASSET",
    "sourceProject": "project/path",
    "sourceRoot": "CharacterRoot",
    "threeVersion": "actual-version",
    "exporterVersion": "actual-version"
  },
  "spatial": {
    "upAxis": "+Y",
    "groundPlane": ["X", "Z"],
    "handedness": "right-handed",
    "units": "project-defined-unit",
    "unitScaleMeaning": "declare real-world interpretation",
    "forwardAxis": "declare-actual-axis",
    "localOrigin": "declare-physical-meaning",
    "localBounds": null,
    "worldBounds": null,
    "contactMode": "grounded",
    "groundContact": null,
    "contactProbes": [],
    "rootToContactOffset": null,
    "animationContactPolicy": "not-applicable"
  },
  "animation": {
    "clips": [],
    "rootMotionPolicy": "not-applicable"
  },
  "preservation": {
    "geometry": "verified-or-status",
    "materials": "verified-or-status",
    "textures": "verified-or-status",
    "hierarchy": "verified-or-status",
    "skinning": "verified-or-not-applicable",
    "morphTargets": "verified-or-not-applicable",
    "animation": "verified-or-not-applicable",
    "knownLosses": []
  }
}
```

The sample is a schema guide, not valid production evidence. Replace every placeholder with inspected values. Use `null`, `UNKNOWN`, or `NOT_APPLICABLE` when appropriate. Never invent hashes, dimensions, axes, or contact values.

### 9.2 Metadata authority

- The GLB is authoritative for exported geometry, materials, nodes, skins, morph targets, and clips.
- The `.tsa.json` sidecar is authoritative for TSA spatial/contact semantics and detailed production evidence.
- If GLB extras and sidecar conflict, report the conflict and resolve it explicitly; do not silently choose one.
- The sidecar hash MUST match the final GLB bytes.

## 10. ROUND-TRIP VALIDATION

Every production export MUST complete the following pipeline:

`Three.js source → GLTFExporter → GLB file → GLTFLoader in clean runtime → inspection → visual comparison`

The clean runtime MUST NOT depend on the original in-memory source scene or its JavaScript update loop.

### 10.1 Structural validation

- [ ] GLB exists at the intended new path.
- [ ] File size is non-zero and file parses as GLB.
- [ ] Scene/node hierarchy is present.
- [ ] Expected mesh and primitive counts are present or explained.
- [ ] Required vertex attributes exist.
- [ ] Materials and texture images resolve.
- [ ] Node names and parent relationships are checked.
- [ ] Transforms and asset root are checked.
- [ ] Skin/skeleton data is checked where present.
- [ ] Morph targets are checked where present.
- [ ] Animation clips and tracks are checked where required.
- [ ] Sidecar JSON parses and its GLB hash matches.

### 10.2 Runtime validation

- [ ] Load with compatible `GLTFLoader` in a clean Three.js scene.
- [ ] Wait for the actual loader completion.
- [ ] Confirm all required meshes and materials are available.
- [ ] Confirm no missing texture/network dependencies.
- [ ] Confirm no fatal console/page errors.
- [ ] Confirm the asset can be added, transformed, removed, and re-added.
- [ ] Confirm disposal releases only asset-owned resources.

### 10.3 Visual validation

Inspect at minimum:

- front view;
- side view;
- three-quarter view;
- full asset view;
- close-up of important geometry/material details;
- ground-contact close-up for grounded assets;
- actual animation poses for animated assets.

Compare source and re-imported GLB at equivalent camera, lighting, pose, and scale. A different preview light rig MUST NOT be mistaken for a geometry/material export failure.

### 10.4 Static mode validation

- [ ] The declared static pose policy is correct.
- [ ] No unintended animation dependency remains.
- [ ] Frozen deformed pose is actually baked if requested.
- [ ] Bounds and support points match the exported static result.

### 10.5 Animated mode validation

- [ ] All required clips are present.
- [ ] Clip names and durations match the manifest.
- [ ] Each clip plays in a new `AnimationMixer`.
- [ ] Loop/one-shot behavior is correct.
- [ ] Reset/replay is deterministic within declared tolerance.
- [ ] Root motion is not doubled or omitted.
- [ ] Skinning and morph animation work.
- [ ] Ground-contact phases are visually checked where applicable.

### 10.6 Comparison tolerances

The project MUST declare comparison tolerances appropriate to the asset. Do not invent a universal numeric tolerance for every model.

At minimum compare:
- object/node counts and names where required;
- transformed bounds;
- key landmark positions;
- material/texture presence;
- clip duration and sampled key poses;
- contact-point positions for grounded assets.

If a numeric tolerance is not specified, report the comparison as qualitative and do not claim exact equivalence.

## 11. FAILURE CLASSIFICATION

Use one or more relevant labels:

- `EXPORT_ROOT_SELECTION_ERROR`
- `EXPORTER_VERSION_OR_DEPENDENCY_ERROR`
- `GLB_WRITE_FAILURE`
- `GLB_PARSE_FAILURE`
- `GEOMETRY_EXPORT_LOSS`
- `ATTRIBUTE_OR_UV_EXPORT_LOSS`
- `MATERIAL_OR_TEXTURE_EXPORT_LOSS`
- `HIERARCHY_OR_TRANSFORM_MISMATCH`
- `INSTANCING_OR_OBJECT_TYPE_UNSUPPORTED`
- `SKELETON_OR_SKINNING_EXPORT_FAILURE`
- `MORPH_TARGET_EXPORT_FAILURE`
- `ANIMATION_CLIP_MISSING`
- `ANIMATION_TRACK_OR_TIMING_MISMATCH`
- `PROCEDURAL_MOTION_NOT_BAKED`
- `STATIC_POSE_NOT_BAKED`
- `ROOT_MOTION_POLICY_MISMATCH`
- `AXIS_OR_UNIT_MISMATCH`
- `BOUNDS_OR_ORIGIN_MISMATCH`
- `GROUND_CONTACT_METADATA_MISSING`
- `GROUND_CONTACT_BEHAVIOR_MISMATCH`
- `SIDECAR_HASH_OR_METADATA_MISMATCH`
- `ROUNDTRIP_RUNTIME_FAILURE`
- `VISUAL_MISMATCH`
- `RESOURCE_OWNERSHIP_OR_DISPOSAL_FAILURE`

For each failure, record symptom, evidence, responsible layer, impact, and smallest corrective action.

## 12. CHANGE CONTROL AND STOP CONDITIONS

- Preserve the original Three.js scene and canonical source assets.
- Export to a new file path; never overwrite source assets.
- Do not rebuild geometry to work around an exporter issue.
- Do not bake, flatten, merge, simplify, or alter materials without an explicit requirement and a documented export-only process.
- Do not change root origin, axes, or scale silently.
- Do not add unsupported exporter options without checking the installed Three.js version.
- Do not silently omit failed meshes, materials, clips, or dependencies.
- Keep modifications inside the requested asset/export dependency cone.
- Preserve unrelated worktree changes.
- Stop and report `BLOCKED` if required data cannot be represented without an unapproved destructive change.
- If browser/runtime validation is unavailable, mark the relevant gates `NOT_TESTED` or `BLOCKED`; do not claim PASS.

## 13. REQUIRED AGENT EXECUTION REPORT

### Before export

1. selected mode: `STATIC_ASSET` or `ANIMATED_ASSET`;
2. exact export root and source project;
3. Three.js and exporter versions;
4. source inventory and actual dependencies;
5. geometry/material/hierarchy/rig/animation findings;
6. axes, units, bounds, origin, and contact findings;
7. unsupported features and planned omissions/bakes;
8. exact output paths;
9. source-integrity strategy.

### After export

1. final status: `PASS`, `PARTIAL`, `FAIL`, or `BLOCKED`;
2. exact GLB and sidecar paths;
3. export mode and pose policy;
4. exporter and Three.js versions;
5. structural inspection results;
6. preservation results and known losses;
7. round-trip loader results;
8. visual and spatial/contact validation evidence;
9. animation clip results where applicable;
10. source integrity result;
11. untested/blocked checks;
12. smallest useful next step.

Keep the report concise and evidence-based. Do not report an export as complete when only the download/file-write step succeeded.

## 14. COMPATIBILITY WITH THE TWO COMPANION CONTRACTS

### 14.1 Compatibility with `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md`

This contract is the reverse-direction companion. The pair forms a round-trip workflow:

1. Three.js source → GLB using this contract.
2. GLB → Three.js using the companion import contract.
3. Compare the re-imported result against the original Three.js source.

The import contract remains authoritative for GLB loading, preservation during import, host-scene ownership, loader readiness, and runtime adapter behavior. This export contract governs only the Three.js-to-GLB direction.

Neither contract overrides the other. If a feature cannot be represented in GLB, the limitation MUST be recorded at export and remain visible during later import/integration.

### 14.2 Compatibility with `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0.md`

The Spatial & Ground Contact Contract remains authoritative for:

- `+Y` up and `X/Z` ground plane;
- Three.js right-handed world convention;
- project-declared units;
- explicit forward axis;
- root-origin meaning;
- actual visible-geometry bounds;
- contact mode and support/contact profile;
- environment walkable-surface data;
- grounding and multi-point support responsibilities;
- camera and combined character/environment contact validation.

This export contract MUST carry those declarations forward. It MUST NOT invent contact points, assume root origin equals feet/base, infer walkability from decorative geometry, or embed the scene's grounding solver into the character asset.

### 14.3 Round-trip compatibility invariant

A valid TSA asset should be usable in both directions:

`Three.js → GLB → Three.js`

The result is considered round-trip compatible only for the features explicitly marked supported and verified. Exact byte equality is not expected; semantic and visual preservation is evaluated against declared tolerances.

---

## FINAL TSA INVARIANTS

1. Both `STATIC_ASSET` and `ANIMATED_ASSET` modes are supported.
2. The source Three.js scene and canonical assets remain untouched.
3. Exported GLB is a new derived artifact.
4. Geometry, materials, textures, hierarchy, rigging, morph targets, and supported clips are preserved where representable.
5. Runtime JavaScript behavior is never falsely claimed as GLB content.
6. Custom/procedural motion requires explicit baking to supported tracks or evaluated geometry.
7. Static skinned poses require an explicit pose policy; current deformation is not assumed to survive without baking.
8. Spatial axes, units, origins, bounds, and contact metadata remain compatible with the TSA Spatial & Ground Contact Contract.
9. A TSA sidecar binds metadata to the exact GLB hash for production assets.
10. Export success alone is not PASS; structural, round-trip, visual, and applicable spatial/animation gates are required.
11. Unsupported features, omissions, and adaptations are always disclosed.
12. The reverse-direction import contract remains independently authoritative for GLB → Three.js.
