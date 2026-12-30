#!/usr/bin/env python3
"""Build six cumulative, source-bound 2D head construction stages."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from shape_library import (
    Frame2D,
    almond,
    camera_point_visibility,
    circle,
    ellipse,
    fit_contour_curve,
    project_orthographic,
    project_perspective,
    offset_shapes,
    polygon,
    polyline_distances,
)


ROOT = Path(__file__).resolve().parents[3]
CONSTRUCTIVE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = CONSTRUCTIVE / "results"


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


def contours_for(region: dict[str, Any]) -> list[np.ndarray]:
    return [
        np.asarray(contour["points"], dtype=np.float64)
        for contour in region["rasterContours"]
        if len(contour["points"]) >= 3
    ]


def _draw_polyline(
    draw: ImageDraw.ImageDraw,
    points: np.ndarray,
    crop: tuple[int, int, int, int],
    origin: tuple[int, int],
    scale: float,
    color: tuple[int, int, int],
    width: int = 2,
    closed: bool = True,
) -> None:
    x0, y0, _, _ = crop
    ox, oy = origin
    mapped = [
        (ox + (float(p[0]) - x0) * scale, oy + (float(p[1]) - y0) * scale)
        for p in points
    ]
    if len(mapped) > 1:
        draw.line(mapped + ([mapped[0]] if closed else []), fill=color, width=width, joint="curve")


def _color(hex_color: str) -> tuple[int, int, int]:
    return tuple(int(hex_color[index : index + 2], 16) for index in (1, 3, 5))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    input_dir = root / "development" / "cvr01r" / "perception"
    source_dir = root / "development" / "cvr01" / "references"
    profile_path = root / "development" / "cvr01" / "results" / "volumetric_profile.json"
    config = read_json(CONSTRUCTIVE / "pilot_head.v1.json")
    annotations_path = input_dir / "annotations.v1.json"
    measurements_path = input_dir / "results" / "measurements.json"
    manifest_path = input_dir / "results" / "artifact_manifest.json"
    front_path = source_dir / "front.png"
    side_back_path = source_dir / "side-back-hypotheses.png"
    profile = read_json(profile_path)
    measurements = read_json(measurements_path)
    manifest = read_json(manifest_path)

    expected_source_hashes = config["sourceBindings"]
    actual_front_hash, actual_side_back_hash = sha256(front_path), sha256(side_back_path)
    if actual_front_hash != expected_source_hashes["front"]:
        raise ValueError(f"Front reference hash mismatch: {actual_front_hash}")
    if actual_side_back_hash != expected_source_hashes["sideBackHypotheses"]:
        raise ValueError(f"Side/back hypothesis hash mismatch: {actual_side_back_hash}")
    if sha256(annotations_path) != manifest["annotationsSha256"]:
        raise ValueError("Annotation hash does not match the CVR-01R.1 artifact manifest")
    if sha256(measurements_path) != manifest["measurementSha256"]:
        raise ValueError("Measurement hash does not match the CVR-01R.1 artifact manifest")
    if measurements["sourceHashes"]["front"] != actual_front_hash:
        raise ValueError("CVR-01R.1 measurements are not bound to this front source")
    if profile["profiles"]["head"]["uncertainty"] != "HIGH":
        raise ValueError("CVR-01 head profile uncertainty changed; review before reuse")

    source = Image.open(front_path).convert("RGB")
    source_width, source_height = source.size
    regions = {item["id"]: item for item in measurements["regions"] if item["view"] == "front"}
    landmarks = {
        item["id"]: np.asarray(item["point"], dtype=np.float64)
        for item in measurements["landmarks"]
        if item["view"] == "front"
    }

    def region_contours(region_id: str) -> list[np.ndarray]:
        if region_id not in regions:
            raise KeyError(f"Missing measured front region: {region_id}")
        return contours_for(regions[region_id])

    def landmark(name: str) -> np.ndarray:
        if name not in landmarks:
            raise KeyError(f"Missing measured front landmark: {name}")
        return landmarks[name]

    eye_left, eye_right = landmark("left_eye_center"), landmark("right_eye_center")
    frame = Frame2D.from_eye_line(eye_left, eye_right)
    eye_parameter_targets = [
        "front_eye_lid_left", "front_eye_lid_right",
        "front_eye_white_left", "front_eye_white_right",
        "front_iris_left", "front_iris_right",
        "front_pupil_left", "front_pupil_right",
    ]
    source_shapes = {
        region_id: contours[0]
        for region_id in regions
        if (contours := region_contours(region_id))
    }
    isolation_delta = np.asarray(frame.v_axis) * 2.0
    transformed_shapes = offset_shapes(source_shapes, eye_parameter_targets, isolation_delta)
    isolated_ids = [
        region_id for region_id in source_shapes
        if not np.array_equal(source_shapes[region_id], transformed_shapes[region_id])
    ]
    if set(isolated_ids) != set(eye_parameter_targets):
        raise ValueError(f"Local eye-line parameter isolation failed: {isolated_ids}")
    eye_roll_image = math.degrees(math.atan2(eye_right[1] - eye_left[1], eye_right[0] - eye_left[0]))
    face_bbox = regions["front_face_skin"]["boundingBoxPixels"]
    hair_bbox = regions["front_hair_silhouette"]["boundingBoxPixels"]
    face_contours = region_contours("front_face_skin")
    primary_face = max(face_contours, key=lambda points: cv2.contourArea(points.astype(np.float32)))
    x, y, w, h = map(float, face_bbox)
    hx, hy, hw, hh = map(float, hair_bbox)

    jaw_points = primary_face[primary_face[:, 1] >= 205]
    jaw_sample_y = [215.0, 230.0]
    jaw_sides: dict[str, list[float]] = {}
    for row in jaw_sample_y:
        row_points = jaw_points[np.abs(jaw_points[:, 1] - row) <= 4.0]
        if len(row_points):
            left_point = row_points[np.argmin(row_points[:, 0])]
            right_point = row_points[np.argmax(row_points[:, 0])]
            jaw_sides[f"{row:g}"] = [left_point.tolist(), right_point.tolist()]
    chin = landmark("chin_lowest")
    jaw_vertices = [landmark("left_cheek_apex")]
    if "215" in jaw_sides:
        jaw_vertices.append(jaw_sides["215"][0])
    if "230" in jaw_sides:
        jaw_vertices.append(jaw_sides["230"][0])
    jaw_vertices.append(chin)
    if "230" in jaw_sides:
        jaw_vertices.append(jaw_sides["230"][1])
    if "215" in jaw_sides:
        jaw_vertices.append(jaw_sides["215"][1])
    jaw_vertices.append(landmark("right_cheek_apex"))

    eye_shapes = []
    for side, outer_name, inner_name, region_id in (
        ("left", "left_eye_outer_canthus", "left_eye_inner_canthus", "front_eye_lid_left"),
        ("right", "right_eye_outer_canthus", "right_eye_inner_canthus", "front_eye_lid_right"),
    ):
        endpoints = (landmark(outer_name), landmark(inner_name))
        height_from_mask = regions[region_id]["boundingBoxPixels"][3]
        eye_shapes.append((side, almond(*endpoints, max(2.0, height_from_mask * 0.5))))

    face_center = np.asarray((512.0, 1510.0), dtype=np.float64)
    pixels_per_unit = float(config["units"]["pixelsPerCharacterHeight"])
    camera = config["projectionModel"]
    camera_distance = float(camera["perspectiveCameraDistanceCharacterHeights"])
    focal_length = float(camera["perspectiveFocalLengthPixels"])
    contour_fit_metrics = []
    for region_id, region in regions.items():
        for contour_index, raw_contour in enumerate(region_contours(region_id)):
            smooth, strategy = fit_contour_curve(
                raw_contour,
                config["shapeParameters"]["contourFitEpsilonPixels"],
                config["shapeParameters"]["bezierSamplesPerEdge"],
            )
            forward = polyline_distances(raw_contour, smooth)
            reverse = polyline_distances(smooth, raw_contour)
            contour_fit_metrics.append({
                "regionId": region_id,
                "contourIndex": contour_index,
                "sourceToFitMeanPixels": round(float(forward.mean()), 4),
                "sourceToFitMaxPixels": round(float(forward.max()), 4),
                "fitToSourceMaxPixels": round(float(reverse.max()), 4),
                "tolerancePixels": config["shapeParameters"]["contourFitEpsilonPixels"],
                "strategy": strategy,
                "interpretation": "Observed bidirectional contour residual; not a semantic-perception accuracy score."
            })

    def source_pixel_to_head_local(point: np.ndarray, depth: float = 0.0) -> np.ndarray:
        px, py = map(float, point)
        return np.asarray(((px - face_center[0]) / pixels_per_unit,
                           (face_center[1] - py) / pixels_per_unit,
                           depth), dtype=np.float64)

    projected_errors = []
    projected_landmarks = []
    for name, point in landmarks.items():
        local3d = source_pixel_to_head_local(point)
        ortho = project_orthographic(local3d, face_center, pixels_per_unit)
        persp = project_perspective(local3d, face_center, focal_length, camera_distance)
        projected_errors.append((float(np.linalg.norm(ortho - point)), float(np.linalg.norm(persp - point))))
        projected_landmarks.append({
            "id": name,
            "sourceImagePixels": [round(float(value), 4) for value in point],
            "headLocalCharacterHeightsXYZ": [round(float(value), 7) for value in local3d],
            "orthographicProjectedPixels": [round(float(value), 4) for value in ortho],
            "perspectiveProjectedPixels": [round(float(value), 4) for value in persp],
            "cameraPlaneState": camera_point_visibility(local3d, camera_distance),
            "sourceObservation": "VISIBLE_IN_FRONT_REFERENCE",
            "3dSurfaceOcclusion": "NOT_COMPUTED_NO_SURFACE",
        })
    reprojection_ortho = max(item[0] for item in projected_errors)
    reprojection_perspective = max(item[1] for item in projected_errors)

    stages = config["constructionStages"]
    stage_shape_ids: list[str] = []
    stage_files: list[dict[str, Any]] = []
    tile_size = (720, 590)
    crop = (330, 0, 690, 300)
    scale = 1.78
    image_origin = (34, 36)
    shape_colors = {
        "face": (239, 196, 92),
        "features": (255, 124, 145),
        "hair": (184, 148, 255),
        "guide": (66, 197, 245),
        "scaffold": (83, 214, 197),
        "contour": (184, 148, 255),
        "final": (255, 204, 85),
    }

    for index, stage in enumerate(stages):
        tile = Image.new("RGB", tile_size, (20, 25, 34))
        draw = ImageDraw.Draw(tile)
        x0, y0, x1, y1 = crop
        crop_image = source.crop((x0, y0, x1, y1)).resize(
            (round((x1 - x0) * scale), round((y1 - y0) * scale)), Image.Resampling.LANCZOS
        )
        tile.paste(crop_image, image_origin)
        draw.text((34, 8), stage["title"], fill=(240, 244, 250), font=ImageFont.load_default())
        display_origin = image_origin
        if index == 0:
            cranium = ellipse((x + w / 2, y + h / 2), (w / 2, h / 2), samples=100)
            hair_mass = ellipse((hx + hw / 2, hy + hh / 2), (hw / 2, hh / 2), samples=100)
            _draw_polyline(draw, hair_mass, crop, display_origin, scale, shape_colors["scaffold"], 3)
            _draw_polyline(draw, cranium, crop, display_origin, scale, shape_colors["scaffold"], 3)
            _draw_polyline(
                draw, polygon(jaw_vertices), crop, display_origin, scale,
                shape_colors["scaffold"], 3, closed=False,
            )
            for name in ("left_ear_top", "right_ear_top"):
                anchor = landmark(name)
                _draw_polyline(draw, circle(anchor, 5.0, 32), crop, display_origin, scale, shape_colors["scaffold"], 2)
            stage_shape_ids.extend(("cranium_oval", "jaw_wedge", "hair_mass_oval", "ear_anchors"))
        elif index == 1:
            _draw_polyline(draw, primary_face, crop, display_origin, scale, shape_colors["face"], 3)
            draw.rectangle(
                (display_origin[0] + (x - x0) * scale, display_origin[1] + (y - y0) * scale,
                 display_origin[0] + (x + w - x0) * scale, display_origin[1] + (y + h - y0) * scale),
                outline=shape_colors["guide"], width=2,
            )
            for _, eye in eye_shapes:
                _draw_polyline(draw, eye, crop, display_origin, scale, shape_colors["features"], 2)
            point = landmark("chin_lowest")
            sx = display_origin[0] + (point[0] - x0) * scale
            sy = display_origin[1] + (point[1] - y0) * scale
            draw.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=shape_colors["face"])
            stage_shape_ids.extend(("face_contour", "face_bounds", "eye_pair", "chin_anchor", "feature_spacings"))
        elif index == 2:
            _draw_polyline(draw, primary_face, crop, display_origin, scale, shape_colors["face"], 2)
            line_start = landmark("left_eye_center")
            line_end = landmark("right_eye_center")
            draw.line(
                (display_origin[0] + (line_start[0] - x0) * scale,
                 display_origin[1] + (line_start[1] - y0) * scale,
                 display_origin[0] + (line_end[0] - x0) * scale,
                 display_origin[1] + (line_end[1] - y0) * scale),
                fill=shape_colors["guide"], width=3,
            )
            axis_top = landmark("forehead_center")
            axis_bottom = landmark("chin_lowest")
            draw.line(
                (display_origin[0] + (axis_top[0] - x0) * scale,
                 display_origin[1] + (axis_top[1] - y0) * scale,
                 display_origin[0] + (axis_bottom[0] - x0) * scale,
                 display_origin[1] + (axis_bottom[1] - y0) * scale),
                fill=shape_colors["guide"], width=2,
            )
            for axis, color in ((frame.u_axis, shape_colors["guide"]), (frame.v_axis, shape_colors["features"])):
                a = np.asarray(frame.origin)
                b = a + np.asarray(axis) * 55.0
                draw.line(
                    (display_origin[0] + (a[0] - x0) * scale, display_origin[1] + (a[1] - y0) * scale,
                     display_origin[0] + (b[0] - x0) * scale, display_origin[1] + (b[1] - y0) * scale),
                    fill=color, width=2,
                )
            stage_shape_ids.extend(("eye_axis", "facial_centerline", "local_frame_axes", "landmark_guides"))
        elif index == 3:
            for region_id in (
                config["featureRegions"]["brows"] + config["featureRegions"]["eyes"]
                + config["featureRegions"]["eyeNested"] + config["featureRegions"]["nose"]
                + config["featureRegions"]["lips"] + config["featureRegions"]["ears"]
                + [config["featureRegions"]["neck"]]
            ):
                for contour in region_contours(region_id):
                    _draw_polyline(draw, contour, crop, display_origin, scale, shape_colors["features"], 2)
            for point_name in ("left_cheek_apex", "right_cheek_apex"):
                point = landmark(point_name)
                r = 3
                draw.ellipse(
                    (display_origin[0] + (point[0] - x0) * scale - r,
                     display_origin[1] + (point[1] - y0) * scale - r,
                     display_origin[0] + (point[0] - x0) * scale + r,
                     display_origin[1] + (point[1] - y0) * scale + r),
                    fill=shape_colors["face"],
                )
            stage_shape_ids.extend(stage["adds"])
        elif index == 4:
            for region_id in config["featureRegions"]["hairLocks"]:
                for contour in region_contours(region_id):
                    smooth, _ = fit_contour_curve(
                        contour,
                        config["shapeParameters"]["contourFitEpsilonPixels"],
                        config["shapeParameters"]["bezierSamplesPerEdge"],
                    )
                    _draw_polyline(draw, smooth, crop, display_origin, scale, shape_colors["hair"], 2)
            for region_id in (config["featureRegions"]["hair"], config["featureRegions"]["face"]):
                for contour in region_contours(region_id):
                    smooth, _ = fit_contour_curve(
                        contour,
                        config["shapeParameters"]["contourFitEpsilonPixels"],
                        config["shapeParameters"]["bezierSamplesPerEdge"],
                    )
                    _draw_polyline(draw, smooth, crop, display_origin, scale, shape_colors["contour"], 2)
            stage_shape_ids.extend(stage["adds"])
        else:
            colors = {
                "front_face_skin": shape_colors["face"],
                "front_hair_silhouette": shape_colors["hair"],
            }
            for region_id in config["featureRegions"]["hairLocks"]:
                colors.setdefault(region_id, shape_colors["hair"])
            for region_id, region in regions.items():
                color = colors.get(
                    region_id,
                    shape_colors["features"] if any(
                        token in region_id for token in ("eye", "brow", "nose", "nostril", "lip", "ear", "neck")
                    ) else shape_colors["final"],
                )
                for contour in region_contours(region_id):
                    _draw_polyline(draw, contour, crop, display_origin, scale, color, 2)
            label_names = (
                ("left_eye_center", "L eye"),
                ("right_eye_center", "R eye"),
                ("nose_tip", "nose"),
                ("cupid_bow", "mouth"),
                ("chin_lowest", "chin"),
            )
            for name, label in label_names:
                point = landmark(name)
                sx = display_origin[0] + (point[0] - x0) * scale
                sy = display_origin[1] + (point[1] - y0) * scale
                draw.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(255, 255, 255))
                draw.text((sx + 5, sy - 10), label, fill=(255, 255, 255), font=ImageFont.load_default())
            stage_shape_ids.extend(stage["adds"])
        stage_name = f"stage_{index + 1:02d}.png"
        tile.save(output / stage_name, optimize=False)
        stage_files.append({
            "id": stage["id"],
            "title": stage["title"],
            "dependsOn": stage["dependsOn"],
            "adds": stage["adds"],
            "image": stage_name,
        })

    contact = Image.new("RGB", (tile_size[0] * 3, tile_size[1] * 2), (12, 16, 23))
    for index in range(6):
        with Image.open(output / f"stage_{index + 1:02d}.png") as tile:
            contact.paste(tile.convert("RGB"), ((index % 3) * tile_size[0], (index // 3) * tile_size[1]))
    contact.save(output / "construction_contact_sheet.png", optimize=False)

    reference_overlay = source.copy()
    overlay = Image.new("RGBA", reference_overlay.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for region_id, region in regions.items():
        color = (184, 148, 255, 230) if "hair" in region_id else (255, 204, 85, 230)
        for contour in region_contours(region_id):
            points = [tuple(map(float, item)) for item in contour]
            overlay_draw.line(points + [points[0]], fill=color, width=2)
    reference_overlay = Image.alpha_composite(reference_overlay.convert("RGBA"), overlay).convert("RGB")
    reference_overlay.save(output / "construction_overlay_full_reference.png", optimize=False)
    head_overlay = reference_overlay.crop(crop).resize(
        (round((crop[2] - crop[0]) * scale), round((crop[3] - crop[1]) * scale)),
        Image.Resampling.LANCZOS,
    )
    draw = ImageDraw.Draw(head_overlay)
    for name, point in landmarks.items():
        px, py = map(float, point)
        sx, sy = (px - crop[0]) * scale, (py - crop[1]) * scale
        draw.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(255, 255, 255))
        aliases = {
            "left_eye_center": "L eye",
            "right_eye_center": "R eye",
            "nose_tip": "nose",
            "cupid_bow": "mouth",
            "chin_lowest": "chin",
        }
        if name in aliases:
            draw.text((sx + 5, sy + 2), aliases[name], fill=(255, 255, 255), font=ImageFont.load_default())
    head_overlay.save(output / "construction_overlay.png", optimize=False)

    face_mask = np.zeros((source_height, source_width), dtype=np.uint8)
    cv2.fillPoly(face_mask, [primary_face.round().astype(np.int32)], 255)
    row_sections = []
    for row in config["volumetricPreparation"]["frontWidthSectionsFromMaskRows"]:
        xs = np.flatnonzero(face_mask[int(row)] > 0)
        row_sections.append({
            "sourceImageY": int(row),
            "sourceLeftX": int(xs[0]) if len(xs) else None,
            "sourceRightX": int(xs[-1]) if len(xs) else None,
            "widthPixels": int(xs[-1] - xs[0] + 1) if len(xs) else 0,
            "depth": None,
            "evidenceStatus": "MEASURED_FRONT_MASK_WIDTH__DEPTH_UNMEASURED",
        })

    local_landmarks = []
    for name, point in landmarks.items():
        local2d = frame.to_local((point,))[0]
        local3d = source_pixel_to_head_local(point)
        local_landmarks.append({
            "id": name,
            "sourceImagePixels": [round(float(point[0]), 4), round(float(point[1]), 4)],
            "faceLocalPixels": [round(float(local2d[0]), 4), round(float(local2d[1]), 4)],
            "headLocalCharacterHeightsXY": [round(float(local3d[0]), 7), round(float(local3d[1]), 7)],
            "depth": None,
            "evidenceStatus": "OBSERVED_2D__DEPTH_UNMEASURED",
        })
    volume_sections = profile["profiles"]["head"]["sections"]
    volume_output = {
        "schema": "TSA-EXVID-CVR01R1B-VOLUMETRIC-PREPARATION/v1.0",
        "status": "PREPARATION_ONLY_NO_MESH",
        "sourceBindings": {
            "front": actual_front_hash,
            "sideBackHypotheses": actual_side_back_hash,
            "perceptionAnnotationSha256": manifest["annotationsSha256"],
            "perceptionMeasurementsSha256": manifest["measurementSha256"],
        },
        "sourceViewPolicy": "Front is the identity authority. Side/back composite remains an unaligned hypothesis and is not fused into coordinates.",
        "coordinateSystem": {
            "2d":"source pixels, origin top-left, +Y down",
            "headLocal":"character-height units around face registration center x=512,y=1510; +Y up; +Z toward front",
            "pixelToHeadLocal":"x=(sourceX-512)/1470; y=(1510-sourceY)/1470; z is unknown unless separately hypothesized"
        },
        "observedFrontWidthSections": row_sections,
        "inheritedCranialDepthHypothesis": {
            "source": "development/cvr01/results/volumetric_profile.json#profiles.head",
            "uncertainty": profile["profiles"]["head"]["uncertainty"],
            "shape": profile["profiles"]["head"]["shape"],
            "sections": volume_sections,
            "unchanged": True,
            "interpretation": "Existing high-uncertainty CVR-01 hypothesis only; not validated depth and not extended to jaw, face features, ears, hair rear or neck."
        },
        "measuredLandmarks": local_landmarks,
        "sourceDeclaredOcclusions": measurements["occlusions"],
        "componentPlans": config["volumetricPreparation"]["componentPlans"],
        "attachmentConstraints": [
            {"child":"jaw_chin","parent":"cranium","anchor":"chin_lowest","status":"2D visible relation; 3D joint/depth not measured"},
            {"child":"eyes_nose_lips","parent":"front_face_skin","anchor":"measured source landmarks","status":"2D observed nesting; depth offsets not measured"},
            {"child":"hair_locks","parent":"front_hair_silhouette","anchor":"visible scalp/lock contours","status":"2D visible attachment only; hidden scalp extent unknown"},
            {"child":"neck","parent":"jaw_chin","anchor":"neck_visible_top","status":"visible front relation; lower neck occluded by scarf"}
        ],
        "prohibitedInference": [
            "No side/back view alignment",
            "No unobserved skull, jaw, nose, ear or hair-back depth",
            "No 3D mesh, surface, or geometry output"
        ],
    }
    write_json(output / "volumetric_preparation.json", volume_output)

    construction_output = {
        "schema": "TSA-EXVID-CVR01R1B-CONSTRUCTION-SEQUENCE/v1.0",
        "sourceBindings": {
            "front": actual_front_hash,
            "sideBackHypotheses": actual_side_back_hash,
            "annotationsSha256": manifest["annotationsSha256"],
            "measurementsSha256": manifest["measurementSha256"],
            "measurementUtilitySha256": manifest["measurementUtilitySha256"],
        },
        "method": "Reusable deterministic 2D shape scaffold, measurement-bound construction sequence, mask contour fit, and explicit camera projection. Semantic masks/landmarks are reused from manual CVR-01R.1 annotation; this utility does not infer semantic labels.",
        "sourceImageSizePixels": [source_width, source_height],
        "faceLocalFrame": {
            "originImagePixels": [round(float(v), 4) for v in frame.origin],
            "uAxisImagePixels": [round(float(v), 8) for v in frame.u_axis],
            "vAxisImagePixels": [round(float(v), 8) for v in frame.v_axis],
            "axisConvention": "u follows left-to-right measured eye line; v is perpendicular and positive down in image coordinates",
            "imageEyeLineRollDegrees": round(float(eye_roll_image), 6),
            "yawEstimateDegrees": None,
            "pitchEstimateDegrees": None,
            "poseCaveat": "The nominal camera pose is a registration setting, not a recovered head pose. Unaligned side/back hypotheses do not resolve yaw or pitch."
        },
        "projectionModel": {
            **camera,
            "sourceCoordinateToHeadLocal": "x=(sourceX-512)/1470; y=(1510-sourceY)/1470; z=0 only for front-image reprojection, not a depth claim",
            "landmarkMaximumReprojectionErrorPixels": {
                "orthographic": round(reprojection_ortho, 10),
                "perspectiveAtFrontRegistration": round(reprojection_perspective, 10),
            },
            "perspectiveDepthBehavior": "Depth changes projected scale by focalLength/(cameraDistance-z); z is a hypothesis input only."
        },
        "projectedLandmarks": projected_landmarks,
        "visibilityModel": {
            "frontReference": "All supplied front landmarks are source-observed; mask visibility remains the manual CVR-01R.1 annotation.",
            "cameraPlaneCheck": "Classifies a mathematical point as in front of or on/behind the perspective camera plane.",
            "surfaceOcclusion": "NOT_COMPUTED; there is no 3D surface and unknown depth must not be used to claim occlusion."
        },
        "constructionStages": stage_files,
        "inputCounts": {
            "frontRegions": len(regions),
            "frontLandmarks": len(landmarks),
            "manualPerceptionRegions": sum(1 for item in regions.values() if item["semanticMethod"] == "MANUAL_VISUAL_POLYGON"),
        },
        "contourFitTolerancePixels": config["shapeParameters"]["contourFitEpsilonPixels"],
        "contourFitQuality": contour_fit_metrics,
        "localParameterIsolation": {
            "parameter": "eyeLineLocalOverridePixels",
            "affectedFeatureIds": ["front_eye_lid_left","front_eye_lid_right","front_eye_white_left","front_eye_white_right","front_iris_left","front_iris_right","front_pupil_left","front_pupil_right"],
            "untouchedFeatureIds": ["front_face_skin","front_hair_silhouette","front_nose_bridge","front_lip_upper","front_lip_lower","front_neck_visible"],
            "default": config["shapeParameters"]["eyeLineLocalOverridePixels"],
            "implementedBy": "The reusable transform/deformation operations take explicit point sets; this pilot parameter is declared for the affected eye group and does not mutate source annotations."
            ,"verification": {
                "testOffsetPixelsAlongLocalV": 2.0,
                "changedFeatureIds": sorted(isolated_ids),
                "unchangedFeatureIds": sorted(set(source_shapes).difference(isolated_ids)),
                "sourceAnnotationsMutated": False,
            }
        },
        "outputs": {
            "contactSheet": "construction_contact_sheet.png",
            "headOverlay": "construction_overlay.png",
            "fullReferenceOverlay": "construction_overlay_full_reference.png",
            "volumetricPreparation": "volumetric_preparation.json"
        },
        "limitations": [
            "Perception semantics and contours remain manual CVR-01R.1 annotations and are not independently validated by this construction utility.",
            "A 2D fitted contour or construction scaffold is not a 3D surface and does not establish visual fidelity of a reconstructed character.",
            "The side/back composite remains unaligned; hidden surfaces and absolute depth are unresolved."
        ]
    }
    write_json(output / "construction_sequence.json", construction_output)

    manifest_output = {
        "schema": "TSA-EXVID-CVR01R1B-OUTPUTS/v1.0",
        "files": {},
    }
    for path in sorted(output.iterdir()):
        if path.is_file() and path.name != "artifact_manifest.json":
            manifest_output["files"][path.name] = sha256(path)
    write_json(output / "artifact_manifest.json", manifest_output)
    print(json.dumps({
        "output": str(output),
        "frontRegions": len(regions),
        "frontLandmarks": len(landmarks),
        "stages": len(stage_files),
        "orthographicMaxReprojectionErrorPx": round(reprojection_ortho, 10),
        "perspectiveMaxReprojectionErrorPx": round(reprojection_perspective, 10),
        "files": len(manifest_output["files"]),
    }, indent=2))


if __name__ == "__main__":
    main()
