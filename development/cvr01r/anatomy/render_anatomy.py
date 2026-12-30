"""Render procedural head-construction stages on a source-free canvas."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from shape_library import bezier, ellipse, fit_contour_curve
from procedural_anatomy import sweep_ribbon


def _map(points: Sequence[Sequence[float]] | np.ndarray, config: dict[str, Any]) -> list[tuple[float, float]]:
    source_pivot = np.asarray(config["sceneFreeCanvas"]["sourcePivot"], dtype=np.float64)
    canvas_pivot = np.asarray(config["sceneFreeCanvas"]["canvasPivot"], dtype=np.float64)
    scale = float(config["sceneFreeCanvas"]["scalePixelsPerSourcePixel"])
    values = np.asarray(points, dtype=np.float64)
    mapped = (values - source_pivot) * scale + canvas_pivot
    return [(float(p[0]), float(p[1])) for p in mapped]


def _draw_region(
    draw: ImageDraw.ImageDraw,
    region: dict[str, Any],
    config: dict[str, Any],
    fill: str | None = None,
    outline: str | None = None,
    width: int = 2,
    smooth: bool = True,
) -> None:
    for contour_record in region["rasterContours"]:
        points = np.asarray(contour_record["points"], dtype=np.float64)
        if smooth:
            points, _ = fit_contour_curve(points, 1.5, samples_per_edge=5)
        mapped = _map(points, config)
        if fill:
            draw.polygon(mapped, fill=fill)
        if outline:
            draw.line(mapped + [mapped[0]], fill=outline, width=width, joint="curve")


def _ellipse(
    draw: ImageDraw.ImageDraw,
    center: Sequence[float],
    radii: Sequence[float],
    config: dict[str, Any],
    fill: str | None = None,
    outline: str | None = None,
    width: int = 2,
    rotation: float = 0.0,
) -> None:
    points = ellipse(center, radii, rotation_radians=rotation, samples=96)
    mapped = _map(points, config)
    if fill:
        draw.polygon(mapped, fill=fill)
    if outline:
        draw.line(mapped + [mapped[0]], fill=outline, width=width, joint="curve")


def _line(
    draw: ImageDraw.ImageDraw,
    points: Sequence[Sequence[float]] | np.ndarray,
    config: dict[str, Any],
    fill: str,
    width: int = 2,
    closed: bool = False,
) -> None:
    mapped = _map(points, config)
    if len(mapped) > 1:
        draw.line(mapped + ([mapped[0]] if closed else []), fill=fill, width=width, joint="curve")


def _label(
    draw: ImageDraw.ImageDraw,
    point: Sequence[float],
    text: str,
    config: dict[str, Any],
    fill: str = "#253447",
    offset: tuple[int, int] = (6, -8),
) -> None:
    x, y = _map((point,), config)[0]
    draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=fill)
    draw.text((x + offset[0], y + offset[1]), text, fill=fill, font=ImageFont.load_default())


def _draw_plane(
    image: Image.Image,
    center: Sequence[float],
    radii: Sequence[float],
    config: dict[str, Any],
    color: tuple[int, int, int, int],
) -> None:
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    points = _map(ellipse(center, radii, samples=72), config)
    draw.polygon(points, fill=color)
    image.alpha_composite(layer)


def _stage_image(
    stage: int,
    regions: dict[str, dict[str, Any]],
    landmarks: dict[str, np.ndarray],
    annotations: dict[str, dict[str, Any]],
    config: dict[str, Any],
    hair_profiles: list[dict[str, Any]],
    face_bbox: Sequence[int],
) -> Image.Image:
    background = config["sceneFreeCanvas"]["background"]
    image = Image.new("RGBA", (1024, 1024), background)
    draw = ImageDraw.Draw(image)
    ppu = float(config["sceneFreeCanvas"]["scalePixelsPerSourcePixel"])
    face_w, face_h = float(face_bbox[2]), float(face_bbox[3])
    face_top = float(face_bbox[1])
    face_cx = float(face_bbox[0]) + face_w / 2.0
    skin = annotations["front_face_skin"].get("color", "#edb08b")
    hair = annotations["front_hair_silhouette"].get("color", "#6c2f2c")
    line_dark = "#26374a"
    guide = "#287f91"
    guide_light = "#8ab8bd"
    hair_regions = (
        "front_hair_crown_lock", "front_hair_swept_fringe",
        "front_hair_left_wave", "front_hair_right_temple_wave",
        "front_hair_left_side_lock", "front_hair_right_side_lock",
    )
    labels = {
        1: "01  CRANIAL SCAFFOLD",
        2: "02  JAW + FACIAL PROPORTIONS",
        3: "03  FACIAL PLANES",
        4: "04  ANATOMICAL FEATURES",
        5: "05  HAIR FLOW CONSTRUCTION",
        6: "06  COMPLETE PROCEDURAL HEAD",
    }
    draw.text((28, 24), labels[stage], fill=line_dark, font=ImageFont.load_default())
    draw.text((28, 42), "SOURCE-FREE CONSTRUCTION / IMAGE-SPACE CANDIDATE", fill="#60717f", font=ImageFont.load_default())

    cranial = config["constructionRatios"]["cranialVault"]
    cranial_center = (face_cx, face_top + face_h * cranial["centerYFromVisibleFaceTopFraction"])
    cranial_radii = (face_w * cranial["radiusXToVisibleFaceWidth"], face_h * cranial["radiusYToVisibleFaceHeight"])
    if stage >= 5:
        _draw_region(draw, regions["front_hair_silhouette"], config, fill=hair, outline="#4b2827", width=3)
        for region_id in hair_regions:
            _draw_region(
                draw,
                regions[region_id],
                config,
                fill=annotations[region_id].get("color", "#804034"),
            )
    if stage >= 4:
        _draw_region(draw, regions["front_neck_visible"], config, fill="#c8896d", outline="#70483f", width=2)
        for region_id in ("front_ear_left", "front_ear_right"):
            _draw_region(
                draw,
                regions[region_id],
                config,
                fill=annotations[region_id].get("color", "#cd8e73"),
                outline="#70483f",
                width=2,
            )
    if stage >= 2:
        _draw_region(draw, regions["front_face_skin"], config, fill=skin, outline="#563f40", width=3)
    if stage >= 5:
        for region_id in (
            "front_hair_swept_fringe",
            "front_hair_left_side_lock",
            "front_hair_right_side_lock",
        ):
            _draw_region(
                draw,
                regions[region_id],
                config,
                fill=annotations[region_id].get("color", "#804034"),
            )

    if stage == 1:
        _ellipse(draw, cranial_center, cranial_radii, config, fill="#d9e7e5", outline=guide, width=4)
        _line(draw, ((face_cx, cranial_center[1] - cranial_radii[1] - 8),
                     (face_cx, cranial_center[1] + cranial_radii[1] + 8)), config, guide, 3)
        eye_y = float(landmarks["left_eye_center"][1] + landmarks["right_eye_center"][1]) / 2.0
        _line(draw, ((face_cx - cranial_radii[0] - 10, eye_y),
                     (face_cx + cranial_radii[0] + 10, eye_y)), config, "#bd724f", 2)
        for y_fraction in (0.25, 0.5, 0.75):
            y = cranial_center[1] + (2 * y_fraction - 1) * cranial_radii[1] * 0.72
            half_width = cranial_radii[0] * math.sqrt(max(0.0, 1.0 - ((y - cranial_center[1]) / cranial_radii[1]) ** 2))
            _line(draw, ((face_cx - half_width, y), (face_cx + half_width, y)), config, guide_light, 1)
        _label(draw, cranial_center, "cranial vault: inferred", config, guide)
        return image.convert("RGB")

    if stage >= 3:
        forehead = config["constructionRatios"]["foreheadPlane"]
        _draw_plane(
            image,
            (face_cx, face_top + face_h * forehead["centerYFromVisibleFaceTopFraction"]),
            (face_w * forehead["radiusXToVisibleFaceWidth"], face_h * forehead["radiusYToVisibleFaceHeight"]),
            config,
            (224, 172, 115, 82),
        )
        cheek = config["constructionRatios"]["cheekPlane"]
        for name in ("left_cheek_apex", "right_cheek_apex"):
            _draw_plane(
                image, landmarks[name],
                (face_w * cheek["radiusXToVisibleFaceWidth"], face_h * cheek["radiusYToVisibleFaceHeight"]),
                config, (196, 91, 82, 24),
            )
        eye_ratio = config["constructionRatios"]["eyeSocket"]
        for side in ("left", "right"):
            region = regions[f"front_eye_lid_{side}"]
            x, y, w, h = region["boundingBoxPixels"]
            _ellipse(
                draw, landmarks[f"{side}_eye_center"],
                (w * eye_ratio["radiusXToEyeMaskWidth"] * 0.84, h * eye_ratio["radiusYToEyeMaskHeight"] * 0.7),
                config, fill="#e7ad8a",
            )
        if stage < 6:
            cheek_left, cheek_right = landmarks["left_cheek_apex"], landmarks["right_cheek_apex"]
            chin = landmarks["chin_lowest"]
            _line(draw, (cheek_left, (face_cx, (cheek_left[1] + chin[1]) / 2.0), chin,
                         (face_cx, (cheek_right[1] + chin[1]) / 2.0), cheek_right), config, "#a5685b", 2)

    if stage >= 2:
        face_contour = np.asarray(regions["front_face_skin"]["rasterContours"][0]["points"], dtype=np.float64)
        _line(draw, face_contour, config, "#784f4d", 2, closed=True)
        if stage < 6:
            _line(draw, ellipse(cranial_center, cranial_radii, samples=96), config, "#438b8e", 2, closed=True)
        if stage <= 4:
            center_names = ("forehead_center", "nose_bridge_center", "nose_tip", "cupid_bow", "chin_lowest")
            _line(draw, [landmarks[name] for name in center_names], config, guide, 2)
            left_eye, right_eye = landmarks["left_eye_center"], landmarks["right_eye_center"]
            _line(draw, (left_eye, right_eye), config, "#bd724f", 2)
            _line(draw, (landmarks["nose_bridge_center"], landmarks["cupid_bow"]), config, guide_light, 1)
        if stage == 2:
            for name in ("left_eye_center", "right_eye_center", "nose_tip", "cupid_bow", "chin_lowest"):
                _label(draw, landmarks[name], name.replace("_", " "), config, guide)

    if stage >= 4:
        for region_id in (
            "front_brow_left", "front_brow_right",
            "front_eye_lid_left", "front_eye_lid_right",
            "front_eye_white_left", "front_eye_white_right",
            "front_iris_left", "front_iris_right",
            "front_pupil_left", "front_pupil_right",
            "front_nose_bridge", "front_nose_tip",
            "front_nostril_left", "front_nostril_right",
            "front_lip_upper", "front_lip_lower",
        ):
            color = annotations[region_id].get("color", "#5a3431")
            if "eye_white" in region_id:
                color = "#fff3df"
            elif "iris" in region_id:
                color = "#704328"
            elif "pupil" in region_id:
                color = "#241d1c"
            elif "nostril" in region_id:
                color = "#75423b"
            elif "lip" in region_id:
                color = "#a74f4d" if "upper" in region_id else "#be6860"
            _draw_region(draw, regions[region_id], config, fill=color, outline="#49353a", width=2)
        nose_path = bezier(
            (landmarks["nose_bridge_center"],
             landmarks["nose_bridge_center"] + np.array((4.0, 5.0)),
             landmarks["nose_tip"] + np.array((5.0, -3.0)),
             landmarks["nose_tip"]),
            samples=24,
        )
        _line(draw, nose_path, config, "#9d6754", 2)
        mouth_axis = (landmarks["mouth_left_corner"], landmarks["mouth_right_corner"])
        _line(draw, mouth_axis, config, "#7f4242", 1)
    if stage >= 5:
        for hair_profile in hair_profiles:
            if stage == 5:
                region_id = hair_profile["sourceRegionId"]
                region_color = annotations[region_id].get("color", "#804034")
                _draw_region(draw, regions[region_id], config, outline=region_color, width=2)
                centerline = np.asarray(hair_profile["centerlineSourcePixels"], dtype=np.float64)
                _line(draw, centerline, config, "#d18c6c", 2)
        if stage >= 6:
            draw.text((28, 984), "OBSERVED 2D contours + INFERRED planes/flow; depth UNKNOWN", fill="#506472", font=ImageFont.load_default())
    return image.convert("RGB")


def render_construction(
    source_image: Image.Image,
    regions: dict[str, dict[str, Any]],
    landmarks: dict[str, np.ndarray],
    annotations: dict[str, dict[str, Any]],
    profile_config: dict[str, Any],
    hair_profiles: list[dict[str, Any]],
    face_bbox: Sequence[int],
    results_dir: Path,
) -> None:
    results_dir.mkdir(parents=True, exist_ok=True)
    stages = []
    for stage in range(1, 7):
        image = _stage_image(stage, regions, landmarks, annotations, profile_config, hair_profiles, face_bbox)
        path = results_dir / f"construction_stage_{stage:02d}.png"
        image.save(path, optimize=False)
        stages.append(image)
    stages[-1].save(results_dir / "independent_head_reconstruction.png", optimize=False)

    comparison = Image.new("RGB", (2048, 1024), "#f8f6f1")
    draw = ImageDraw.Draw(comparison)
    draw.text((40, 22), "OBSERVED FRONT REFERENCE", fill="#26374a", font=ImageFont.load_default())
    draw.text((1064, 22), "INDEPENDENT PROCEDURAL CONSTRUCTION", fill="#26374a", font=ImageFont.load_default())
    source_crop = source_image.crop((330, 0, 690, 300)).resize((1000, 833), Image.Resampling.LANCZOS)
    comparison.paste(source_crop, (12, 72))
    comparison.paste(stages[-1], (1024, 0))
    comparison.save(results_dir / "reference_comparison.png", optimize=False)

    contact = Image.new("RGB", (2048, 2048), "#e8e7e2")
    for index, image in enumerate(stages):
        thumb = image.resize((1024, 1024), Image.Resampling.LANCZOS)
        contact.paste(thumb, ((index % 2) * 1024, (index // 2) * 1024))
    contact.save(results_dir / "construction_contact_sheet.png", optimize=False)
