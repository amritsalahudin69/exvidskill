# TSA — EXVID-CVR-01R.1 Visual Perception Core

## Status

**Candidate evidence generated; visual acceptance remains pending.** This work is limited to semantic reading and pixel-space measurement of the pilot head. It does not produce a mesh, a 3D volume, or a scene.

The user rejected the CVR-02 and CVR-02R character-construction attempts for visual failure. Structural validity, deterministic output, or earlier construction reports are not evidence that the source image was correctly perceived.

## Source and Method

The primary front image was inspected at its original 1024 x 1536 resolution and through a magnified head crop. Manual contour points are stored in original-image pixels, not in crop coordinates. The input binding is:

- Front, observed primary reference: SHA-256 `08fc94c82bb0322e21d611b19a2acc75a41ffddecc20d965ff6dcc5bc92bbccc`
- Side/back composite, inferred reference: SHA-256 `1097a20a08914a77a6d0bbabc0e548e3c2a5b0ca14cb11817b77e0f911c14235`

No local semantic perception model/provider was available (`mediapipe`, `torch`, and `transformers` were absent). OpenCV and Pillow were available and are used for polygon rasterization, mask contours, measurement, and visualization only. Semantic labeling and contour placement are explicitly **manual**; the measurement utility does not claim to recognize features.

The side and back are annotated as separate inferred-reference views. Their source-image coordinates are retained in independent frames; no front/side/back registration or hidden-shape truth is asserted.

## Actual Outputs

Under `development/cvr01r/perception/`:

- `annotations.v1.json` — 38 manually traced regions, 33 landmarks, view provenance, relationships, and occlusion/non-measurement notes.
- `measure_perception.py` — reusable deterministic polygon-to-mask and image-space measurement utility.
- `results/masks/` — 38 binary pixel masks separated by front, side-hypothesis, and back-hypothesis view.
- `results/measurements.json` — source-bound contour coordinates, area, perimeter, centroid, pixel and normalized bounds, normalized landmarks, hierarchy coverage, and applicable same-frame overlaps.
- `results/front_segmentation_overlay.png`, `results/front_head_overlay.png`, and `results/head_detail_contact_sheet.png`.
- `results/side_head_inferred.png` and `results/back_head_inferred.png` — separate hypothesis overlays.
- `results/artifact_manifest.json` — source, annotation, utility, and output hashes.

The front mask measurements include:

- Hair silhouette: bbox `[367, 13, 256, 217]`, area `40,786 px`, perimeter `847.42 px`.
- Visible face: bbox `[433, 92, 155, 150]`, area `18,781 px`, centroid `[510.422, 167.879]`.
- Eye-lid mask centroids: left `[471.739, 141.868]`, right `[550.648, 142.522]`.
- Nose-tip mask centroid: `[511.339, 171.074]`.
- Upper/lower lip mask centroids: `[511.856, 198.152]` and `[511.427, 206.041]`.

These are measurements of the manually traced masks, not independent ground-truth labels. R1's visible-feature coordinates differ materially from some older CVR-01 landmarks: the old eye y-values were 171 versus approximately 142 in this front image; nose was 214 versus approximately 172; mouth center was 248 versus approximately 202; and chin was 278 versus approximately 241. The old CVR-01 JSON remains unchanged.

## Inspection, Validation, and Limits

The generated front/contact-sheet overlays were visually inspected against the original. The large hair silhouette, eye regions, nose, lips, visible ears, jaw/neck, and separate side/back silhouettes follow the recognizable image features. Fine hair boundaries, the partly occluded left ear, nostril edges, and exact jaw/neck occlusion remain uncertain. This is a reviewable manual candidate, not an accuracy-certified semantic segmentation; user visual acceptance is still required.

Targeted validation: **3/3 tests passed**. Tests cover rasterized pixel metrics and separate view frames, deterministic repeat generation, and explicit failure on a source-hash mismatch. The full utility ran against the supplied source images and generated 38 masks and 33 landmarks. No volumetric reconstruction was performed.

Reproduce:

```powershell
python -B development/cvr01r/perception/measure_perception.py --output-dir development/cvr01r/perception/results
python -B -m unittest discover -s development/cvr01r/perception/tests -v
```

## TSA Candidate Knowledge

Project-local TSA state records this work under task `cvr01r1-perception`, session `exvid-cvr01r1`, and brainstorm `cvr01r1-head-perception`. The candidate lesson is to separate manual semantic interpretation from deterministic mask measurement, preserve source-pixel coordinates, and prohibit cross-view measurement until alignment is demonstrated. It remains project-local and trial-level; it is not promoted to shared knowledge.

The completed task record is `cvr01r1-perception`. Decision `d06f2c66-550c-4868-bce9-8fe34457e1bb` selects the bounded method. Knowledge record `cvr01r1-manual-head-perception` is `PRACTICE`, `PROJECT` scope, lifecycle `TRIAL`.

## Stop

CVR-01R.1 stops at image-space perception and measurement. No volume reconstruction, mesh, Blender scene, canonical skill modification, commit, or push was made. Await user review before any later reconstruction step.
