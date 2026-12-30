# TSA_EXVID_CVR01R1C_ANATOMY_REPORT

## Status

**Candidate delivered; visual acceptance NOT PASS (TRIAL).** The source-free reconstruction is an inspectable procedural 2D anatomy study, but it remains a simplified vector drawing and does not approach the reference's rendered hair, skin, depth, or likeness. It is not evidence of accepted visual fidelity. Stop here pending user visual review; CVR-01R.2 was not started.

## Evidence and implementation

- Used the project-local character guidance at `buildcharacter/SKILL.md`; no canonical skill or runtime files were changed.
- Reused CVR-01R.1 manual masks/landmarks and CVR-01R.1B shape/projection code. The original front image is shown only in the comparison panel; the six construction stages and `independent_head_reconstruction.png` use a blank canvas.
- Source hashes are bound in `data/pilot_head_profile.v1.json`: front `08fc94c82bb0322e21d611b19a2acc75a41ffddecc20d965ff6dcc5bc92bbccc`; side/back hypothesis `1097a20a08914a77a6d0bbabc0e548e3c2a5b0ca14cb11817b77e0f911c14235`.
- The front annotation input provides 29 regions and 28 landmarks. The generator produces 15 anatomical components, 32 relationships, six hair-flow profiles, and 15 face-width cross-sections.
- CVR-01 profile positions are reconciled into R1B coordinates using the documented mixed units: normalized character-bounds X, character-height Y, and unchanged character-height section widths/depths. Four inherited cranial sections remain `HIGH` uncertainty; other depth ranges are explicitly `INFERRED`, while unmeasured anatomy remains `UNKNOWN`.
- `procedural_anatomy.py` provides reusable local transforms, dependency-driven landmark transforms, coordinate conversion, centerlines, and variable-width ribbons. Pilot-specific structure and hypotheses remain in `data/pilot_head_profile.v1.json`.
- No semantic vision provider was available or used. The input masks/landmarks remain manual and provisional; inferred side/back views are not aligned or treated as ground truth.

## Deliverables

- `build_anatomy.py` — executable generator; from repository root run `python development\cvr01r\anatomy\build_anatomy.py`.
- `procedural_anatomy.py` — reusable coordinate and anatomy helpers.
- `data/pilot_head_profile.v1.json` — character-specific structure and bounded parameters.
- `anatomical_structure.json`, `anatomical_relationships.json`, `coordinate_reconciliation.json`, `hair_flow_profiles.json`, `volume_constraints.json`.
- `results/construction_stage_01.png` through `construction_stage_06.png`.
- `results/independent_head_reconstruction.png`, `results/reference_comparison.png`, `results/construction_contact_sheet.png`, and `results/artifact_manifest.json`.
- `tests/test_procedural_anatomy.py`.

## Validation and limitations

- Focused tests: **5 passed**.
- Generator completed with 15 components, 32 relationships, six hair profiles, 29 front regions, 28 front landmarks, and 15 cross-sections. The parent-transform probe passed: dependent landmarks move with their parent while sibling branches remain unchanged.
- Two consecutive full generations produced an identical artifact manifest. The manifest excludes itself to avoid a self-referential hash.
- Git diff confirms CVR-01, CVR-01R.1, and CVR-01R.1B source trees are unchanged. The TSA project state records this active task.
- Visual review of `results/reference_comparison.png` shows the independent construction communicates the broad silhouette and annotated facial features, but its mask-based hair masses, flat facial planes, and generic shading do not preserve the reference's rendered detail or convincing likeness. Visual acceptance therefore remains **NOT PASS**; structural tests do not override this assessment.
- This milestone creates no full 3D mesh, Blender scene, rig, animation, or production scene. No dependencies were added; no commit or push was made.

## TSA knowledge candidate

Capture as project-local **TRIAL**: keep observed image-space masks and landmarks separate from anatomical structure hypotheses and unknown depth; transform legacy profiles using their actual mixed units; represent parent-child dependencies explicitly; and use source-free drawings for independent-construction review. This workflow does not establish semantic accuracy, anatomical truth, or 3D fidelity. The manual source annotations and this reconstruction require visual acceptance before any volumetric follow-on.
