"""Renderer-independent 2D constructive shapes and simple camera projection."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Sequence

import cv2
import numpy as np


PointArray = np.ndarray


def _points(values: Iterable[Sequence[float]]) -> PointArray:
    result = np.asarray(list(values), dtype=np.float64)
    if result.ndim != 2 or result.shape[1] != 2 or len(result) < 1:
        raise ValueError("Expected at least one 2D point")
    return result


def circle(center: Sequence[float], radius: float, samples: int = 64) -> PointArray:
    if radius <= 0 or samples < 3:
        raise ValueError("radius must be positive and samples must be at least 3")
    return ellipse(center, (radius, radius), samples=samples)


def ellipse(
    center: Sequence[float],
    radii: Sequence[float],
    rotation_radians: float = 0.0,
    samples: int = 96,
) -> PointArray:
    rx, ry = map(float, radii)
    if rx <= 0 or ry <= 0 or samples < 3:
        raise ValueError("ellipse radii must be positive and samples must be at least 3")
    angles = np.linspace(0.0, math.tau, samples, endpoint=False)
    points = np.column_stack((rx * np.cos(angles), ry * np.sin(angles)))
    c, s = math.cos(rotation_radians), math.sin(rotation_radians)
    rotation = np.array(((c, -s), (s, c)), dtype=np.float64)
    return points @ rotation.T + np.asarray(center, dtype=np.float64)


def polygon(vertices: Iterable[Sequence[float]]) -> PointArray:
    result = _points(vertices)
    if len(result) < 3:
        raise ValueError("A polygon requires at least three vertices")
    return result


def bezier(points: Sequence[Sequence[float]], samples: int = 32) -> PointArray:
    controls = _points(points)
    if len(controls) != 4 or samples < 2:
        raise ValueError("A cubic Bezier requires four controls and at least two samples")
    t = np.linspace(0.0, 1.0, samples)[:, None]
    u = 1.0 - t
    return (
        u**3 * controls[0]
        + 3.0 * u**2 * t * controls[1]
        + 3.0 * u * t**2 * controls[2]
        + t**3 * controls[3]
    )


def almond(
    start: Sequence[float],
    end: Sequence[float],
    bulge: float,
    samples_per_side: int = 24,
) -> PointArray:
    a, b = np.asarray(start, dtype=np.float64), np.asarray(end, dtype=np.float64)
    if np.linalg.norm(b - a) == 0 or bulge <= 0:
        raise ValueError("Almond endpoints must differ and bulge must be positive")
    axis = (b - a) / np.linalg.norm(b - a)
    normal = np.array((-axis[1], axis[0]))
    midpoint = (a + b) / 2.0
    upper = bezier((a, a + normal * bulge, b + normal * bulge, b), samples_per_side)
    lower = bezier((b, b - normal * bulge, a - normal * bulge, a), samples_per_side)
    return np.vstack((upper, lower[1:-1]))


def crescent(
    center: Sequence[float],
    outer_radii: Sequence[float],
    inner_radii: Sequence[float],
    inner_offset: Sequence[float],
    canvas_size: tuple[int, int],
    samples: int = 96,
) -> np.ndarray:
    width, height = canvas_size
    if width <= 0 or height <= 0:
        raise ValueError("canvas dimensions must be positive")
    outer = ellipse(center, outer_radii, samples=samples).round().astype(np.int32)
    inner_center = np.asarray(center, dtype=np.float64) + np.asarray(inner_offset, dtype=np.float64)
    inner = ellipse(inner_center, inner_radii, samples=samples).round().astype(np.int32)
    outer_mask = np.zeros((height, width), dtype=np.uint8)
    inner_mask = np.zeros_like(outer_mask)
    cv2.fillPoly(outer_mask, [outer], 255)
    cv2.fillPoly(inner_mask, [inner], 255)
    return cv2.subtract(outer_mask, inner_mask)


def contour_fit(points: Iterable[Sequence[float]], epsilon: float) -> PointArray:
    contour = _points(points).astype(np.float32).reshape((-1, 1, 2))
    if epsilon < 0:
        raise ValueError("epsilon must be non-negative")
    fitted = cv2.approxPolyDP(contour, epsilon, True).reshape((-1, 2))
    if len(fitted) < 3:
        raise ValueError("Contour fitting produced fewer than three vertices")
    return fitted.astype(np.float64)


def closed_bezier(points: Iterable[Sequence[float]], samples_per_edge: int = 8) -> PointArray:
    vertices = _points(points)
    if len(vertices) < 3 or samples_per_edge < 2:
        raise ValueError("A closed curve needs three vertices and at least two samples per edge")
    result = []
    count = len(vertices)
    for i in range(count):
        p0, p1 = vertices[i], vertices[(i + 1) % count]
        prev, nxt = vertices[(i - 1) % count], vertices[(i + 2) % count]
        controls = (
            p0,
            p0 + (p1 - prev) / 6.0,
            p1 - (nxt - p0) / 6.0,
            p1,
        )
        curve = bezier(controls, samples_per_edge + 1)
        result.extend(curve[:-1])
    return np.asarray(result, dtype=np.float64)


def fit_contour_curve(
    points: Iterable[Sequence[float]],
    epsilon: float,
    samples_per_edge: int = 8,
) -> tuple[PointArray, str]:
    source = _points(points)
    simplified = contour_fit(source, epsilon)
    candidate = closed_bezier(simplified, samples_per_edge)
    forward = polyline_distances(source, candidate)
    reverse = polyline_distances(candidate, source)
    if max(float(forward.max()), float(reverse.max())) <= epsilon:
        return candidate, "simplified_cubic_within_tolerance"
    refined = closed_bezier(source, samples_per_edge)
    if max(
        float(polyline_distances(source, refined).max()),
        float(polyline_distances(refined, source).max()),
    ) > epsilon:
        return source.copy(), "observed_contour_polyline_tolerance_fallback"
    return refined, "observed_vertex_refinement"


def polyline_distances(points: PointArray, polyline: PointArray) -> PointArray:
    starts = polyline
    segments = np.roll(polyline, -1, axis=0) - starts
    lengths_squared = np.einsum("ij,ij->i", segments, segments)
    result = np.empty(len(points), dtype=np.float64)
    for start in range(0, len(points), 128):
        sample = points[start : start + 128]
        relative = sample[:, None, :] - starts[None, :, :]
        fraction = np.einsum("bsi,si->bs", relative, segments) / np.maximum(lengths_squared, 1e-12)
        closest = starts[None, :, :] + np.clip(fraction, 0.0, 1.0)[:, :, None] * segments[None, :, :]
        result[start : start + len(sample)] = np.linalg.norm(sample[:, None, :] - closest, axis=2).min(axis=1)
    return result


def deform(
    points: Iterable[Sequence[float]],
    matrix: Sequence[Sequence[float]],
    center: Sequence[float] = (0.0, 0.0),
    offset: Sequence[float] = (0.0, 0.0),
) -> PointArray:
    source = _points(points)
    transform = np.asarray(matrix, dtype=np.float64)
    if transform.shape != (2, 2) or not np.isfinite(transform).all():
        raise ValueError("matrix must be a finite 2x2 transform")
    pivot = np.asarray(center, dtype=np.float64)
    translation = np.asarray(offset, dtype=np.float64)
    if pivot.shape != (2,) or translation.shape != (2,):
        raise ValueError("center and offset must be 2D")
    return (source - pivot) @ transform.T + pivot + translation


def offset_shapes(
    shapes: dict[str, Iterable[Sequence[float]]],
    target_ids: Iterable[str],
    offset: Sequence[float],
) -> dict[str, PointArray]:
    targets = set(target_ids)
    delta = np.asarray(offset, dtype=np.float64)
    if delta.shape != (2,) or not np.isfinite(delta).all():
        raise ValueError("offset must contain two finite coordinates")
    result = {}
    for shape_id, values in shapes.items():
        source = _points(values).copy()
        result[shape_id] = source + delta if shape_id in targets else source
    missing = targets.difference(shapes)
    if missing:
        raise KeyError(f"Unknown shape ids: {sorted(missing)}")
    return result


def intersect_polygons(
    first: Iterable[Sequence[float]],
    second: Iterable[Sequence[float]],
    canvas_size: tuple[int, int],
) -> list[PointArray]:
    width, height = canvas_size
    mask_a, mask_b = np.zeros((height, width), np.uint8), np.zeros((height, width), np.uint8)
    cv2.fillPoly(mask_a, [_points(first).round().astype(np.int32)], 255)
    cv2.fillPoly(mask_b, [_points(second).round().astype(np.int32)], 255)
    result = cv2.bitwise_and(mask_a, mask_b)
    contours, _ = cv2.findContours(result, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [c.reshape((-1, 2)).astype(np.float64) for c in contours if len(c) >= 3]


def attach(
    child: Iterable[Sequence[float]],
    child_anchor: Sequence[float],
    parent_anchor: Sequence[float],
    rotation_radians: float = 0.0,
) -> PointArray:
    points = _points(child)
    c, s = math.cos(rotation_radians), math.sin(rotation_radians)
    rotation = np.array(((c, -s), (s, c)), dtype=np.float64)
    source_anchor = np.asarray(child_anchor, dtype=np.float64)
    target_anchor = np.asarray(parent_anchor, dtype=np.float64)
    if source_anchor.shape != (2,) or target_anchor.shape != (2,):
        raise ValueError("anchors must be 2D")
    return (points - source_anchor) @ rotation.T + target_anchor


@dataclass(frozen=True)
class Frame2D:
    origin: tuple[float, float]
    u_axis: tuple[float, float]
    v_axis: tuple[float, float]

    @classmethod
    def from_eye_line(cls, left: Sequence[float], right: Sequence[float]) -> "Frame2D":
        a, b = np.asarray(left, dtype=np.float64), np.asarray(right, dtype=np.float64)
        direction = b - a
        length = float(np.linalg.norm(direction))
        if length == 0:
            raise ValueError("eye centers must differ")
        u = direction / length
        v = np.array((-u[1], u[0]))
        origin = (a + b) / 2.0
        return cls(tuple(origin), tuple(u), tuple(v))

    def to_local(self, points: Iterable[Sequence[float]]) -> PointArray:
        p = _points(points) - np.asarray(self.origin)
        basis = np.column_stack((self.u_axis, self.v_axis))
        return p @ basis

    def from_local(self, points: Iterable[Sequence[float]]) -> PointArray:
        p = _points(points)
        basis = np.column_stack((self.u_axis, self.v_axis))
        return p @ basis.T + np.asarray(self.origin)


def rotate_xyz(
    point: Sequence[float], yaw_degrees: float, pitch_degrees: float, roll_degrees: float
) -> np.ndarray:
    yaw, pitch, roll = np.radians((yaw_degrees, pitch_degrees, roll_degrees))
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    rotation_y = np.array(((cy, 0, sy), (0, 1, 0), (-sy, 0, cy)))
    rotation_x = np.array(((1, 0, 0), (0, cp, -sp), (0, sp, cp)))
    rotation_z = np.array(((cr, -sr, 0), (sr, cr, 0), (0, 0, 1)))
    value = np.asarray(point, dtype=np.float64)
    if value.shape != (3,) or not np.isfinite(value).all():
        raise ValueError("point must contain three finite coordinates")
    return rotation_z @ rotation_x @ rotation_y @ value


def camera_point_visibility(point: Sequence[float], camera_distance: float) -> str:
    value = np.asarray(point, dtype=np.float64)
    if value.shape != (3,) or not np.isfinite(value).all() or camera_distance <= 0:
        raise ValueError("point must be finite 3D and camera distance must be positive")
    if camera_distance - value[2] <= 0:
        return "ON_OR_BEHIND_CAMERA_PLANE"
    return "IN_FRONT_OF_CAMERA_PLANE"


def project_orthographic(
    point: Sequence[float],
    image_center: Sequence[float],
    pixels_per_unit: float,
    pose_degrees: Sequence[float] = (0.0, 0.0, 0.0),
) -> np.ndarray:
    if pixels_per_unit <= 0 or len(pose_degrees) != 3:
        raise ValueError("invalid orthographic camera parameters")
    x, y, _ = rotate_xyz(point, *pose_degrees)
    center = np.asarray(image_center, dtype=np.float64)
    return center + np.array((x * pixels_per_unit, -y * pixels_per_unit))


def project_perspective(
    point: Sequence[float],
    image_center: Sequence[float],
    focal_length_pixels: float,
    camera_distance: float,
    pose_degrees: Sequence[float] = (0.0, 0.0, 0.0),
) -> np.ndarray:
    if focal_length_pixels <= 0 or camera_distance <= 0 or len(pose_degrees) != 3:
        raise ValueError("invalid perspective camera parameters")
    x, y, z = rotate_xyz(point, *pose_degrees)
    if camera_point_visibility((x, y, z), camera_distance) != "IN_FRONT_OF_CAMERA_PLANE":
        raise ValueError("point is on or behind the camera plane")
    denominator = camera_distance - z
    center = np.asarray(image_center, dtype=np.float64)
    return center + focal_length_pixels / denominator * np.array((x, -y))
