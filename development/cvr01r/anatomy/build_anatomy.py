#!/usr/bin/env python3
"""Build anatomy evidence, coordinate transforms and independent head drawings."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
ANATOMY_DIR = Path(__file__).resolve().parent
CONSTRUCTIVE_DIR = ROOT / "development" / "cvr01r" / "constructive"
sys.path.insert(0, str(CONSTRUCTIVE_DIR))
sys.path.insert(0, str(ANATOMY_DIR))

from procedural_anatomy import (  # noqa: E402
    cvr01_point_to_r1b,
    quadratic_centerline,
    reconcile_cvr01_head_profile,
    sweep_ribbon,
    transform_bound_landmarks,
    world_transforms,
)
from shape_library import Frame2D, ellipse, fit_contour_curve, polyline_distances  # noqa: E402
from render_anatomy import render_construction  # noqa: E402


OUTPUT_DIR = ANATOMY_DIR
RESULTS_DIR = OUTPUT_DIR / "results"
PROFILE_PATH = ANATOMY_DIR / "data" / "pilot_head_profile.v1.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def contour_points(region: dict[str, Any]) -> list[np.ndarray]:
    return [
        np.asarray(contour["points"], dtype=np.float64)
        for contour in region["rasterContours"]
        if len(contour["points"]) >= 3
    ]


def build_mask(region: dict[str, Any], size: tuple[int, int]) -> np.ndarray:
    width, height = size
    mask = np.zeros((height, width), dtype=np.uint8)
    contours = [points.round().astype(np.int32).reshape((-1, 1, 2)) for points in contour_points(region)]
    if contours:
        cv2.fillPoly(mask, contours, 255)
    return mask


def _medoid(points: np.ndarray) -> np.ndarray:
    center = points.mean(axis=0)
    return points[np.argmin(np.sum((points - center) ** 2, axis=1))]


def _hair_flow_profile(
    binding: dict[str, Any],
    region: dict[str, Any],
    attachment: np.ndarray,
    source_size: tuple[int, int],
    pixels_per_height: float,
    pivot: Sequence[float],
) -> dict[str, Any]:
    mask = build_mask(region, source_size)
    y_coords, x_coords = np.nonzero(mask)
    pixels = np.column_stack((x_coords, y_coords)).astype(np.float64)
    if len(pixels) < 10:
        raise ValueError(f"Hair region is too small to profile: {region['id']}")
    center = pixels.mean(axis=0)
    covariance = np.cov((pixels - center).T)
    values, vectors = np.linalg.eigh(covariance)
    axis = vectors[:, int(np.argmax(values))]
    projections = (pixels - center) @ axis
    low, high = np.quantile(projections, (0.02, 0.98))
    start_candidates = pixels[projections <= low]
    end_candidates = pixels[projections >= high]
    endpoint_a, endpoint_b = _medoid(start_candidates), _medoid(end_candidates)
    root, tip = (
        (endpoint_a, endpoint_b)
        if np.linalg.norm(endpoint_a - attachment) <= np.linalg.norm(endpoint_b - attachment)
        else (endpoint_b, endpoint_a)
    )
    quadratic_control = 2.0 * center - 0.5 * (root + tip)
    fractions = np.asarray((0.08, 0.25, 0.5, 0.75, 0.92), dtype=np.float64)
    widths = []
    for t in fractions:
        point = (1 - t) ** 2 * root + 2 * (1 - t) * t * quadratic_control + t**2 * tip
        delta = 0.002
        before = (1 - (t - delta)) ** 2 * root + 2 * (1 - (t - delta)) * (t - delta) * quadratic_control + (t - delta) ** 2 * tip
        after = (1 - (t + delta)) ** 2 * root + 2 * (1 - (t + delta)) * (t + delta) * quadratic_control + (t + delta) ** 2 * tip
        tangent = after - before
        tangent /= max(float(np.linalg.norm(tangent)), 1e-9)
        normal = np.array((-tangent[1], tangent[0]))
        relative = pixels - point
        along = relative @ tangent
        across = relative @ normal
        window = max(3.0, math.sqrt(float(region["sourcePixelCount"])) * 0.055)
        local = across[np.abs(along) <= window]
        width = float(np.quantile(local, 0.95) - np.quantile(local, 0.05)) if len(local) >= 3 else 0.0
        widths.append(max(width, 1.0))
    curve_t = np.linspace(0.0, 1.0, 41)
    centerline = quadratic_centerline(root, quadratic_control, tip, samples=len(curve_t))
    interp_widths = np.interp(curve_t, fractions, widths, left=widths[0], right=widths[-1])
    ribbon = sweep_ribbon(centerline, interp_widths)
    direction = tip - root
    direction /= max(float(np.linalg.norm(direction)), 1e-9)
    return {
        "id": binding["id"],
        "sourceRegionId": binding["regionId"],
        "attachmentLandmark": binding["attachmentLandmark"],
        "rootSourcePixels": [round(float(v), 4) for v in root],
        "tipSourcePixels": [round(float(v), 4) for v in tip],
        "rootRoleStatus": "INFERRED_ATTACHMENT_DIRECTION_FROM_MASK_ENDPOINT",
        "tipRoleStatus": "INFERRED_FLOW_DIRECTION_FROM_MASK_ENDPOINT",
        "endpointCoordinatesStatus": "OBSERVED_BOUNDARY_DERIVED",
        "quadraticControlSourcePixels": [round(float(v), 4) for v in quadratic_control],
        "centerlineSourcePixels": [[round(float(v), 4) for v in point] for point in centerline],
        "centerlineCharacterHeightXY": [
            [round((float(point[0]) - float(pivot[0])) / pixels_per_height, 7),
             round((float(pivot[1]) - float(point[1])) / pixels_per_height, 7)]
            for point in centerline
        ],
        "directionImageXY": [round(float(v), 6) for v in direction],
        "directionAngleDegreesImageYDown": round(math.degrees(math.atan2(direction[1], direction[0])), 5),
        "widthSamples": [
            {
                "t": float(t),
                "widthPixels": round(float(width), 4),
                "widthCharacterHeight": round(float(width) / pixels_per_height, 7),
                "evidenceStatus": "OBSERVED_DERIVED_FROM_MANUAL_MASK",
            }
            for t, width in zip(fractions, widths)
        ],
        "ribbonPolygonSourcePixels": [[round(float(v), 4) for v in point] for point in ribbon],
        "thicknessHypothesisFractionOfCranialHalfDepth": binding["thicknessFractionOfCranialHalfDepth"],
        "thicknessStatus": "INFERRED_BOUNDED_CANDIDATE_NOT_MEASURED",
        "uncertainty": "HIGH",
    }


def _curvature_summary(points: np.ndarray, char_height_pixels: float) -> dict[str, float]:
    if len(points) < 5:
        return {"meanInverseCharacterHeight": 0.0, "maxInverseCharacterHeight": 0.0}
    first = np.gradient(points, axis=0)
    second = np.gradient(first, axis=0)
    speed = np.linalg.norm(first, axis=1)
    numerator = np.abs(first[:, 0] * second[:, 1] - first[:, 1] * second[:, 0])
    curvature = numerator / np.maximum(speed**3, 1e-9)
    valid = curvature[np.isfinite(curvature)]
    return {
        "meanInverseCharacterHeight": round(float(valid.mean() * char_height_pixels), 6),
        "maxInverseCharacterHeight": round(float(valid.max() * char_height_pixels), 6),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.output_dir.resolve()
    results = out / "results"
    results.mkdir(parents=True, exist_ok=True)

    r1_dir = root / "development" / "cvr01r" / "perception"
    r1_results = r1_dir / "results"
    r1b_dir = root / "development" / "cvr01r" / "constructive"
    r1b_results = r1b_dir / "results"
    cvr01_results = root / "development" / "cvr01" / "results"
    reference_path = root / "development" / "cvr01" / "references" / "front.png"
    composite_path = root / "development" / "cvr01" / "references" / "side-back-hypotheses.png"
    annotation_path = r1_dir / "annotations.v1.json"
    measurements_path = r1_results / "measurements.json"
    r1_manifest_path = r1_results / "artifact_manifest.json"
    r1b_sequence_path = r1b_results / "construction_sequence.json"
    r1b_vol_path = r1b_results / "volumetric_preparation.json"
    r1b_manifest_path = r1b_results / "artifact_manifest.json"
    old_source_path = cvr01_results / "source_annotations.json"
    old_profile_path = cvr01_results / "volumetric_profile.json"
    profile_config = read_json(PROFILE_PATH)
    r1_manifest = read_json(r1_manifest_path)
    r1b_manifest = read_json(r1b_manifest_path)
    annotations = read_json(annotation_path)
    measurements = read_json(measurements_path)
    r1b_sequence = read_json(r1b_sequence_path)
    r1b_vol = read_json(r1b_vol_path)
    old_source = read_json(old_source_path)
    old_profile = read_json(old_profile_path)
    front_hash, composite_hash = sha256(reference_path), sha256(composite_path)

    if front_hash != profile_config["sourceBindings"]["frontSha256"]:
        raise ValueError(f"Front source hash mismatch: {front_hash}")
    if composite_hash != profile_config["sourceBindings"]["sideBackHypothesesSha256"]:
        raise ValueError(f"Side/back source hash mismatch: {composite_hash}")
    if sha256(annotation_path) != r1_manifest["annotationsSha256"]:
        raise ValueError("R1 annotation manifest mismatch")
    if sha256(measurements_path) != r1_manifest["measurementSha256"]:
        raise ValueError("R1 measurement manifest mismatch")
    if measurements["sourceHashes"]["front"] != front_hash:
        raise ValueError("R1 measurements do not bind to the current front source")
    if measurements["sourceHashes"]["side_hypothesis"] != composite_hash:
        raise ValueError("R1 side hypothesis does not bind to the current composite source")
    if r1b_sequence["sourceBindings"]["front"] != front_hash:
        raise ValueError("R1B construction does not bind to the current front source")
    if r1b_sequence["sourceBindings"]["sideBackHypotheses"] != composite_hash:
        raise ValueError("R1B construction does not bind to the current side/back hypothesis source")
    if old_source["views"][0]["file"] != reference_path.name:
        raise ValueError("CVR-01 source annotation and current front filename disagree")
    if old_source["views"][0]["provenance"] != "OBSERVED":
        raise ValueError("CVR-01 front view is not marked observed")
    if old_profile["referenceBinding"]["front"] != front_hash:
        raise ValueError("CVR-01 volume profile does not bind to the current front source")
    if old_profile["referenceBinding"]["sideBackHypotheses"] != composite_hash:
        raise ValueError("CVR-01 volume profile does not bind to the current side/back hypothesis source")
    for filename, expected_hash in r1b_manifest["files"].items():
        if sha256(r1b_results / filename) != expected_hash:
            raise ValueError(f"R1B output manifest mismatch: {filename}")

    source_image = Image.open(reference_path).convert("RGB")
    source_width, source_height = source_image.size
    regions = {item["id"]: item for item in measurements["regions"] if item["view"] == "front"}
    landmarks = {
        item["id"]: np.asarray(item["point"], dtype=np.float64)
        for item in measurements["landmarks"]
        if item["view"] == "front"
    }
    annotation_regions = {
        item["id"]: item for item in annotations["regions"] if item["view"] == "front"
    }
    if len(regions) != 29 or len(landmarks) != 28:
        raise ValueError("Unexpected R1 front evidence count; inspect the source before building")
    pixel_height = float(old_source["views"][0]["characterBounds"][3] - old_source["views"][0]["characterBounds"][1])
    bounds = old_source["views"][0]["characterBounds"]
    old_pivot = old_source["views"][0]["pivot"]
    r1b_pivot = (512.0, 1510.0)
    face_region = regions["front_face_skin"]
    face_bbox = face_region["boundingBoxPixels"]
    face_frame = Frame2D.from_eye_line(landmarks["left_eye_center"], landmarks["right_eye_center"])

    transformed_head = reconcile_cvr01_head_profile(
        old_profile["profiles"]["head"], bounds, r1b_pivot, pixel_height
    )
    transformed_old_center = cvr01_point_to_r1b(
        old_profile["profiles"]["head"]["center"], bounds, r1b_pivot, pixel_height
    )
    if not np.allclose(
        transformed_old_center,
        ((530.0 - 512.0) / pixel_height, 0.875, 0.0),
        atol=1e-8,
    ):
        raise ValueError("CVR-01 to R1B coordinate reconciliation did not preserve the documented center")

    node_definitions = profile_config["anatomyNodes"]
    node_map = {item["id"]: item for item in node_definitions}
    resolved_nodes = []
    for node in node_definitions:
        if "pivotLandmark" in node:
            pivot_point = landmarks[node["pivotLandmark"]]
        elif "pivotRegion" in node:
            pivot_point = np.asarray(regions[node["pivotRegion"]]["centroidPixels"], dtype=np.float64)
        else:
            pivot_point = landmarks["nose_bridge_center"]
        resolved_nodes.append({
            **node,
            "pivotSourcePixels": [float(pivot_point[0]), float(pivot_point[1])],
            "transform": {"translationPixels": [0.0, 0.0], "rotationDegrees": 0.0, "scale": [1.0, 1.0]},
        })
    baseline_matrices = world_transforms(resolved_nodes)
    parameter_probe = world_transforms(
        resolved_nodes,
        {"face_surface": {"translationPixels": [8.0, -3.0]}},
    )
    bound_points = transform_bound_landmarks(landmarks, profile_config["landmarkBindings"], baseline_matrices)
    moved_points = transform_bound_landmarks(landmarks, profile_config["landmarkBindings"], parameter_probe)
    moved = {
        landmark_id: np.allclose(bound_points[landmark_id], moved_points[landmark_id])
        for landmark_id in landmarks
    }
    expected_moved = {
        landmark_id for landmark_id, node_id in profile_config["landmarkBindings"].items()
        if "face_surface" in _ancestor_chain(node_id, node_map)
    }
    if not expected_moved or any(moved[name] for name in expected_moved):
        raise ValueError("Face-parent parameter did not propagate through its dependent landmarks")
    if not moved["hair_crown_front"]:
        raise ValueError("Face-parent parameter incorrectly moved the independent hair subtree")

    hair_profiles = []
    for binding in profile_config["hairFlowBindings"]:
        hair_profiles.append(
            _hair_flow_profile(
                binding,
                regions[binding["regionId"]],
                landmarks[binding["attachmentLandmark"]],
                (source_width, source_height),
                pixel_height,
                r1b_pivot,
            )
        )

    component_records = []
    for definition in profile_config["anatomicalComponents"]:
        measurements_for_regions = []
        for region_id in definition["regionIds"]:
            region = regions[region_id]
            x, y, width, height = region["boundingBoxPixels"]
            contours = contour_points(region)
            fitted_contours = [
                fit_contour_curve(contour, 1.5, samples_per_edge=8)[0]
                for contour in contours
            ]
            curvature = _curvature_summary(
                max(fitted_contours, key=lambda points: cv2.contourArea(points.astype(np.float32))),
                pixel_height,
            ) if fitted_contours else {"meanInverseCharacterHeight": 0.0, "maxInverseCharacterHeight": 0.0}
            measurements_for_regions.append({
                "regionId": region_id,
                "sourcePixelBoundsXYWH": [int(v) for v in region["boundingBoxPixels"]],
                "widthCharacterHeight": round(width / pixel_height, 7),
                "heightCharacterHeight": round(height / pixel_height, 7),
                "areaPixels": int(region["sourcePixelCount"]),
                "manualContourConfidence": region["confidence"],
                "2dBoundaryCurvatureInverseCharacterHeight": curvature,
                "3dSurfaceCurvatureStatus": "UNKNOWN",
            })
        component_records.append({
            **definition,
            "boundRegionMeasurements": measurements_for_regions,
            "boundLandmarksSourcePixels": {
                landmark_id: [float(v) for v in landmarks[landmark_id]]
                for landmark_id in definition["landmarkIds"]
            },
        })

    source_declared_occlusions = measurements["occlusions"]
    source_non_measurements = measurements["nonMeasurements"]
    anatomy = {
        "schema": "TSA-EXVID-CVR01R1C-ANATOMICAL-STRUCTURE/v1.0",
        "characterId": profile_config["characterId"],
        "sourceBindings": {
            "frontSha256": front_hash,
            "sideBackHypothesesSha256": composite_hash,
            "r1AnnotationSha256": r1_manifest["annotationsSha256"],
            "r1MeasurementSha256": r1_manifest["measurementSha256"],
            "r1bConstructionSequence": "development/cvr01r/constructive/results/construction_sequence.json",
            "r1bVolumetricPreparation": "development/cvr01r/constructive/results/volumetric_preparation.json",
        },
        "semanticEvidenceStatus": "MANUAL_R1_TRIAL_INPUT_NOT_USER_ACCEPTED",
        "coordinateFrame": {
            "sourceImage": "1024x1536 original front pixels; origin top-left; +Y down",
            "headLocal": "R1B character-height coordinates; x=(sourceX-512)/1470; y=(1510-sourceY)/1470; +Y up; +Z toward front",
            "localFaceFrame": {
                "originSourcePixels": list(face_frame.origin),
                "uAxisImagePixels": list(face_frame.u_axis),
                "vAxisImagePixels": list(face_frame.v_axis),
                "status": "OBSERVED_DERIVED_FROM_EYE_CENTERS",
            },
        },
        "evidenceTaxonomy": {
            "OBSERVED": "Supplied manual front mask/landmark coordinates and image-space measurements only.",
            "INFERRED": "Scaffold anatomy, occluded attachments, curve direction, depth intervals and deformation candidates.",
            "UNKNOWN": "Hidden surface, unmeasured depth, physical strand topology, 3D curvature and unaligned multi-view registration.",
        },
        "components": component_records,
        "sourceDeclaredOcclusions": source_declared_occlusions,
        "sourceNonMeasurements": source_non_measurements,
        "prohibitedClaims": [
            "Manual semantic polygons are not ground-truth anatomy.",
            "A procedural independent drawing is not evidence of 3D shape accuracy.",
            "Side/back hypotheses are not aligned to the observed front.",
        ],
    }

    all_bound_relations = []
    for node in resolved_nodes:
        parent = node.get("parentId")
        if parent:
            all_bound_relations.append({
                "parent": parent,
                "child": node["id"],
                "relation": "DEFORMATION_DEPENDENCY",
                "status": "INFERRED_CONSTRUCTIVE_ATTACHMENT",
            })
    centerline_landmarks = (
        "forehead_center", "nose_bridge_center", "nose_tip", "cupid_bow", "chin_lowest"
    )
    center_points = np.asarray([landmarks[name] for name in centerline_landmarks], dtype=np.float64)
    line_slope, line_intercept = np.polyfit(center_points[:, 1], center_points[:, 0], 1)
    midline_samples = []
    for name in centerline_landmarks:
        x, y = landmarks[name]
        predicted_x = line_slope * y + line_intercept
        midline_samples.append({
            "landmarkId": name,
            "sourcePixels": [float(x), float(y)],
            "fittedCenterlineX": round(float(predicted_x), 4),
            "residualPixels": round(float(x - predicted_x), 4),
        })
    eye_left_bbox = regions["front_eye_lid_left"]["boundingBoxPixels"]
    eye_right_bbox = regions["front_eye_lid_right"]["boundingBoxPixels"]
    relationship_data = {
        "schema": "TSA-EXVID-CVR01R1C-ANATOMICAL-RELATIONSHIPS/v1.0",
        "sourceFrame": "Observed front image pixels; no cross-view alignment",
        "relationships": [
            {"id":"cranial_face_attachment","from":"cranial_vault","to":"face_surface","type":"parent_surface","status":"INFERRED","constraint":"Face surface remains attached to cranial scaffold under parent transforms."},
            {"id":"mandible_attachment","from":"jaw_mandible","to":"face_surface","type":"lower_boundary_and_hinge_hypothesis","status":"MIXED_OBSERVED_INFERRED","constraint":"Visible jaw contour follows face mask; bilateral hinge pivots remain inferred near ears."},
            {"id":"orbital_pair","from":"eye_socket_left","to":"eye_socket_right","type":"paired_lateral_features","status":"OBSERVED_2D_INFERRED_3D","constraint":"Use measured eye centers and preserve measured asymmetry; do not force mirror symmetry."},
            {"id":"nose_midline","from":"nose_root","to":"nose_tip","type":"centerline_attachment","status":"OBSERVED_2D_INFERRED_RELIEF","constraint":"Nose bridge/tip landmarks anchor to fitted face centerline; nose projection depth is hypothesis."},
            {"id":"mouth_jaw","from":"mouth","to":"jaw_mandible","type":"lower_face_dependency","status":"INFERRED_CONSTRUCTIVE_DEPENDENCY","constraint":"Jaw-parent changes propagate to mouth and lip landmarks."},
            {"id":"ear_temporal_attachment","from":"ear_left","to":"cranial_vault","type":"lateral_attachment","status":"PARTLY_OBSERVED_INFERRED","constraint":"Visible ear masks bind to lateral frame; hidden left ear and both rear contours remain unknown."},
            {"id":"neck_jaw_attachment","from":"neck","to":"jaw_mandible","type":"inferior_attachment","status":"PARTLY_OBSERVED","constraint":"Visible neck-top landmark follows jaw transform; scarf hides lower neck."},
            {"id":"hair_scalp_coverage","from":"scalp","to":"cranial_vault","type":"coverage_attachment","status":"INFERRED","constraint":"Scalp coverage is a candidate beneath observed hair silhouette; no scalp mesh is emitted."},
            {"id":"hair_lock_flow","from":"secondary_hair_locks","to":"primary_hair_mass","type":"flow_and_attachment","status":"OBSERVED_MASKS_INFERRED_FLOW","constraint":"Each lock has a source-bound region, inferred root/tip direction, measured 2D width profile, and bounded thickness hypothesis."},
        ],
        "deformationDependencies": all_bound_relations,
        "landmarkBindings": profile_config["landmarkBindings"],
        "measuredRelationships": {
            "eyeCenterSeparationPixels": round(float(np.linalg.norm(landmarks["right_eye_center"] - landmarks["left_eye_center"])), 4),
            "eyeCentersYDifferencePixels": round(float(landmarks["right_eye_center"][1] - landmarks["left_eye_center"][1]), 4),
            "eyeMaskWidthLeftOverRight": round(float(eye_left_bbox[2] / eye_right_bbox[2]), 6),
            "facialMidlineSourcePoints": midline_samples,
            "facialMidlineSlopeImageXPerY": round(float(line_slope), 7),
            "facialMidlineEvidence": "OBSERVED_DERIVED_FROM_MANUAL_LANDMARKS",
        },
        "parentTransformProbe": {
            "override": {"nodeId":"face_surface","translationPixels":[8.0,-3.0]},
            "changedLandmarks": sorted(name for name, unchanged in moved.items() if not unchanged),
            "unchangedHairLandmark": "hair_crown_front",
            "sourceDataMutated": False,
            "validation": "PASS" if not moved["left_eye_center"] and moved["hair_crown_front"] else "FAIL",
        },
    }
    if relationship_data["parentTransformProbe"]["validation"] != "PASS":
        raise ValueError("Anatomical parent transform probe failed")

    coordinate_transform = {
        "schema": "TSA-EXVID-CVR01R1C-COORDINATE-RECONCILIATION/v1.0",
        "sourceFrames": {
            "CVR01_profile": {
                "characterBounds": [float(v) for v in bounds],
                "pivotPixels": [float(v) for v in old_pivot],
                "horizontalPositionUnit": "fraction_of_front_character_bounds_width",
                "verticalPositionUnit": "characterHeight_from_foot_plane",
                "sectionWidthDepthUnit": "characterHeight",
                "positiveZ": "toward_front_camera",
            },
            "R1B_headLocal": {
                "sourcePivotPixels": list(r1b_pivot),
                "pixelsPerCharacterHeight": pixel_height,
                "xUnit": "characterHeight_from_source_pivot_x",
                "yUnit": "characterHeight_from_foot_plane",
                "positiveZ": "toward_front_camera",
            },
        },
        "transform": {
            "equation": "x_R1B=(left+x_CVR01*(right-left)-pivotX)/H; y_R1B=y_CVR01; z_R1B=z_CVR01",
            "matrixForPositionXYZ": [
                [(bounds[2]-bounds[0])/pixel_height, 0.0, 0.0, (bounds[0]-r1b_pivot[0])/pixel_height],
                [0.0, 1.0, 0.0, 0.0],
                [0.0, 0.0, 1.0, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ],
            "profileDimensionPolicy": "Apply the X position transform only to section centers. Width and depth are already expressed in characterHeight and retain their numerical magnitudes; do not apply the X-position scale to section widths.",
            "widthDepthTransform": "identity_in_characterHeight_units",
            "evidenceStatus": "TRANSFORM_DERIVED_FROM_DOCUMENTED_SOURCE_BOUNDS_AND_UNITS",
        },
        "transformedCVR01HeadProfile": transformed_head,
        "centerCheck": {
            "sourceCenterCVR01": old_profile["profiles"]["head"]["center"],
            "transformedCenterR1B": [round(float(v), 9) for v in transformed_old_center],
            "expectedR1BHeadLocalX": round((530.0 - 512.0) / pixel_height, 9),
            "status": "PASS",
        },
        "sourcePixelMapping": {
            "pixelToR1B": "x=(sourceX-512)/1470; y=(1510-sourceY)/1470",
            "R1BToPixel": "sourceX=512+x*1470; sourceY=1510-y*1470",
        },
    }

    hair_output = {
        "schema": "TSA-EXVID-CVR01R1C-HAIR-FLOW-PROFILES/v1.0",
        "evidencePolicy": "Observed 2D manual lock regions and mask-derived widths are separate from inferred flow direction, scalp attachment and thickness.",
        "layers": {
            "scalpCoverage": {
                "regionId": "front_hair_silhouette",
                "status": "INFERRED_COVERAGE_FROM_OBSERVED_OUTER_SILHOUETTE",
                "hiddenScalpGeometry": "UNKNOWN",
            },
            "primaryMass": {
                "regionId": "front_hair_silhouette",
                "status": "OBSERVED_2D_SILHOUETTE",
                "rearDepth": "UNKNOWN",
            },
            "secondaryLocks": hair_profiles,
        },
        "directionalFlowSummary": {
            "status": "INFERRED_FROM_BOUNDARY_ENDPOINTS_AND_ATTACHMENT_HINTS",
            "method": "PCA axis supplies endpoints on each measured mask; the endpoint nearest the named attachment landmark is the root candidate; a quadratic centerline passes through the measured region centroid.",
            "physicalHairStrands": "UNKNOWN; lock masks are semantic groups, not strand topology.",
        },
    }

    face_bbox_width, face_bbox_height = face_bbox[2], face_bbox[3]
    old_head_depths = [float(section["depth"]) for section in transformed_head["sections"]]
    half_depth_range = [min(old_head_depths) / 2.0, max(old_head_depths) / 2.0]
    depth_ranges = {}
    for component, fraction_range in profile_config["depthHypothesisFractions"].items():
        products = [fraction * half_depth for fraction in fraction_range for half_depth in half_depth_range]
        depth_ranges[component] = {
            "zOffsetCharacterHeightRange": [round(min(products), 7), round(max(products), 7)],
            "sourceStatus": "INFERRED_BOUNDED_CANDIDATE_NOT_MEASURED",
            "fractionOfCranialHalfDepth": fraction_range,
            "uncertainty": "HIGH",
            "provenance": "Explicit candidate parameter bounds applied to transformed CVR-01 high-uncertainty cranial depth interval [0.09,0.11]; not a source measurement or accepted anatomy.",
        }

    cross_sections = []
    for section in r1b_vol["observedFrontWidthSections"]:
        y = float(section["sourceImageY"])
        width = float(section["widthPixels"])
        center_x = (float(section["sourceLeftX"]) + float(section["sourceRightX"])) / 2.0
        cross_sections.append({
            "sourceImageY": int(y),
            "centerSourcePixels": [center_x, y],
            "centerR1BCharacterHeightXY": [
                round((center_x - r1b_pivot[0]) / pixel_height, 7),
                round((r1b_pivot[1] - y) / pixel_height, 7),
            ],
            "widthPixels": width,
            "widthCharacterHeight": round(width / pixel_height, 7),
            "heightPositionCharacterHeight": round((r1b_pivot[1] - y) / pixel_height, 7),
            "depth": None,
            "evidenceStatus": "OBSERVED_DERIVED_FROM_R1_MANUAL_FACE_MASK",
        })
    volume_constraints = {
        "schema": "TSA-EXVID-CVR01R1C-VOLUME-CONSTRAINTS/v1.0",
        "status": "PREPARATION_ONLY_NO_MESH",
        "coordinateReconciliation": "coordinate_reconciliation.json#transformedCVR01HeadProfile",
        "centerline": {
            "landmarkIds": list(centerline_landmarks),
            "pointsSourcePixels": [[float(v) for v in landmarks[name]] for name in centerline_landmarks],
            "pointsR1BCharacterHeightXY": [
                [round((landmarks[name][0] - r1b_pivot[0]) / pixel_height, 7),
                 round((r1b_pivot[1] - landmarks[name][1]) / pixel_height, 7)]
                for name in centerline_landmarks
            ],
            "depth": None,
            "evidenceStatus": "OBSERVED_DERIVED_2D__DEPTH_UNKNOWN",
        },
        "observedFaceCrossSections": cross_sections,
        "transformedLegacyCranialSections": transformed_head["sections"],
        "componentDimensions": {
            item["id"]: {
                "sourceRegions": item["regionIds"],
                "widthCharacterHeight": round(max(regions[rid]["boundingBoxPixels"][2] for rid in item["regionIds"]) / pixel_height, 7),
                "heightCharacterHeight": round(max(regions[rid]["boundingBoxPixels"][3] for rid in item["regionIds"]) / pixel_height, 7),
                "depth": None,
                "evidenceStatus": "OBSERVED_2D_WIDTH_HEIGHT__DEPTH_UNKNOWN",
            }
            for item in profile_config["anatomicalComponents"]
        },
        "depthHypotheses": {
            "basis": {
                "cranialFullDepthCharacterHeightRange": [round(min(old_head_depths), 7), round(max(old_head_depths), 7)],
                "cranialHalfDepthCharacterHeightRange": [round(v, 7) for v in half_depth_range],
                "status": "INFERRED_HIGH_UNCERTAINTY_CVR01_CANDIDATE",
            },
            "componentBounds": depth_ranges,
            "unknownsRemainUnknown": [
                "absolute front-camera calibration",
                "jaw hinge depth",
                "orbital cavity depth",
                "facial surface relief ground truth",
                "rear cranium and scalp geometry",
            ],
        },
        "attachments": [
            {"parent":"cranial_vault","child":"face_surface","anchor":"visible forehead/face region","evidenceStatus":"INFERRED"},
            {"parent":"face_surface","child":"jaw_mandible","anchor":"chin_lowest and visible face mask","evidenceStatus":"MIXED_OBSERVED_INFERRED"},
            {"parent":"eye_socket_left","child":"eye_left","anchor":"left_eye_center","evidenceStatus":"OBSERVED_2D_INFERRED_DEPTH"},
            {"parent":"eye_socket_right","child":"eye_right","anchor":"right_eye_center","evidenceStatus":"OBSERVED_2D_INFERRED_DEPTH"},
            {"parent":"nose_root","child":"nose_tip","anchor":"nose_bridge_center to nose_tip","evidenceStatus":"OBSERVED_2D_INFERRED_RELIEF"},
            {"parent":"primary_hair_mass","child":"secondary_hair_locks","anchor":"mask endpoint nearest attachment landmark","evidenceStatus":"INFERRED_FLOW"},
            {"parent":"jaw_mandible","child":"neck","anchor":"neck_visible_top","evidenceStatus":"PARTLY_OBSERVED"},
        ],
        "surfaceCurvature": {
            "2dBoundaryCurvature": {
                item["id"]: next(iter(item["boundRegionMeasurements"]))["2dBoundaryCurvatureInverseCharacterHeight"]
                for item in component_records if item["boundRegionMeasurements"]
            },
            "3dPrincipalCurvature": "UNKNOWN",
            "candidateRadiusFractionOfLocalWidth": [0.4, 1.5],
            "candidateRadiusEvidenceStatus": "INFERRED_BOUNDED_ENGINEERING_PARAMETER_NOT_OBSERVED",
        },
        "semanticRelationships": [
            "Face midline links forehead, nose bridge/tip, cupid bow, and chin landmarks.",
            "Eye components remain independent left/right nodes to preserve measured asymmetry.",
            "Jaw-parent transforms drive mouth/lip and neck landmarks; cranial parent drives scalp and hair locks.",
            "Observed surface masks and inferred attachments/depths remain separately tagged.",
        ],
        "sourceNonMeasurements": source_non_measurements,
    }

    write_json(out / "anatomical_structure.json", anatomy)
    write_json(out / "anatomical_relationships.json", relationship_data)
    write_json(out / "coordinate_reconciliation.json", coordinate_transform)
    write_json(out / "hair_flow_profiles.json", hair_output)
    write_json(out / "volume_constraints.json", volume_constraints)
    render_construction(
        source_image=source_image,
        regions=regions,
        landmarks=landmarks,
        annotations=annotation_regions,
        profile_config=profile_config,
        hair_profiles=hair_profiles,
        face_bbox=face_bbox,
        results_dir=results,
    )

    manifest = {"schema":"TSA-EXVID-CVR01R1C-ARTIFACTS/v1.0","files":{}}
    for path in sorted(out.iterdir()):
        if path.is_file() and path.name != "artifact_manifest.json":
            manifest["files"][path.name] = sha256(path)
    for path in sorted(results.iterdir()):
        if path.is_file() and path.name != "artifact_manifest.json":
            manifest["files"][f"results/{path.name}"] = sha256(path)
    write_json(results / "artifact_manifest.json", manifest)
    print(json.dumps({
        "output": str(out),
        "components": len(component_records),
        "relationships": len(all_bound_relations),
        "hairProfiles": len(hair_profiles),
        "frontRegions": len(regions),
        "frontLandmarks": len(landmarks),
        "crossSections": len(cross_sections),
        "images": len(list(results.glob("*.png"))),
        "profileXCenterTransformed": round(float(transformed_old_center[0]), 8),
        "parentTransformProbe": relationship_data["parentTransformProbe"]["validation"],
    }, indent=2))


def _ancestor_chain(node_id: str, nodes: dict[str, dict[str, Any]]) -> list[str]:
    result = [node_id]
    seen = {node_id}
    parent = nodes[node_id].get("parentId")
    while parent is not None:
        if parent in seen:
            raise ValueError(f"Cycle detected while tracing node {node_id}")
        if parent not in nodes:
            raise KeyError(f"Missing anatomy parent {parent}")
        result.append(parent)
        seen.add(parent)
        parent = nodes[parent].get("parentId")
    return result


if __name__ == "__main__":
    main()
