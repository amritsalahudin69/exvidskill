# TSA_EXVID_CVR01R1B_CONSTRUCTIVE_REPORT

## Status

**PASS for the bounded CVR-01R.1B implementation.** The source-bound construction utility, six-step visual sequence, measurements, and hypothesis-only volumetric preparation were produced. This does not accept or independently validate CVR-01R.1 perception semantics. The manual CVR-01R.1 annotations and this visual candidate remain subject to user review. No CVR-01R.2 work was started.

The CVR-02 and CVR-02R character-construction attempts remain rejected for visual failure; no mesh, character asset, scene, renderer, or production output was created here.

## Evidence and method

- Used the project-local `buildcharacter/SKILL.md` at `buildcharacter/SKILL.md`; no skill package, canonical contract, stable runtime, or other repository skill was changed.
- Reused the CVR-01R.1 front source, annotations, measurements, and artifact manifest. The source hash is `08fc94c82bb0322e21d611b19a2acc75a41ffddecc20d965ff6dcc5bc92bbccc`; the side/back composite hash is `1097a20a08914a77a6d0bbabc0e548e3c2a5b0ca14cb11817e0f911c14235`.
- The source semantic labels and contours are manual CVR-01R.1 visual polygons, not model/provider output. This work reuses, measures, and displays them; it does not rerun or claim to validate semantic perception.
- Constructed six cumulative views: basic scaffold, measured silhouette/proportions, local axes/guides, facial relationships, fitted contours/hair locks, and refined overlay.
- The front input contains 29 measured regions and 28 landmarks (the broader CVR-01R.1 package contains 38 masks and 33 landmarks across its views). Fifteen horizontal face-mask widths are emitted as observed 2D sections with depth left null.
- A face-local frame is derived from the two measured eye centers. Yaw and pitch remain unestimated. Orthographic and perspective projection utilities are provided; the nominal perspective camera is an adjustable scaffold, not recovered camera calibration.
- The projection output carries every projected front landmark and a camera-plane visibility state. Surface occlusion is explicitly not computed because no 3D surface exists. Each planned component names only a candidate surface-deformation method; unmeasured depth/displacement values stay null.
- All 29 fitted front contours were checked bidirectionally against the supplied contours: maximum residual `1.4573 px`, mean source-to-fit residual `0.1946 px`, within the declared `1.5 px` tolerance.
- The four CVR-01 cranial profile sections are copied unchanged and remain labeled `HIGH` uncertainty. They are hypotheses only and are not extended to jaw, facial features, ears, hair-back, or neck.
- The 2 px local-V parameter isolation probe changes only the eight eye-region shapes named in the output record; source annotations remain unchanged.

## Files and outputs

- `pilot_head.v1.json` — pilot-only measurements binding, six construction stages, camera scaffold, and volume-preparation policy.
- `shape_library.py` — reusable circle/ellipse, polygon, cubic and closed Bezier, almond/crescent, contour fit, deformation, intersection, attachment, local frame, isolated offsets, and orthographic/perspective projection operations.
- `build_constructive.py` — executable generator. From the repository root, run `python development\cvr01r\constructive\build_constructive.py`.
- `tests\test_shape_library.py` — focused reusable-library tests.
- `results\construction_contact_sheet.png` — six cumulative visual stages.
- `results\construction_overlay.png` — enlarged head overlay with source contours and landmarks.
- `results\construction_overlay_full_reference.png` — overlay in original full-reference coordinates.
- `results\construction_sequence.json` — stage graph, bindings, projection/reprojection evidence, contour residuals, and parameter isolation.
- `results\volumetric_preparation.json` — observed front widths, measured landmark coordinates, inherited high-uncertainty cranial sections, and explicit unknown depths.
- `results\artifact_manifest.json` — SHA-256 for generated results.

## Validation and limitations

- Focused test suite: **6 passed**.
- Orthographic and nominal perspective front-registration maximum landmark reprojection error: **0.0 px** for both. The mapping is calibrated to the source pixel scale; this is a coordinate-consistency check, not evidence that the perspective or hidden depth is correct.
- Determinism: a second full generation produced an identical output hash manifest.
- Visual inspection: the contact sheet progresses from simple construction guides to the CVR-01R.1 contours and landmarks over the actual reference. This is a 2D construction study, not a finished head model or a visual-fidelity acceptance of the manual annotations.
- Side/back hypotheses remain unaligned and are not fused with the front. Occluded and hidden geometry remains unknown. No semantic vision provider was used.
- No added dependencies, production render, commit, or push.

## TSA knowledge candidate

Candidate practice: bind every construction stage to source-image coordinates and provenance; keep observed 2D contours/landmarks separate from depth and pose hypotheses; use a local measured frame for feature relationships; enforce a bidirectional contour residual tolerance; and carry unknown depth as null rather than converting it into geometry. This is project-local trial knowledge, not a general claim of perception accuracy.

TSA records: session `exvid-cvr01r1b`, task `cvr01r1b-constructive`, brainstorm `cvr01r1b-constructive-shape`, decision `8df9f8ad-6257-4612-9a8d-f3e144215969`, and project knowledge `cvr01r1b-source-bound-2d-construction` (`TRIAL`).

## Stop

Stopped before CVR-01R.2. Await user visual review of `results\construction_contact_sheet.png` and `results\construction_overlay.png`.
