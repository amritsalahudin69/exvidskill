#!/usr/bin/env python3
"""Rasterize manually traced image regions and derive repeatable pixel metrics."""

import argparse
import hashlib
import json
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
ANNOTATIONS = HERE / "annotations.v1.json"
SOURCES = ROOT / "development" / "cvr01" / "references"
OUTPUT = HERE / "results"


def sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def polygon_mask(width, height, contours):
    mask = np.zeros((height, width), dtype=np.uint8)
    for contour in contours:
        points = np.asarray(contour, dtype=np.int32).reshape((-1, 1, 2))
        if len(points) < 3:
            raise ValueError("each semantic region contour needs at least 3 points")
        if (points[:, 0, 0] < 0).any() or (points[:, 0, 0] >= width).any():
            raise ValueError("contour x coordinate outside source image")
        if (points[:, 0, 1] < 0).any() or (points[:, 0, 1] >= height).any():
            raise ValueError("contour y coordinate outside source image")
        cv2.fillPoly(mask, [points], 255)
    return mask


def contour_records(mask):
    contours, _ = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    return [
        {
            "areaPixels": float(cv2.contourArea(contour)),
            "perimeterPixels": float(cv2.arcLength(contour, True)),
            "points": contour.reshape((-1, 2)).astype(int).tolist(),
        }
        for contour in contours
    ]


def measure_mask(mask, source_size, view, region, face_bbox=None):
    height, width = mask.shape
    area = int(cv2.countNonZero(mask))
    if area == 0:
        raise ValueError("manual contour rasterized to an empty mask: " + region["id"])
    x, y, w, h = [int(v) for v in cv2.boundingRect(mask)]
    moments = cv2.moments(mask, binaryImage=True)
    cx = moments["m10"] / moments["m00"]
    cy = moments["m01"] / moments["m00"]
    cnts = contour_records(mask)
    perimeter = sum(item["perimeterPixels"] for item in cnts)
    result = {
        "id": region["id"],
        "label": region["label"],
        "view": view["id"],
        "parent": region.get("parent"),
        "semanticMethod": "MANUAL_VISUAL_POLYGON",
        "confidence": region.get("confidence", "unrated"),
        "sourceCoordinateFrame": "Original image pixels; origin top-left; no cross-view alignment.",
        "sourcePixelCount": area,
        "sourceImageAreaFraction": area / float(width * height),
        "perimeterPixels": perimeter,
        "centroidPixels": [round(cx, 4), round(cy, 4)],
        "centroidNormalized": [round(cx / width, 7), round(cy / height, 7)],
        "boundingBoxPixels": [x, y, w, h],
        "boundingBoxNormalized": [round(x / width, 7), round(y / height, 7), round(w / width, 7), round(h / height, 7)],
        "aspectRatioWidthOverHeight": round(w / float(h), 7),
        "equivalentCircleRadiusPixels": round((area / np.pi) ** 0.5, 4),
        "rasterContours": cnts,
    }
    if face_bbox and view["id"] == "front":
        fx, fy, fw, fh = face_bbox
        result["relativeToFrontFaceBounds"] = {
            "centroid": [round((cx - fx) / fw, 7), round((cy - fy) / fh, 7)],
            "box": [round((x - fx) / fw, 7), round((y - fy) / fh, 7), round(w / fw, 7), round(h / fh, 7)],
        }
    return result


def overlay_view(image, view_regions, landmarks, labels=True):
    base = np.asarray(image.convert("RGB"), dtype=np.uint8)
    painted = base.copy()
    for region, mask in view_regions:
        color = np.asarray(tuple(int(region["color"][i:i + 2], 16) for i in (1, 3, 5)), dtype=np.float32)
        active = mask > 0
        painted[active] = (painted[active].astype(np.float32) * .55 + color * .45).astype(np.uint8)
    for region, mask in view_regions:
        color = tuple(int(region["color"][i:i + 2], 16) for i in (1, 3, 5))
        contours, _ = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(painted, contours, -1, color, 1, cv2.LINE_AA)
    result = Image.fromarray(painted, "RGB")
    draw = ImageDraw.Draw(result)
    for point in landmarks:
        x, y = [int(v) for v in point["point"]]
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 247, 25), outline=(22, 24, 24), width=1)
        if labels:
            draw.text((x + 4, y - 11), point["id"], fill=(10, 10, 10), stroke_width=1, stroke_fill=(255, 255, 255))
    return result


def crop_head(image, view_id):
    if view_id == "front":
        bounds = (340, 0, 650, 310)
    elif view_id == "side_hypothesis":
        bounds = (185, 0, 510, 290)
    else:
        bounds = (895, 0, 1230, 290)
    return image.crop(bounds).resize(((bounds[2] - bounds[0]) * 2, (bounds[3] - bounds[1]) * 2), Image.Resampling.LANCZOS)


def build_contact_sheet(crops, output):
    panel_w, panel_h = 660, 650
    sheet = Image.new("RGB", (panel_w * 2, panel_h * 2), (243, 244, 246))
    titles = [
        ("front", "FRONT - OBSERVED PRIMARY"),
        ("front_overlay", "FRONT - MANUAL SEGMENTATION"),
        ("side", "SIDE - INFERRED, NOT ALIGNED"),
        ("back", "BACK - INFERRED, NOT ALIGNED"),
    ]
    for index, (key, title) in enumerate(titles):
        x0, y0 = (index % 2) * panel_w, (index // 2) * panel_h
        draw = ImageDraw.Draw(sheet)
        draw.text((x0 + 12, y0 + 10), title, fill=(20, 32, 42))
        im = crops[key].convert("RGB")
        scale = min((panel_w - 20) / im.width, (panel_h - 45) / im.height)
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0 + (panel_w - im.width) // 2, y0 + 38 + (panel_h - 38 - im.height) // 2))
    sheet.save(output, format="PNG", optimize=True)


def run(annotation_path=ANNOTATIONS, source_dir=SOURCES, output_dir=OUTPUT):
    annotations = json.loads(pathlib.Path(annotation_path).read_text(encoding="utf-8"))
    out = pathlib.Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    views = {v["id"]: v for v in annotations["views"]}
    sources = {}
    masks = {}
    for view in annotations["views"]:
        source = pathlib.Path(source_dir) / view["source"]
        if sha256(source) != view["sourceSha256"]:
            raise ValueError("source SHA-256 mismatch for " + view["id"] + ": " + str(source))
        image = Image.open(source).convert("RGB")
        if image.size != (view["width"], view["height"]):
            raise ValueError("source dimensions mismatch for " + view["id"])
        sources[view["id"]] = image
        (out / "masks" / view["id"]).mkdir(parents=True, exist_ok=True)

    regions_by_view = {view_id: [] for view_id in views}
    region_defs = {region["id"]: region for region in annotations["regions"]}
    measurements = []
    face_bbox = None
    for region in annotations["regions"]:
        view = views[region["view"]]
        mask = polygon_mask(view["width"], view["height"], region["contours"])
        masks[region["id"]] = mask
        mask_path = out / "masks" / view["id"] / (region["id"] + ".png")
        Image.fromarray(mask, "L").save(mask_path, format="PNG", optimize=True)
        regions_by_view[view["id"]].append((region, mask))
        metric = measure_mask(mask, sources[view["id"]].size, view, region)
        measurements.append(metric)
        if region["id"] == "front_face_skin":
            face_bbox = metric["boundingBoxPixels"]
    if face_bbox:
        for metric in measurements:
            if metric["view"] == "front" and metric["id"] != "front_face_skin":
                region = region_defs[metric["id"]]
                metric.update(measure_mask(masks[metric["id"]], sources["front"].size, views["front"], region, face_bbox))
    by_id = {m["id"]: m for m in measurements}
    for metric in measurements:
        parent = metric.get("parent")
        if parent and parent in masks:
            child_mask = masks[metric["id"]] > 0
            parent_mask = masks[parent] > 0
            metric["parentCoverage"] = round(float(np.logical_and(child_mask, parent_mask).sum()) / max(1, child_mask.sum()), 7)
    relation_metrics = []
    for relation in annotations.get("relations", []):
        left, right = relation["subject"], relation["object"]
        if left not in masks or right not in masks:
            continue
        if region_defs[left]["view"] != region_defs[right]["view"]:
            relation_metrics.append({**relation, "comparison": "SEMANTIC_ONLY_UNALIGNED"})
            continue
        a, b = masks[left] > 0, masks[right] > 0
        overlap = int(np.logical_and(a, b).sum())
        relation_metrics.append({
            **relation,
            "overlapPixels": overlap,
            "subjectCoverage": round(overlap / max(1, int(a.sum())), 7),
            "objectCoverage": round(overlap / max(1, int(b.sum())), 7),
        })
    overlays = {}
    for view_id, view in views.items():
        points = [p for p in annotations["landmarks"] if p["view"] == view_id]
        overlay = overlay_view(sources[view_id], regions_by_view[view_id], points, labels=False)
        overlay_path = out / (view_id + "_segmentation_overlay.png")
        overlay.save(overlay_path, format="PNG", optimize=True)
        overlays[view_id] = overlay
        for point in points:
            x, y = point["point"]
            if not (0 <= x < view["width"] and 0 <= y < view["height"]):
                raise ValueError("landmark outside source image: " + point["id"])
    front_crop = crop_head(sources["front"], "front")
    front_overlay_crop = crop_head(overlays["front"], "front")
    side_crop = crop_head(sources["side_hypothesis"], "side_hypothesis")
    side_overlay_crop = crop_head(overlays["side_hypothesis"], "side_hypothesis")
    back_crop = crop_head(sources["back_hypothesis"], "back_hypothesis")
    back_overlay_crop = crop_head(overlays["back_hypothesis"], "back_hypothesis")
    for name, image in (
        ("front_head_detail.png", front_crop),
        ("front_head_overlay.png", front_overlay_crop),
        ("side_head_inferred.png", side_overlay_crop),
        ("back_head_inferred.png", back_overlay_crop),
    ):
        image.save(out / name, format="PNG", optimize=True)
    contact = {
        "front": front_crop,
        "front_overlay": front_overlay_crop,
        "side": side_overlay_crop,
        "back": back_overlay_crop,
    }
    build_contact_sheet(contact, out / "head_detail_contact_sheet.png")
    # Ratios derived from the front-visible face mask are descriptive measurements,
    # not semantic model confidence or a 3D fit.
    metrics_by_id = {m["id"]: m for m in measurements}
    eye_l = metrics_by_id["front_eye_lid_left"]["boundingBoxPixels"]
    eye_r = metrics_by_id["front_eye_lid_right"]["boundingBoxPixels"]
    face = metrics_by_id["front_face_skin"]["boundingBoxPixels"]
    measurements_summary = {
        "schema": "TSA-EXVID-CVR01R1-MEASUREMENTS/v1.0",
        "sourceHashes": {v["id"]: v["sourceSha256"] for v in annotations["views"]},
        "annotationsSha256": sha256(annotation_path),
        "measurementUtilitySha256": sha256(pathlib.Path(__file__)),
        "method": annotations["method"],
        "viewFrames": annotations["views"],
        "regions": measurements,
        "landmarks": [
            {
                **point,
                "normalizedCoordinates": [
                    round(point["point"][0] / views[point["view"]]["width"], 7),
                    round(point["point"][1] / views[point["view"]]["height"], 7),
                ],
                "sourceCoordinateFrame": views[point["view"]]["coordinateFrame"],
            }
            for point in annotations["landmarks"]
        ],
        "relations": relation_metrics,
        "occlusions": annotations.get("occlusions", []),
        "nonMeasurements": annotations.get("nonMeasurements", []),
        "derivedRatios": {
            "front_eye_left_to_right_center_distance_over_face_width":
                round(abs(metrics_by_id["front_eye_lid_left"]["centroidPixels"][0] - metrics_by_id["front_eye_lid_right"]["centroidPixels"][0]) / face[2], 7),
            "left_eye_bbox_width_over_height": round(eye_l[2] / eye_l[3], 7),
            "right_eye_bbox_width_over_height": round(eye_r[2] / eye_r[3], 7),
            "left_to_right_eye_bbox_width": round(eye_l[2] / eye_r[2], 7),
            "face_bbox_width_over_height": round(face[2] / face[3], 7),
            "interpretation": "Ratios are directly computed from traced front-view masks; no depth or cross-view alignment is implied."
        },
        "rejectedConstructionHistory": [
            "CVR-02 construction attempt rejected for visual failure; geometric validity did not validate image perception.",
            "CVR-02R corrective construction attempt rejected for visual failure; no volumetric reconstruction is authorized in this task."
        ],
    }
    json_path = out / "measurements.json"
    json_path.write_text(json.dumps(measurements_summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest_path = out / "artifact_manifest.json"
    artifact_paths = sorted(
        p for p in out.rglob("*")
        if p.is_file() and p not in (json_path, manifest_path)
    )
    manifest = {
        "schema": "TSA-EXVID-CVR01R1-ARTIFACTS/v1.0",
        "measurementSha256": sha256(json_path),
        "annotationsSha256": sha256(annotation_path),
        "measurementUtilitySha256": sha256(pathlib.Path(__file__)),
        "sourceHashes": measurements_summary["sourceHashes"],
        "artifactHashes": {str(p.relative_to(out)): sha256(p) for p in artifact_paths},
        "regionCount": len(measurements),
        "landmarkCount": len(annotations["landmarks"]),
        "maskCount": len(masks),
        "viewIds": list(views),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", type=pathlib.Path, default=ANNOTATIONS)
    parser.add_argument("--source-dir", type=pathlib.Path, default=SOURCES)
    parser.add_argument("--output-dir", type=pathlib.Path, default=OUTPUT)
    args = parser.parse_args()
    print(json.dumps(run(args.annotations, args.source_dir, args.output_dir), indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("CVR-01R.1 ERROR: " + str(error), file=sys.stderr)
        raise
