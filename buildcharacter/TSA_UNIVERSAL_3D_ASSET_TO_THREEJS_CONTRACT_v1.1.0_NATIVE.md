# TSA — UNIVERSAL 3D ASSET TO NATIVE THREE.JS CONVERSION & INTEGRATION CONTRACT

**Contract ID:** TSA-3D-ASSET-TO-THREEJS  
**Version:** 1.1.0  
**Status:** Revised — native runtime mandatory  
**Supersedes:** `TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.0.0.md`  
**Applies to:** Existing `.glb`, `.gltf`, and `.blend` assets transformed into native Three.js scene construction  
**Companion:** `04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md` (current packaged reference; the original companion was TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0.md; verify project adoption and interoperability before use)  
**Separate from:** TSA Image-to-Three.js character reconstruction workflow

---

## 0. MANDATORY OBJECTIVE, OUTPUT, AND DEFINITIONS

**MANDATORY DEFAULT DELIVERABLE: `NATIVE_THREEJS_ASSET`.** Given an existing 3D asset, the agent MUST produce executable Three.js source that **constructs the asset's actual scene graph, geometry, materials, textures, transforms, and supported animation** without loading, decoding, embedding, fetching, or parsing a GLB/glTF/BLEND at runtime. The supplied model is **build-time input only**. Merely showing the original asset in a Three.js viewer does **not** satisfy this contract.

For this contract, **native Three.js** means:
- authored JavaScript/TypeScript that instantiates `THREE.Group`, `THREE.Mesh`/`THREE.SkinnedMesh`, `THREE.BufferGeometry`/`THREE.BufferAttribute`, Three.js material/texture objects, scene hierarchy and, where applicable, skeletons, morph targets and `THREE.AnimationClip` data;
- mesh attributes/indices and texture pixels may reside in separately generated **transparently documented** JS/JSON/typed-array/binary/image data files, read by a **dedicated generated-data adapter**; they MUST NOT be a disguised complete GLB/glTF, or interpreted through `GLTFLoader` or another scene-format importer;
- actual geometry reconstructed from the source's vertex/index/attribute data; **no lookalike primitive reconstruction**;
- a reusable asset factory independent of the viewer/camera/renderer, and a runnable demonstration HTML for acceptance.

**Prohibited by default:** `GLTFLoader`, `GLTFParser`, runtime `.glb`/`.gltf`/`.blend`, embedded Base64 GLB, `model-viewer`, `<model-viewer>`, `<iframe>` pointing to a viewer, fetching the model from a remote URL, scene imports disguised as JavaScript, or renaming a viewer to “native”. `ObjectLoader`/`SceneLoader` or third-party loaders cannot substitute for generated Three.js scene construction.

**Exception:** only if the user **explicitly** selects `GLB_VIEWER` in their current request may an independent viewer deliverable be produced; it MUST be labelled `GLB_VIEWER`, never `NATIVE_THREEJS_ASSET`. The agent MUST NOT silently change modes due to complexity, file size, unsupported features, or runtime limitations. If native conversion cannot be completed, report `BLOCKED` or `PARTIAL_NATIVE`, not `PASS`.

### 0.1 Non-goals and honest boundaries

Native Three.js does NOT imply hand-written geometric approximations, zero data files, or automatic walkability/collision. Exact appearance may depend on lighting, tone mapping, unsupported shader semantics, compressed texture codecs, and animation semantics. Preserve fidelity where feasible and document deviations. A browser that renders the output is not sufficient evidence if runtime still depends on GLB.

## 1. PRIORITY & SOURCE AUTHORITY

1. Explicit user instruction for **native** conversion takes precedence over optional viewer modes and previous v1.0.0 loader guidance.
2. The supplied actual `.glb`/`.gltf`/`.blend` is source of truth. Do not invent omitted structures.
3. Preserve geometry, materials, UV/texture, hierarchy, pivots, skin/animation where supported. Preserve original file byte-for-byte; generate derivatives separately.
4. Use minimum reversible, explainable adaptation and clear ownership: host owns renderer, camera, render loop; asset owns its root and its generated resources.
5. Separate source inspection from build output verification, runtime verification and visual comparison. Never claim visual PASS without an actual browser render comparison.
6. Never re-create original 3D shapes using approximate primitive meshes as a fallback. No silent decimation/merge/retopology, texture replacement, baking or loss.

## 2. INPUT AUDIT (REQUIRED BEFORE GENERATION)

### 2.1 `.glb` / `.gltf`

Inventory file/hash/byte length, glTF version and extensions, scenes/nodes, meshes/primitives, positions/normals/tangents, indices, vertex colors, UV sets, primitive modes, skin joints/inverse bind matrices, morph targets, animations/channels/interpolations, materials including PBR extensions, samplers, images and external resources, cameras/lights, transforms, coordinate convention, names, bounds and source credit/license. Record unsupported features and real-world unit uncertainty.

The agent MAY use an existing glTF parser/loader **only in the offline conversion process**, including Node-based tooling or Blender, to extract the source accurately. **Its generated browser runtime MUST NOT import or call a glTF loader.** Offline use of `GLTFLoader` does not by itself constitute conversion; native runtime construction is still mandatory.

### 2.2 `.blend`

Inspect in Blender where available: scenes, collections, evaluated geometry, material nodes, packed/external textures, armatures/actions/NLA, shape keys, constraints, drivers, geometry nodes, camera/render effects, units and axes. Use an offline GLB export as a **temporary intermediate** if justified; generated Three.js runtime MUST NOT load that intermediate. Never overwrite `.blend`. If Blender is unavailable, classify missing checks as `BLOCKED`; do not invent exports.

### 2.3 Source dependency policy

Copy/extract all required source textures into output in a browser-readable native format where feasible; preserve their association to UV/materials. Document missing dependencies and unsupported extensions. Never silently substitute generic materials or placeholder assets.

## 3. REQUIRED PIPELINE — SOURCE → NATIVE THREE.JS

**Pipeline is mandatory in this order; source inspection alone cannot satisfy any generation gate.**

1. **Inspect source:** record facts, hash and license; determine geometry and material formats.
2. **Extract offline:** decode indices/attributes to exact typed arrays; extract texture images and sampler metadata; capture node hierarchy, transforms, skins, morph targets, animation curve data and semantic material properties. Handle extensions or explicitly classify blockers.
3. **Generate construction code:** create real `THREE.BufferGeometry` with correctly typed attributes, `setIndex`, groups/draw ranges, material instances, textures, node transforms, parent-child connections, object names and reusable factory. Keep topology unchanged unless an explicitly documented browser-compatibility adaptation is necessary.
4. **Generate advanced features where present:** `THREE.Skeleton`/`SkinnedMesh`, joint bindings, morph attributes/influences and `AnimationClip`/tracks. Correctly map interpolation including STEP/LINEAR/CUBICSPLINE as supported, or report an exact limitation. No fabricated animation.
5. **Generate thin reusable module:** `createAsset()` returns asset root, metadata, `ready`, `getBounds()`, `getAnimations()`, supported `playAnimation`, `update`, `reset`, and asset-owned `dispose`; optional methods omitted or marked unsupported when legitimately absent. Module MUST NOT create renderer, global camera, unrelated UI, or another render loop.
6. **Generate demo HTML:** instantiate the exported factory in a true Three.js renderer; frame real bounds; orbit/zoom; show load/error state. This is a **demo for the native module**, NOT a GLB viewer. No runtime model importer.
7. **Verify independence:** physically rename/remove/block all GLB/glTF/BLEND source and intermediate files during the test; block `GLTFLoader` and any model URLs; demo and module MUST still construct and display original geometry/materials from generated native data.
8. **Compare:** verify source-vs-native inventory, transforms/bounds, representative object IDs/material maps, and browser views including full, three-quarter, top/front as relevant; retain evidence and report deviations.

**Alternative data representation:** generated `geometry-data.js`, `.json`, `.bin`, and extracted `.png`/`.jpg`/`.webp` textures are allowed as native reconstruction data. A `.bin` MUST be documented as raw attribute/texture arrays with a schema, **not** a glTF BIN chunk plus glTF interpreter. A generated module that simply base64-decodes an entire GLB is prohibited.

## 4. PRESERVATION REQUIREMENTS

### 4.1 Geometry

Preserve vertex positions, indices, primitive topology (triangles/lines/points), UV0/UV1+, normals, tangents, vertex colors, primitive boundaries, mesh identity and coordinate transforms. Respect indexed and non-indexed meshes, attribute component types/normalization, and draw mode. Do not replace detailed meshes with boxes, cylinders or approximate extrusions. Preserve instancing where possible; document any required adaptation.

### 4.2 Materials and textures

Map glTF PBR base color, metalness, roughness, normal, occlusion, emissive, alpha/alphaTest, double-sided, UV transforms, samplers, texcoord indices and supported extensions to native Three.js material/texture properties. Maintain correct color spaces. Record deviations for specular-glossiness/unlit/clearcoat/transmission or other nontrivial shader behavior. Do not silently flatten, recolor or omit original textures.

### 4.3 Hierarchy and transforms

Preserve scene roots, node identifiers and names, local transform composition (TRS or matrix), pivots, parent-child relationships and skin binding. Adapt source axes/units only at a documented outer root adapter; do not destructively alter canonical vertex buffers to conceal origin/scale problems.

### 4.4 Skins, morphs, animation

If present in source, explicitly map joints/weights/bind matrices, morph targets, clips/keyframes/tracks and loop semantics where known. If unavailable or unsupported, report `PARTIAL_NATIVE` with exact missing asset features and never claim full fidelity. Animation is optional **only if the source genuinely has none**.

### 4.5 License

Preserve source author/URL/license information where present, provide visible attribution where required, and flag noncommercial/share-alike or other restrictions. Do not assert permission beyond the supplied license.

## 5. MANDATORY OUTPUT STRUCTURE

Default deliverable is a ZIP with this conceptual layout (filenames may be asset-specific):

```text
<asset>_native_threejs/
  index.html                 # Demonstrates the generated native module
  src/
    createAsset.js            # Native constructor and public API
    geometry-data.js          # Generated indexed/attribute arrays, or data files
    material-data.js          # Material descriptors (if needed)
  assets/
    textures/                # Extracted native image files when present
  docs/
    SOURCE_AUDIT.md           # Source facts, extensions, coordinate/bounds audit
    CONVERSION_REPORT.md     # Evidence, deviations, validation gates
  README.md                   # Run commands + runtime-independent proof
  source/                     # Optional canonical source copy, NEVER used by runtime
    original.glb
```

The output MAY embed generated geometry data in JS and textures in data URLs to make a single standalone HTML, **but not a complete embedded GLB/glTF**. When practical, provide both `index.html` and a reusable module; a single HTML without a reusable constructor is not sufficient unless user explicitly requests a single-file native artifact and the factory is still separable.

A generated module MUST expose a documented factory such as:

```js
export async function createAsset(THREE, options = {}) {
  // MUST instantiate BufferGeometry / Mesh / Group from extracted source data.
  // No GLTFLoader, model URL, embedded GLB, or scene-format import.
  return {
    root, metadata, ready: Promise.resolve(),
    getBounds: () => new THREE.Box3().setFromObject(root),
    getAnimations: () => clips,
    update: (deltaSeconds) => { /* imported clip mixer only if present */ },
    dispose: () => { /* asset-owned resources only */ }
  };
}
```

The example is an interface sketch, not a valid implementation by itself. Do not output a stub pretending to be a converted model.

## 6. SPATIAL & GROUND CONTACT INTEGRATION

Conform to `TSA_UNIVERSAL_SPATIAL_GROUND_CONTACT_CONTRACT_v1.0.0`: world +Y up and X/Z ground plane, actual bounds, documented units and origins. For environment use, identify walkable/nonwalkable surfaces from authored data or an evidenced collision classification; visual mesh alone is **not** proof of walkability. Do not invent a working navmesh, ground provider, `sampleSurface` or collision system. If host/game integration is requested, validate character contact with actual collision/support geometry and mark unsupported gates `BLOCKED` or `NOT_TESTED`.

## 7. VALIDATION GATES — HARD ACCEPTANCE

Every applicable gate MUST report `PASS`, `FAIL`, `BLOCKED`, or `NOT_TESTED`, with evidence. **A `NATIVE_THREEJS_ASSET: PASS` verdict is forbidden unless G0–G6 are PASS.** A browser smoke test alone is insufficient.

| Gate | PASS criterion | Fail condition |
|---|---|---|
| **G0 Source integrity** | Actual source parsed/audited; canonical hash recorded; original unchanged | Source guessed or overwritten |
| **G1 Offline extraction** | Geometry/material/hierarchy/texture inventory extracted, losses enumerated | No extraction or placeholder reconstruction |
| **G2 Native construction** | Generated runtime directly constructs real Three.js objects and indexed attribute buffers from extracted data | Loads a model file, embeds GLB, or simply calls a loader |
| **G3 Runtime independence** | With all GLB/glTF/BLEND assets removed/blocked, native module/demo still renders target geometry and textures | Missing GLB makes scene fail/blank |
| **G4 Fidelity inventory** | Mesh/primitive/node counts and representative attributes/material/UV/transform associations verified against source (or every deviation reported) | Unexplained loss of geometry/texture/skin/clip |
| **G5 JS/build integrity** | Generated JS parses and referenced files resolve; no critical runtime errors in a tested browser | Parse/import errors or missing resource paths |
| **G6 Real visual inspection** | Target renders and is compared at full and close/three-quarter views against source/reference | No render inspection or material/model mismatch |
| **G7 Spatial contact** | When interaction requested, surfaces and contact verified as per companion contract | Fake walkability or floating/sinking |
| **G8 Reusability/lifecycle** | Host owns camera/loop; exported root can be added/removed; asset-owned resources dispose correctly | Hidden renderer/loop or global-resource disposal |
| **G9 Package** | ZIP integrity and every advertised deliverable exists, correct links tested as feasible | Missing/stub file or broken archive |

**Reporting honesty:** Static validation may establish G0–G2 and portions of G4/G5/G9, not G3/G6. If browser test is unavailable, set G3/G6 to `NOT_TESTED`/`BLOCKED`, overall `PARTIAL_NATIVE_UNVERIFIED`; **never PASS**. If advanced source content is unsupported, report `PARTIAL_NATIVE` even when demo visually renders. If a required gate fails, continue targeted repair within scope or stop with evidence, not a false success.

### 7.1 Negative acceptance tests (MANDATORY)

- Search generated runtime for `GLTFLoader`, `GLTFParser`, `.glb`, `.gltf`, `model-viewer`, `atob(` used for GLB decoding, or complete glTF JSON scene parsing. Presence requires audit; any active runtime dependency on those is `FAIL`.
- Disconnect/deny model source URLs and rename/delete the source/intermediate GLB/glTF. The native demo must still render.
- Ensure geometry is reconstructed from extracted vertex/index arrays, not from approximated `BoxGeometry`/`SphereGeometry` substitutes.
- Verify that the runtime `createAsset` module can be imported into an existing renderer without creating a second render loop.
- If images or other raw data files are needed, verify their relative paths under the package and document offline or local-server requirements honestly. Static `file://` execution may be restricted for module/data requests; provide a reliable local server command as needed.

## 8. FAILURE CLASSIFICATION AND RECOVERY

Use concrete labels: `SOURCE_FILE_INVALID`, `EXTRACTION_FAILURE`, `SOURCE_DEPENDENCY_MISSING`, `UNSUPPORTED_EXTENSION`, `GEOMETRY_DATA_MISMATCH`, `INDEX_ATTRIBUTE_MISMATCH`, `MATERIAL_SHADER_MISMATCH`, `TEXTURE_UV_FAILURE`, `HIERARCHY_TRANSFORM_MISMATCH`, `SKIN_OR_MORPH_LOSS`, `ANIMATION_LOSS`, `NATIVE_RUNTIME_DEPENDENCY_VIOLATION`, `RUNTIME_RENDER_FAILURE`, `VISUAL_VALIDATION_GAP`, `GROUND_CONTACT_FAILURE`, `RESOURCE_LIFECYCLE_FAILURE`, `DOWNLOAD_ARTIFACT_FAILURE`.

For each: symptom, source/runtime evidence, responsible layer, smallest reversible repair, revalidation. Do not switch silently to `GLB_VIEWER`. Preserve completed output and label any incomplete conversion accurately.

## 9. AGENT EXECUTION CONTRACT (MUST FOLLOW)

### 9.1 Objective

**Convert supplied canonical GLB/glTF/BLEND to native Three.js scene construction, NOT a GLB viewer.** Build runtime-independent geometry/material/texture/hierarchy JS; preserve source; deliver reusable module + demo + ZIP and evidence.

### 9.2 Scope

Only provided asset and its dependency cone. No unrelated game feature, backend change, mass refactor, or speculative collision engine.

### 9.3 Keep

Source file unchanged; geometry and authored appearance/hierarchy, existing transform semantics, referenced credits/licensing, companion spatial contract.

### 9.4 Modify / Create

Only new offline extractor/adapters and generated native Three.js source/data, demo and validation logs. Original source untouched.

### 9.5 Forbidden

Viewer-only as final answer; runtime GLB/glTF parsing/loading; base64-embedded entire GLB; fake geometry simplification; silent material/animation loss; blanket `PASS` after syntax-only check; claiming visual verification without actual browser evidence.

### 9.6 Flow

Inspect → extract offline → generate native construction → generate demo → remove GLB dependency → compare source/native → run and inspect browser → package → report.

### 9.7 Validation / stop condition

Stop successfully only when G0–G6 and G9 PASS; apply G7/G8 when relevant (G8 required for reusable module and should PASS for production module). Otherwise stop with `PARTIAL_NATIVE`/`BLOCKED` and specific failing gate, never substitute viewer. A source file that cannot be extracted is a blocker, not permission to guess geometry.

### 9.8 Required concise report

Report: source path/hash, inspected counts, generated exact paths, whether runtime references `.glb`, Three.js version, geometry/material/texture/skin/animation preservation/deviations, G0–G9 with evidence, final status, ZIP path, smallest next action. Do not call a loader-based viewer "native".

## 10. CHANGE CONTROL

Implement reversibly; keep source and derived data separate. Avoid full-repo scans when a local asset-specific audit suffices. Respect host renderer ownership; no duplicate render loop. If heavy assets threaten memory/performance, use **lossless streaming/chunked typed arrays** or explicit optimization requests, not unapproved decimation. If the end-user specifically orders a viewer despite native default, document the explicit mode change.

---

## FINAL NON-NEGOTIABLE INVARIANTS

1. **DEFAULT OUTPUT = `NATIVE_THREEJS_ASSET`, NOT `GLB_VIEWER`.**
2. **A native deliverable runs without the original GLB/glTF/BLEND or its embedded equivalent.**
3. **The runtime must construct real Three.js geometry/material/hierarchy from extracted source data.**
4. **`GLTFLoader` is permitted offline for extraction ONLY; it is forbidden in generated runtime.**
5. **No re-created lookalike geometry, screenshots, placeholder primitives, or silent simplification.**
6. **Original source remains unchanged, attribution/licensing retained.**
7. **Renderer/camera/render loop belong to the host; asset factory remains reusable.**
8. **Ground contact cannot be assumed from visible geometry; companion contract still applies.**
9. **No full `PASS` without source audit, independent native runtime test, fidelity comparison, actual visual inspection, and valid package.**
10. **If any hard gate is unverified, explicitly report `PARTIAL_NATIVE_UNVERIFIED` or `BLOCKED`, never a completed native conversion.**
