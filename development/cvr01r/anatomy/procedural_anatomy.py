"""Reusable 2D anatomy transforms, coordinate reconciliation and hair ribbons."""

from __future__ import annotations

import math
from typing import Any, Iterable, Mapping, Sequence

import numpy as np

from shape_library import bezier


def transform_point(point: Sequence[float], matrix: Sequence[Sequence[float]]) -> np.ndarray:
    value = np.asarray(point, dtype=np.float64)
    transform = np.asarray(matrix, dtype=np.float64)
    if value.shape != (2,) or transform.shape != (3, 3):
        raise ValueError("Expected a 2D point and a 3x3 homogeneous transform")
    result = transform @ np.array((value[0], value[1], 1.0))
    if not np.isfinite(result).all() or abs(result[2]) < 1e-12:
        raise ValueError("Transform produced an invalid homogeneous point")
    return result[:2] / result[2]


def local_transform(
    pivot: Sequence[float],
    translation: Sequence[float] = (0.0, 0.0),
    rotation_degrees: float = 0.0,
    scale: Sequence[float] = (1.0, 1.0),
) -> np.ndarray:
    pivot_value = np.asarray(pivot, dtype=np.float64)
    offset = np.asarray(translation, dtype=np.float64)
    scale_value = np.asarray(scale, dtype=np.float64)
    if pivot_value.shape != (2,) or offset.shape != (2,) or scale_value.shape != (2,):
        raise ValueError("pivot, translation and scale must be 2D")
    if not np.isfinite(np.concatenate((pivot_value, offset, scale_value, (rotation_degrees,)))).all():
        raise ValueError("transform parameters must be finite")
    if np.any(np.abs(scale_value) < 1e-9):
        raise ValueError("scale components must be non-zero")
    angle = math.radians(rotation_degrees)
    c, s = math.cos(angle), math.sin(angle)
    linear = np.array(((c * scale_value[0], -s * scale_value[1]),
                       (s * scale_value[0], c * scale_value[1])), dtype=np.float64)
    translation_column = pivot_value + offset - linear @ pivot_value
    result = np.eye(3, dtype=np.float64)
    result[:2, :2] = linear
    result[:2, 2] = translation_column
    return result


def world_transforms(
    nodes: Iterable[Mapping[str, Any]],
    overrides: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, np.ndarray]:
    node_list = [dict(node) for node in nodes]
    node_map = {str(node["id"]): node for node in node_list}
    if len(node_map) != len(node_list):
        raise ValueError("Anatomical node ids must be unique")
    overrides = overrides or {}
    resolved: dict[str, np.ndarray] = {}
    visiting: set[str] = set()

    def resolve(node_id: str) -> np.ndarray:
        if node_id in resolved:
            return resolved[node_id]
        if node_id in visiting:
            raise ValueError(f"Cycle detected in anatomy dependency graph at {node_id}")
        if node_id not in node_map:
            raise KeyError(f"Unknown anatomy node: {node_id}")
        visiting.add(node_id)
        node = node_map[node_id]
        pivot = node["pivotSourcePixels"]
        parameters = dict(node.get("transform", {}))
        parameters.update(overrides.get(node_id, {}))
        local = local_transform(
            pivot,
            parameters.get("translationPixels", (0.0, 0.0)),
            parameters.get("rotationDegrees", 0.0),
            parameters.get("scale", (1.0, 1.0)),
        )
        parent_id = node.get("parentId")
        result = resolve(parent_id) @ local if parent_id else local
        visiting.remove(node_id)
        resolved[node_id] = result
        return result

    for node_id in node_map:
        resolve(node_id)
    unknown_overrides = set(overrides).difference(node_map)
    if unknown_overrides:
        raise KeyError(f"Overrides reference unknown nodes: {sorted(unknown_overrides)}")
    return resolved


def transform_bound_landmarks(
    landmarks: Mapping[str, Sequence[float]],
    bindings: Mapping[str, str],
    matrices: Mapping[str, np.ndarray],
) -> dict[str, list[float]]:
    result = {}
    for landmark_id, point in landmarks.items():
        node_id = bindings.get(landmark_id)
        transformed = transform_point(point, matrices[node_id]) if node_id else np.asarray(point, dtype=np.float64)
        result[landmark_id] = [float(transformed[0]), float(transformed[1])]
    missing = set(bindings.values()).difference(matrices)
    if missing:
        raise KeyError(f"Landmark bindings reference unknown nodes: {sorted(missing)}")
    return result


def cvr01_point_to_r1b(
    point: Sequence[float],
    character_bounds: Sequence[float],
    r1b_pivot_pixels: Sequence[float],
    pixels_per_character_height: float,
) -> np.ndarray:
    old = np.asarray(point, dtype=np.float64)
    bounds = np.asarray(character_bounds, dtype=np.float64)
    pivot = np.asarray(r1b_pivot_pixels, dtype=np.float64)
    if old.shape != (3,) or bounds.shape != (4,) or pivot.shape != (2,):
        raise ValueError("Expected CVR01 [xFraction,yHeight,z], bounds [l,t,r,b], and R1B 2D pivot")
    left, top, right, bottom = bounds
    if right <= left or bottom <= top or pixels_per_character_height <= 0:
        raise ValueError("Invalid source bounds or character-height scale")
    source_x = left + old[0] * (right - left)
    source_y = bottom - old[1] * pixels_per_character_height
    return np.array(
        ((source_x - pivot[0]) / pixels_per_character_height,
         (bottom - source_y) / pixels_per_character_height,
         old[2]),
        dtype=np.float64,
    )


def reconcile_cvr01_head_profile(
    profile: Mapping[str, Any],
    character_bounds: Sequence[float],
    r1b_pivot_pixels: Sequence[float],
    pixels_per_character_height: float,
) -> dict[str, Any]:
    result = {
        "shape": profile["shape"],
        "uncertainty": profile["uncertainty"],
        "coordinateTransformApplied": True,
        "sourceUnitProvenance": "CVR-01 x center is normalized across front character bounds; y, section width and depth use characterHeight.",
        "sections": [],
    }
    if "center" in profile:
        result["center"] = cvr01_point_to_r1b(
            profile["center"], character_bounds, r1b_pivot_pixels, pixels_per_character_height
        ).tolist()
    for section in profile["sections"]:
        transformed = dict(section)
        transformed["center"] = cvr01_point_to_r1b(
            section["center"], character_bounds, r1b_pivot_pixels, pixels_per_character_height
        ).tolist()
        transformed["sourceCenterCVR01"] = list(section["center"])
        transformed["positionR1BCharacterHeight"] = float(transformed["center"][1])
        transformed["widthR1BCharacterHeight"] = float(section["width"])
        transformed["depthR1BCharacterHeight"] = float(section["depth"])
        result["sections"].append(transformed)
    return result


def quadratic_centerline(
    start: Sequence[float],
    control: Sequence[float],
    end: Sequence[float],
    samples: int = 32,
) -> np.ndarray:
    a, b, c = (np.asarray(item, dtype=np.float64) for item in (start, control, end))
    if any(item.shape != (2,) or not np.isfinite(item).all() for item in (a, b, c)):
        raise ValueError("Centerline controls must be finite 2D points")
    cubic_controls = (a, a + 2.0 * (b - a) / 3.0, c + 2.0 * (b - c) / 3.0, c)
    return bezier(cubic_controls, samples)


def sweep_ribbon(centerline: Iterable[Sequence[float]], widths: Sequence[float]) -> np.ndarray:
    points = np.asarray(list(centerline), dtype=np.float64)
    width_values = np.asarray(widths, dtype=np.float64)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 3:
        raise ValueError("A ribbon needs at least three 2D centerline points")
    if width_values.shape != (len(points),) or not np.isfinite(width_values).all() or np.any(width_values < 0):
        raise ValueError("Provide one finite non-negative width per centerline point")
    tangent = np.gradient(points, axis=0)
    lengths = np.linalg.norm(tangent, axis=1)
    if np.any(lengths < 1e-9):
        raise ValueError("Centerline contains a degenerate tangent")
    tangent /= lengths[:, None]
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
    offsets = normal * (width_values[:, None] / 2.0)
    return np.vstack((points + offsets, (points - offsets)[::-1]))
