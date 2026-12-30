import argparse
import hashlib
import json
import math
import pathlib
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:
    Image = None


SCHEMA = "TSA-EXVID-CVR01/v1.0"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def finite_point(point):
    return isinstance(point, list) and len(point) == 2 and all(
        isinstance(value, (int, float)) and math.isfinite(value) for value in point
    )


def normalize_point(point, view):
    if not finite_point(point):
        raise ValueError("point must be a finite [x,y]")
    left, top, right, bottom = view["characterBounds"]
    height = bottom - top
    width = right - left
    return [
        round((point[0] - left) / width, 6),
        round((point[1] - top) / height, 6),
    ]


def normalize_polygon(polygon, view):
    return [normalize_point(point, view) for point in polygon]


def load_image_info(path):
    if Image is None:
        return None
    with Image.open(path) as image:
        return image.size


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_overlay(front_path, hypotheses_path, annotations, output_path):
    if Image is None:
        return None
    front = Image.open(front_path).convert("RGB")
    hypotheses = Image.open(hypotheses_path).convert("RGB")
    front_view = next(view for view in annotations["views"] if view["id"] == "front")
    draw = ImageDraw.Draw(front)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font = ImageFont.load_default()

    palette = [
        (244, 74, 74), (61, 181, 230), (246, 190, 64), (87, 201, 120),
        (178, 115, 222), (238, 130, 181), (100, 149, 237),
    ]
    for index, segment in enumerate(annotations["segments"]):
        polygon = [(int(x), int(y)) for x, y in segment["polygon"]]
        color = palette[index % len(palette)]
        draw.line(polygon + [polygon[0]], fill=color, width=3)
        cx = sum(x for x, _ in polygon) / len(polygon)
        cy = sum(y for _, y in polygon) / len(polygon)
        draw.text((cx + 4, cy - 2), segment["id"], fill=color, stroke_width=2, stroke_fill=(20, 20, 20), font=font)

    for landmark in annotations["landmarks"]:
        if landmark["view"] != "front":
            continue
        x, y = landmark["point"]
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255), outline=(20, 20, 20), width=2)

    canvas = Image.new("RGB", (front.width + hypotheses.width, max(front.height, hypotheses.height)), "white")
    canvas.paste(front, (0, 0))
    canvas.paste(hypotheses, (front.width, 0))
    d = ImageDraw.Draw(canvas)
    d.text((20, 20), "CVR-01: front observed + side/back hypotheses", fill=(220, 220, 220), stroke_width=1, stroke_fill=(20, 20, 20), font=font)
    canvas.save(output_path, format="PNG")
    return output_path


def validate_annotations(annotations, front_path, hypotheses_path):
    front_view = next(view for view in annotations["views"] if view["id"] == "front")
    front_size = load_image_info(front_path)
    hypothesis_size = load_image_info(hypotheses_path)
    if front_size and tuple(front_size) != (front_view["width"], front_view["height"]):
        raise ValueError("front image dimensions do not match annotation metadata")
    if hypothesis_size and tuple(hypothesis_size) != (1536, 1024):
        raise ValueError("hypothesis image dimensions do not match annotation metadata")

    segment_ids = {segment["id"] for segment in annotations["segments"]}
    if len(segment_ids) != len(annotations["segments"]):
        raise ValueError("duplicate segment ID")
    for segment in annotations["segments"]:
        if segment["parent"] != "torso" and segment["parent"] not in segment_ids and segment["parent"] not in {"head", "neck", "pelvis", "jacket", "bag", "left_leg", "right_leg", "left_forearm", "right_forearm"}:
            raise ValueError("unknown parent: " + segment["parent"])
        if not segment["polygon"] or any(not finite_point(point) for point in segment["polygon"]):
            raise ValueError("invalid polygon: " + segment["id"])

    front_view_by_id = {view["id"]: view for view in annotations["views"]}
    landmark_ids = set()
    for landmark in annotations["landmarks"]:
        if landmark["id"] in landmark_ids:
            raise ValueError("duplicate landmark ID")
        landmark_ids.add(landmark["id"])
        view = front_view_by_id[landmark["view"]]
        x, y = landmark["point"]
        if landmark["view"] == "front":
            width, height = front_view["width"], front_view["height"]
            offset_x, offset_y = 0, 0
        else:
            width, height = 1536, 1024
            left, top, right, bottom = view["characterBounds"]
            offset_x, offset_y = 0, 0
        if not (0 <= x <= width and 0 <= y <= height):
            raise ValueError("landmark outside image: " + landmark["id"])

    for segment_id, profile in annotations["volumeSections"].items():
        if segment_id not in segment_ids:
            raise ValueError("volume profile references unknown segment: " + segment_id)
        arrays = (profile["width"], profile["depth"], profile["y"])
        lengths = [len(values) for values in arrays]
        if len(set(lengths[:2])) != 1:
            raise ValueError("width/depth section counts differ: " + segment_id)
        if len(profile["width"]) != len(profile["y"]):
            raise ValueError("section count mismatch: " + segment_id)
        if any(not math.isfinite(float(value)) or value < 0 for values in arrays for value in values):
            raise ValueError("invalid finite/nonnegative section value: " + segment_id)
        if any(profile["y"][i] >= profile["y"][i + 1] for i in range(len(profile["y"]) - 1)):
            raise ValueError("section positions are not ordered: " + segment_id)
        if not (0 <= profile["center"][0] <= 1 and 0 <= profile["center"][1] <= 1):
            raise ValueError("volume center outside normalized frame: " + segment_id)
    return True


def main():
    parser = argparse.ArgumentParser(description="CVR-01 manual reference annotation measurement")
    parser.add_argument("--source-dir", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent / "references")
    parser.add_argument("--output-dir", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent)
    args = parser.parse_args()

    source_annotations = args.output_dir / "source_annotations.json"
    annotations = json.loads(source_annotations.read_text(encoding="utf-8"))
    front_path = args.source_dir / "front.png"
    hypotheses_path = args.source_dir / "side-back-hypotheses.png"
    if not front_path.exists() or not hypotheses_path.exists():
        raise SystemExit("required reference image is missing")

    validate_annotations(annotations, front_path, hypotheses_path)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    front_view = next(view for view in annotations["views"] if view["id"] == "front")
    hypothesis_view = next(view for view in annotations["views"] if view["id"] == "side_hypothesis")
    back_view = next(view for view in annotations["views"] if view["id"] == "back_hypothesis")

    reference_analysis = {
        "schema": SCHEMA,
        "characterId": annotations["characterId"],
        "normalization": {
            "unit": "characterHeight",
            "heightSource": "front characterBounds top=40 bottom=1510",
            "heightPixels": front_view["characterBounds"][3] - front_view["characterBounds"][1],
            "origin": "front characterBounds [left,top]",
            "coordinateOrder": "normalized[x,y,z]"
        },
        "views": [
            {
                **view,
                "path": str((args.source_dir / view["file"]).resolve()),
                "sha256": sha256(args.source_dir / view["file"]),
                "dimensions": [view["width"], view["height"]],
                "panel": view.get("sourcePanel"),
            }
            for view in annotations["views"]
        ],
        "landmarks": [
            {
                **landmark,
                "normalized": normalize_point(
                    landmark["point"],
                    next(view for view in annotations["views"] if view["id"] == landmark["view"]),
                ) if landmark["view"] == "front" else {
                    "xImage": landmark["point"][0],
                    "yImage": landmark["point"][1],
                    "panel": next(view for view in annotations["views"] if view["id"] == landmark["view"]).get("sourcePanel"),
                },
            }
            for landmark in annotations["landmarks"]
        ],
        "multiViewAlignment": {
            "frontAuthority": "PRIMARY_REFERENCE",
            "hypothesisAuthority": "INFERRED_VIEWS",
            "status": "CONSISTENT_FOR_GENERAL_SILHOUETTE_NOT_VERIFIED_DEPTH",
            "contradictions": [
                "The side image shows the left arm and bag on a profile pose whose exact elbow/wrist positions differ from the front sample.",
                "The back image does not establish rear scarf, trouser seat, hair depth or hidden strap topology.",
                "One front view cannot determine whether the hands or arms are planar or fully round."
            ]
        }
    }

    segments_output = {
        "schema": SCHEMA,
        "characterId": annotations["characterId"],
        "version": "1.0",
        "segments": [
            {
                "id": segment["id"],
                "parent": segment["parent"],
                "kind": segment["kind"],
                "material": segment["material"],
                "provenance": segment["provenance"],
                "annotations": {
                    "view": "front",
                    "pixelPolygon": segment["polygon"],
                    "normalizedPolygon": normalize_polygon(segment["polygon"], front_view),
                    "notes": segment["notes"]
                }
            }
            for segment in annotations["segments"]
        ]
    }

    volume_output = {
        "schema": SCHEMA,
        "characterId": annotations["characterId"],
        "referenceBinding": {
            "front": sha256(front_path),
            "sideBackHypotheses": sha256(hypotheses_path),
            "annotationSchema": "1.0"
        },
        "coordinateSystem": {
            "units": "characterHeight",
            "origin": "[character front-center at character foot plane]",
            "axes": {"x": "front left to right", "y": "foot to crown", "z": "camera depth; positive is toward camera and negative is rearward"}
        },
        "profiles": {
            segment_id: {
                "shape": profile["shape"],
                "uncertainty": profile["uncertainty"],
                "center": profile["center"],
                "sections": [
                    {
                        "position": profile["y"][index],
                        "width": profile["width"][index],
                        "depth": profile["depth"][index],
                        "center": [
                            profile["center"][0],
                            profile["y"][index],
                            profile["center"][2],
                        ],
                        "sectionFrame": "yx_cross_section",
                        "fitShape": "ellipse"
                    }
                    for index in range(len(profile["y"]))
                ]
            }
            for segment_id, profile in annotations["volumeSections"].items()
        }
    }

    write_json(args.output_dir / "reference_analysis.json", reference_analysis)
    write_json(args.output_dir / "segments.json", segments_output)
    write_json(args.output_dir / "volumetric_profile.json", volume_output)

    overlay = build_overlay(front_path, hypotheses_path, annotations, args.output_dir / "analysis_overlay.png")
    return {
        "referenceAnalysis": str(args.output_dir / "reference_analysis.json"),
        "segments": str(args.output_dir / "segments.json"),
        "volumetricProfile": str(args.output_dir / "volumetric_profile.json"),
        "overlay": str(overlay) if overlay else None,
        "segmentCount": len(segments_output["segments"]),
        "landmarkCount": len(reference_analysis["landmarks"]),
        "volumeProfileCount": len(volume_output["profiles"]),
    }


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2))
    except Exception as error:
        print("ERROR: " + str(error), file=sys.stderr)
        raise
