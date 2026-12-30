#!/usr/bin/env python3
"""Reusable image-annotation to native polygon mesh and offline preview core.

The geometry generator depends only on the CVR JSON contracts and Python's
standard library. Pillow is used only for offline raster previews.
"""

import argparse
import hashlib
import json
import math
import pathlib
import struct
import sys
import time
import zlib

try:
    from PIL import Image, ImageDraw
except Exception:
    Image = None

try:
    import numpy as np
except Exception:
    np = None


ROOT = pathlib.Path(__file__).resolve().parents[2]
INPUT = ROOT / "development" / "cvr01" / "results"
REFS = ROOT / "development" / "cvr01" / "references"
OUT = pathlib.Path(__file__).resolve().parent / "output"
RING_STEPS = 24
TAU = math.pi * 2.0


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def digest(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def hex_color(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vmul(a, scalar):
    return (a[0] * scalar, a[1] * scalar, a[2] * scalar)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def length(a):
    return math.sqrt(dot(a, a))


def unit(a):
    magnitude = length(a)
    if magnitude < 1e-12:
        return (0.0, 1.0, 0.0)
    return vmul(a, 1.0 / magnitude)


class Mesh:
    def __init__(self, name, material, method, provenance):
        self.name = name
        self.material = material
        self.method = method
        self.provenance = provenance
        self.vertices = []
        self.faces = []
        self.face_materials = []
        self.current_material = None

    def add_vertex(self, point):
        self.vertices.append(tuple(float(v) for v in point))
        return len(self.vertices) - 1

    def add_face(self, indices):
        self.faces.append(tuple(int(i) for i in indices))
        self.face_materials.append(self.current_material or self.material)

    def add_ellipsoid(self, center, radii, steps=24, stacks=12):
        cx, cy, cz = center
        rx, ry, rz = radii
        rings = []
        for stack in range(1, stacks):
            phi = -math.pi / 2 + math.pi * stack / stacks
            ring = []
            for step in range(steps):
                theta = TAU * step / steps
                ring.append(self.add_vertex((
                    cx + rx * math.cos(phi) * math.cos(theta),
                    cy + ry * math.sin(phi),
                    cz + rz * math.cos(phi) * math.sin(theta),
                )))
            rings.append(ring)
        bottom = self.add_vertex((cx, cy - ry, cz))
        top = self.add_vertex((cx, cy + ry, cz))
        for j in range(len(rings) - 1):
            for i in range(steps):
                a = rings[j][i]
                b = rings[j][(i + 1) % steps]
                c = rings[j + 1][(i + 1) % steps]
                d = rings[j + 1][i]
                self.add_face((a, b, c))
                self.add_face((a, c, d))
        for i in range(steps):
            self.add_face((bottom, rings[0][(i + 1) % steps], rings[0][i]))
            self.add_face((top, rings[-1][i], rings[-1][(i + 1) % steps]))

    def add_loft(self, sections, center_x=None, center_z=0.0, x_scale=1.0, steps=RING_STEPS):
        if len(sections) < 2:
            raise ValueError("loft requires at least two sections")
        rings = []
        for section in sections:
            y = float(section["position"])
            width = float(section["width"])
            depth = float(section["depth"])
            sx = section.get("center", [center_x if center_x is not None else 0.5, y, center_z])
            x = (float(sx[0]) - 0.5) * x_scale
            z = (float(sx[2]) if len(sx) > 2 else 0.0) + center_z
            ring = []
            for i in range(steps):
                angle = TAU * i / steps
                ring.append(self.add_vertex((
                    x + math.cos(angle) * width * 0.5,
                    y,
                    z + math.sin(angle) * depth * 0.5,
                )))
            rings.append(ring)
        for j in range(len(rings) - 1):
            for i in range(steps):
                a = rings[j][i]
                b = rings[j][(i + 1) % steps]
                c = rings[j + 1][(i + 1) % steps]
                d = rings[j + 1][i]
                self.add_face((a, b, c))
                self.add_face((a, c, d))
        bottom = self.add_vertex((
            sum(self.vertices[i][0] for i in rings[0]) / steps,
            sections[0]["position"],
            sum(self.vertices[i][2] for i in rings[0]) / steps,
        ))
        top = self.add_vertex((
            sum(self.vertices[i][0] for i in rings[-1]) / steps,
            sections[-1]["position"],
            sum(self.vertices[i][2] for i in rings[-1]) / steps,
        ))
        for i in range(steps):
            self.add_face((bottom, rings[0][(i + 1) % steps], rings[0][i]))
            self.add_face((top, rings[-1][i], rings[-1][(i + 1) % steps]))

    def add_tube(self, points, radius, sides=8, end_radius=None):
        points = [tuple(p) for p in points]
        if len(points) < 2:
            return
        end_radius = radius if end_radius is None else end_radius
        rings = []
        for i, point in enumerate(points):
            tangent = unit(vsub(points[min(i + 1, len(points) - 1)], points[max(0, i - 1)]))
            reference = (0.0, 0.0, 1.0)
            if abs(dot(tangent, reference)) > 0.92:
                reference = (1.0, 0.0, 0.0)
            normal = unit(cross(tangent, reference))
            binormal = unit(cross(tangent, normal))
            t = i / max(1, len(points) - 1)
            r = radius * (1.0 - t) + end_radius * t
            ring = []
            for j in range(sides):
                angle = TAU * j / sides
                offset = vadd(vmul(normal, math.cos(angle) * r), vmul(binormal, math.sin(angle) * r))
                ring.append(self.add_vertex(vadd(point, offset)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for j in range(sides):
                a = rings[i][j]
                b = rings[i][(j + 1) % sides]
                c = rings[i + 1][(j + 1) % sides]
                d = rings[i + 1][j]
                self.add_face((a, b, c))
                self.add_face((a, c, d))
        self.add_face(tuple(reversed(rings[0])))
        self.add_face(tuple(rings[-1]))

    def add_ribbon(self, points, half_width, thickness):
        points = [tuple(p) for p in points]
        if len(points) < 2:
            return
        rings = []
        for i, point in enumerate(points):
            tangent = unit(vsub(points[min(i + 1, len(points) - 1)], points[max(0, i - 1)]))
            lateral = unit((-tangent[1], tangent[0], 0.0))
            if length(lateral) < 1e-8:
                lateral = (1.0, 0.0, 0.0)
            left = vadd(point, vmul(lateral, half_width))
            right = vsub(point, vmul(lateral, half_width))
            front_l = (left[0], left[1], point[2] + thickness * 0.5)
            front_r = (right[0], right[1], point[2] + thickness * 0.5)
            back_l = (left[0], left[1], point[2] - thickness * 0.5)
            back_r = (right[0], right[1], point[2] - thickness * 0.5)
            rings.append([
                self.add_vertex(front_l), self.add_vertex(front_r),
                self.add_vertex(back_r), self.add_vertex(back_l),
            ])
        for i in range(len(rings) - 1):
            a, b = rings[i], rings[i + 1]
            for j in range(4):
                self.add_face((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
        self.add_face(tuple(reversed(rings[0])))
        self.add_face(tuple(rings[-1]))

    def add_extruded_polygon(self, polygon, z_center, thickness, round_passes=0):
        points = clean_polygon([tuple(p) for p in polygon])
        for _ in range(round_passes):
            points = chaikin(points)
        if len(points) < 3:
            raise ValueError("polygon has fewer than three unique vertices")
        triangles = triangulate(points)
        back_z = z_center - thickness * 0.5
        front_z = z_center + thickness * 0.5
        back = [self.add_vertex((x, y, back_z)) for x, y in points]
        front = [self.add_vertex((x, y, front_z)) for x, y in points]
        for tri in triangles:
            self.add_face((back[tri[0]], back[tri[2]], back[tri[1]]))
            self.add_face(tuple(front[i] for i in tri))
        n = len(points)
        for i in range(n):
            j = (i + 1) % n
            self.add_face((back[i], back[j], front[j]))
            self.add_face((back[i], front[j], front[i]))


def clean_polygon(points):
    cleaned = []
    for point in points:
        if not cleaned or math.dist(point, cleaned[-1]) > 1e-8:
            cleaned.append(point)
    if len(cleaned) > 1 and math.dist(cleaned[0], cleaned[-1]) < 1e-8:
        cleaned.pop()
    changed = True
    while changed and len(cleaned) > 3:
        changed = False
        result = []
        for i, point in enumerate(cleaned):
            prev = cleaned[i - 1]
            nxt = cleaned[(i + 1) % len(cleaned)]
            area = (point[0] - prev[0]) * (nxt[1] - point[1]) - (point[1] - prev[1]) * (nxt[0] - point[0])
            if abs(area) < 1e-9:
                changed = True
            else:
                result.append(point)
        if len(result) >= 3:
            cleaned = result
        else:
            break
    return cleaned


def chaikin(points):
    result = []
    for i, point in enumerate(points):
        nxt = points[(i + 1) % len(points)]
        result.append((0.75 * point[0] + 0.25 * nxt[0], 0.75 * point[1] + 0.25 * nxt[1]))
        result.append((0.25 * point[0] + 0.75 * nxt[0], 0.25 * point[1] + 0.75 * nxt[1]))
    return result


def polygon_area(points):
    return sum(points[i][0] * points[(i + 1) % len(points)][1] - points[(i + 1) % len(points)][0] * points[i][1] for i in range(len(points))) * 0.5


def point_in_triangle(point, a, b, c):
    c1 = (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])
    c2 = (c[0] - b[0]) * (point[1] - b[1]) - (c[1] - b[1]) * (point[0] - b[0])
    c3 = (a[0] - c[0]) * (point[1] - c[1]) - (a[1] - c[1]) * (point[0] - c[0])
    return (c1 >= -1e-10 and c2 >= -1e-10 and c3 >= -1e-10) or (c1 <= 1e-10 and c2 <= 1e-10 and c3 <= 1e-10)


def triangulate(points):
    points = clean_polygon(points)
    order = list(range(len(points)))
    if polygon_area(points) < 0:
        points = list(reversed(points))
        order = list(reversed(order))
    remaining = list(range(len(points)))
    result = []
    guard = 0
    while len(remaining) > 3 and guard < len(points) * len(points):
        guard += 1
        ear_found = False
        for index in range(len(remaining)):
            ia = remaining[index - 1]
            ib = remaining[index]
            ic = remaining[(index + 1) % len(remaining)]
            a, b, c = points[ia], points[ib], points[ic]
            turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if turn <= 1e-10:
                continue
            if any(point_in_triangle(points[k], a, b, c) for k in remaining if k not in (ia, ib, ic)):
                continue
            result.append((ia, ib, ic))
            del remaining[index]
            ear_found = True
            break
        if not ear_found:
            raise ValueError("unable to triangulate polygon; check contour for intersections")
    if len(remaining) == 3:
        result.append(tuple(remaining))
    return [tuple(order[index] for index in triangle) for triangle in result]


def px_to_world(point, config):
    x, y = point
    left, top, right, bottom = config["characterBounds"]
    h = float(config["heightPixels"])
    return ((x - config["centerX"]) / h, 1.0 - (y - top) / h)


def curve_points(points, config, z, samples_per_span=4):
    world = [px_to_world(point, config) for point in points]
    if len(world) < 3:
        return [(x, y, z) for x, y in world]
    result = []
    for i in range(len(world) - 1):
        p0 = world[max(0, i - 1)]
        p1 = world[i]
        p2 = world[i + 1]
        p3 = world[min(len(world) - 1, i + 2)]
        for step in range(samples_per_span):
            t = step / samples_per_span
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2 + (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2 + (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3)
            result.append((x, y, z))
    result.append((world[-1][0], world[-1][1], z))
    return result


def profile_sections(profile):
    return [{
        "position": float(section["position"]),
        "width": float(section["width"]),
        "depth": float(section["depth"]),
        "center": section.get("center"),
    } for section in profile["sections"]]


def feature_point(point, config, z):
    x, y = px_to_world(point, config)
    return (x, y, z)


def build_character(inputs, refinement):
    annotations = inputs["source_annotations"]
    segments = inputs["segments"]["segments"]
    profiles = inputs["volumetric_profile"]["profiles"]
    segment_ref = refinement["segments"]
    config = refinement
    segment_by_id = {segment["id"]: segment for segment in segments}
    meshes = {}

    def mesh_for(segment_id, method=None, provenance=None):
        if segment_id not in meshes:
            spec = segment_ref[segment_id]
            meshes[segment_id] = Mesh(
                segment_id,
                spec["material"],
                method or spec["method"],
                provenance or segment_by_id[segment_id].get("provenance", "OBSERVED"),
            )
        return meshes[segment_id]

    for segment_id, spec in segment_ref.items():
        segment = segment_by_id[segment_id]
        mesh = mesh_for(segment_id)
        if segment_id in profiles:
            profile = profiles[segment_id]
            sections = profile_sections(profile)
            overrides = refinement.get("profileCenterOverrides", {}).get(segment_id, [])
            for index, (center_x, _) in enumerate(overrides):
                if index < len(sections):
                    sections[index]["center"] = [center_x, sections[index]["position"], 0.0]
            x_scale = (config["characterBounds"][2] - config["characterBounds"][0]) / config["heightPixels"]
            mesh.add_loft(sections, center_z=spec.get("depthCenter", 0.0), x_scale=x_scale)
            geometry = refinement.get("geometryOverrides", {}).get(segment_id, {})
            if geometry.get("contour"):
                mesh.current_material = "leather"
                mesh.add_extruded_polygon([px_to_world(p, config) for p in geometry["contour"]], spec.get("depthCenter", 0.0), spec.get("thickness", 0.045), round_passes=1)
                mesh.current_material = None
            continue
        polygon = segment["annotations"]["pixelPolygon"]
        z_center = spec.get("depthCenter", 0.0)
        thickness = spec.get("thickness", 0.045)
        method = spec["method"]
        geometry = refinement.get("geometryOverrides", {}).get(segment_id, {})
        if geometry.get("contours"):
            for contour in geometry["contours"]:
                world = [px_to_world(p, config) for p in contour]
                mesh.add_extruded_polygon(world, z_center, thickness, round_passes=1)
        elif method == "curved_swept_strip" and geometry.get("centerline"):
            path = geometry["centerline"]
            world = curve_points(path, config, z_center, samples_per_span=5)
            mesh.add_ribbon(world, half_width=0.012, thickness=thickness)
        elif method == "facial_surface_features" and geometry.get("ellipsoidCenter"):
            center = feature_point(geometry["ellipsoidCenter"], config, z_center)
            mesh.add_ellipsoid(center, tuple(geometry.get("radii", [0.05, 0.06, 0.02])), steps=28, stacks=16)
        else:
            world = [px_to_world(p, config) for p in polygon]
            mesh.add_extruded_polygon(world, z_center, thickness, round_passes=1)
        for extra in geometry.get("additionalContours", []):
            mesh.current_material = extra.get("material", spec["material"])
            world = [px_to_world(p, config) for p in extra["contour"]]
            mesh.add_extruded_polygon(world, extra.get("z", z_center), extra.get("thickness", thickness), round_passes=1)
        mesh.current_material = None

    if "face" in meshes and "headFeatures" in refinement.get("addedHypotheses", {}):
        add_face_details(meshes["face"], refinement, config)
    if "hair" in meshes and "hairLocks" in refinement.get("identityDetails", {}):
        add_hair_details(meshes["hair"], refinement, config)
    add_garment_details(meshes, refinement, config)
    add_accessory_details(meshes, refinement, config)
    add_forearms(meshes, refinement, config)
    add_fingers(meshes, refinement, config)
    add_boot_details(meshes, refinement, config)
    return list(meshes.values())


def add_face_details(mesh, refinement, config):
    details = refinement["addedHypotheses"]["headFeatures"]
    eye_centers = details["eyeCenters"]
    sclera, iris, pupil = [float(v) for v in details["eyeRadii"]]
    for point in eye_centers:
        x, y = px_to_world(point, config)
        mesh.add_ellipsoid((x, y, 0.087), (sclera, iris, 0.008), 20, 12)
        mesh.current_material = "iris"
        mesh.add_ellipsoid((x, y - 0.001, 0.095), (iris, iris * 0.8, 0.005), 18, 10)
        mesh.current_material = "pupil"
        mesh.add_ellipsoid((x, y - 0.001, 0.099), (pupil, pupil * 1.1, 0.003), 16, 8)
        mesh.current_material = "eye_white"
        mesh.add_ellipsoid((x - 0.003, y + 0.005, 0.102), (0.003, 0.003, 0.002), 10, 6)
        mesh.current_material = "skin"
    for point in details["earCenters"]:
        x, y = px_to_world(point, config)
        mesh.add_ellipsoid((x, y, 0.025), (0.017, 0.027, 0.022), 18, 12)
    nose = feature_point(details["noseTip"], config, 0.100)
    mesh.add_ellipsoid((nose[0], nose[1] + 0.005, nose[2]), (0.012, 0.018, 0.015), 18, 12)
    mouth = feature_point(details["mouthCenter"], config, 0.093)
    smile = [
        (mouth[0] - 0.025, mouth[1] + 0.002, mouth[2]),
        (mouth[0] - 0.014, mouth[1] - 0.004, mouth[2] + 0.002),
        (mouth[0], mouth[1] - 0.006, mouth[2] + 0.002),
        (mouth[0] + 0.014, mouth[1] - 0.004, mouth[2] + 0.002),
        (mouth[0] + 0.025, mouth[1] + 0.002, mouth[2]),
    ]
    mesh.current_material = "lip"
    mesh.add_tube(smile, 0.0028, sides=7)
    upper_lip = [(p[0], p[1] + 0.004, p[2] + 0.001) for p in smile]
    mesh.add_tube(upper_lip, 0.0018, sides=6)
    mesh.current_material = "skin"
    for eye in eye_centers:
        x, y = px_to_world(eye, config)
        brow = [
            (x - 0.022, y + 0.018, 0.088),
            (x - 0.010, y + 0.025, 0.091),
            (x + 0.005, y + 0.026, 0.091),
            (x + 0.022, y + 0.018, 0.088),
        ]
        mesh.current_material = "hair"
        mesh.add_tube(brow, 0.0040, sides=8)
        mesh.current_material = "skin"


def add_hair_details(mesh, refinement, config):
    mesh.current_material = "hair_highlight"
    for path in refinement["identityDetails"]["hairLocks"]:
        points = curve_points(path, config, 0.071, samples_per_span=6)
        mesh.add_tube(points, 0.0055, sides=8)
    mesh.current_material = None


def add_garment_details(meshes, refinement, config):
    details = refinement.get("identityDetails", {})
    for segment_id, field, z, radius in (
        ("jacket", "jacketSeams", 0.066, 0.0015),
        ("trousers", "trouserSeams", 0.075, 0.0016),
        ("scarf", "scarfFoldLines", 0.073, 0.0018),
    ):
        mesh = meshes.get(segment_id)
        if mesh is None:
            continue
        mesh.current_material = "stitch"
        for path in details.get(field, []):
            mesh.add_tube(curve_points(path, config, z, 5), radius, sides=6)
        mesh.current_material = None

    shirt = meshes.get("shirt")
    if shirt is not None:
        shirt.current_material = "metal"
        for point in details.get("shirtButtons", []):
            x, y = px_to_world(point, config)
            shirt.add_ellipsoid((x, y, 0.087), (0.0045, 0.0045, 0.0025), 10, 8)
        shirt.current_material = "stitch"
        shirt.add_tube(curve_points([[512,385],[510,450],[512,493]], config, 0.086, 3), 0.0014, 6)
        shirt.current_material = None

    belt = meshes.get("belt")
    if belt is not None:
        bx, by = px_to_world([512, 635], config)
        belt.current_material = "metal"
        belt.add_extruded_polygon([
            (bx - 0.025, by - 0.013), (bx + 0.025, by - 0.013),
            (bx + 0.025, by + 0.013), (bx - 0.025, by + 0.013),
        ], 0.088, 0.008)
        belt.current_material = None


def add_accessory_details(meshes, refinement, config):
    bag = meshes.get("bag")
    if bag is None:
        return
    bag_poly = [
        [291,690],[310,655],[357,642],[400,680],[412,747],[391,784],
        [320,788],[282,752],[276,713]
    ]
    bag.current_material = "bag"
    bag.add_extruded_polygon([px_to_world(p, config) for p in bag_poly], 0.121, 0.018, round_passes=1)
    bx, by = px_to_world([340, 670], config)
    bag.current_material = "metal"
    bag.add_ellipsoid((bx, by, 0.134), (0.009, 0.007, 0.004), 12, 8)
    bag.current_material = None


def add_forearms(meshes, refinement, config):
    for arm in refinement.get("addedHypotheses", {}).get("forearms", []):
        mesh = Mesh(arm["id"], arm["material"], "tapered_skin_forearm_sweep", arm["provenance"])
        start = px_to_world(arm["from"], config)
        end = px_to_world(arm["to"], config)
        steps = 8
        points = []
        for i in range(steps + 1):
            t = i / steps
            x = start[0] * (1 - t) + end[0] * t
            y = start[1] * (1 - t) + end[1] * t
            points.append((x, y, 0.035))
        # A tapered sequence of elliptical sections gives a softly organic capsule.
        tangent = unit(vsub(points[-1], points[0]))
        lateral = unit((-tangent[1], tangent[0], 0))
        if length(lateral) < 1e-6:
            lateral = (1.0, 0.0, 0.0)
        rings = []
        for i, point in enumerate(points):
            t = i / steps
            radius = arm["radiusStart"] * (1 - t) + arm["radiusEnd"] * t
            ring = []
            for j in range(12):
                angle = TAU * j / 12
                ring.append(mesh.add_vertex((
                    point[0] + lateral[0] * math.cos(angle) * radius,
                    point[1] + lateral[1] * math.cos(angle) * radius,
                    point[2] + math.sin(angle) * radius * 0.82,
                )))
            rings.append(ring)
        for i in range(steps):
            for j in range(12):
                mesh.add_face((rings[i][j], rings[i][(j + 1) % 12], rings[i + 1][(j + 1) % 12], rings[i + 1][j]))
        mesh.add_face(tuple(reversed(rings[0])))
        mesh.add_face(tuple(rings[-1]))
        meshes[arm["id"]] = mesh


def add_fingers(meshes, refinement, config):
    hypotheses = refinement.get("addedHypotheses", {}).get("fingerPaths", {})
    radius = hypotheses.get("radius", 0.0065)
    for hand_id, paths in hypotheses.items():
        if hand_id not in ("left_hand", "right_hand"):
            continue
        hand = meshes[hand_id]
        for path in paths:
            hand.add_tube(curve_points(path, config, 0.059, 4), radius, sides=8, end_radius=radius * 0.45)


def add_boot_details(meshes, refinement, config):
    laces = refinement.get("identityDetails", {}).get("bootLaces", {})
    for side, points in laces.items():
        boot = meshes.get(side + "_boot")
        if boot is None:
            continue
        # Thick sole and raised lacing are solid mesh, not a texture overlay.
        sole_poly = [
            [270,1474],[382,1476],[389,1494],[365,1506],[276,1501]
        ] if side == "left" else [
            [610,1474],[724,1476],[744,1494],[720,1506],[616,1501]
        ]
        boot.current_material = "sole"
        boot.add_extruded_polygon([px_to_world(p, config) for p in sole_poly], 0.074, 0.030, round_passes=1)
        boot.current_material = "stitch"
        boot.add_tube(curve_points(points, config, 0.089, 4), 0.0025, sides=6)
        boot.current_material = None


def mesh_normals(mesh):
    normals = [(0.0, 0.0, 0.0) for _ in mesh.vertices]
    for face in mesh.faces:
        if len(face) < 3:
            continue
        origin = mesh.vertices[face[0]]
        for index in range(1, len(face) - 1):
            a = mesh.vertices[face[index]]
            b = mesh.vertices[face[index + 1]]
            normal = cross(vsub(a, origin), vsub(b, origin))
            for vertex_index in (face[0], face[index], face[index + 1]):
                normals[vertex_index] = vadd(normals[vertex_index], normal)
    return [unit(normal) for normal in normals]


def mesh_volume(mesh):
    volume = 0.0
    for face in mesh.faces:
        for i in range(1, len(face) - 1):
            a = mesh.vertices[face[0]]
            b = mesh.vertices[face[i]]
            c = mesh.vertices[face[i + 1]]
            volume += dot(a, cross(b, c)) / 6.0
    return abs(volume)


def validate_meshes(meshes):
    errors = []
    stats = []
    for mesh in meshes:
        if not mesh.vertices or not mesh.faces:
            errors.append(mesh.name + ": empty mesh")
            continue
        if any(not all(math.isfinite(value) for value in point) for point in mesh.vertices):
            errors.append(mesh.name + ": non-finite vertex")
        if any(index < 0 or index >= len(mesh.vertices) for face in mesh.faces for index in face):
            errors.append(mesh.name + ": invalid index")
        degenerate = 0
        edge_counts = {}
        for face in mesh.faces:
            if len(face) < 3:
                errors.append(mesh.name + ": face has fewer than three indices")
                continue
            for i in range(1, len(face) - 1):
                a, b, c = (mesh.vertices[face[j]] for j in (0, i, i + 1))
                if length(cross(vsub(b, a), vsub(c, a))) < 1e-10:
                    degenerate += 1
            for index in range(len(face)):
                a = face[index]
                b = face[(index + 1) % len(face)]
                key = (min(a, b), max(a, b))
                edge_counts[key] = edge_counts.get(key, 0) + 1
        open_edges = sum(1 for count in edge_counts.values() if count != 2)
        volume = mesh_volume(mesh)
        if degenerate:
            errors.append(f"{mesh.name}: {degenerate} degenerate triangles")
        if volume < 1e-10:
            errors.append(mesh.name + ": zero enclosed volume")
        stats.append({
            "name": mesh.name,
            "vertices": len(mesh.vertices),
            "faces": len(mesh.faces),
            "degenerateTriangles": degenerate,
            "nonManifoldEdges": open_edges,
            "signedVolumeMagnitude": round(volume, 9),
            "method": mesh.method,
            "provenance": mesh.provenance,
        })
    if errors:
        raise ValueError("\n".join(errors))
    return stats


def validate_attachments(meshes, attachments):
    names = {mesh.name for mesh in meshes}
    for name in names:
        parent = attachments.get(name)
        if parent is not None and parent not in names:
            raise ValueError(f"{name}: attachment parent {parent!r} is missing")
    for name in names:
        seen = set()
        current = name
        while current is not None:
            if current in seen:
                raise ValueError(f"attachment cycle at {current}")
            seen.add(current)
            current = attachments.get(current)
    return True


def linear_channel(value):
    value = value / 255.0
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def export_glb(meshes, materials, path, attachments):
    binary = bytearray()
    buffer_views = []
    accessors = []
    gltf_meshes = []
    nodes = []
    gltf_materials = []
    material_index = {}

    for name, spec in materials.items():
        rgb = hex_color(spec["color"])
        material_index[name] = len(gltf_materials)
        gltf_materials.append({
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [linear_channel(c) for c in rgb] + [1.0],
                "metallicFactor": float(spec.get("metallic", 0.0)),
                "roughnessFactor": float(spec.get("roughness", 0.8)),
            },
            "doubleSided": True,
        })

    def add_view(data, target=None):
        while len(binary) % 4:
            binary.append(0)
        offset = len(binary)
        binary.extend(data)
        view = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target:
            view["target"] = target
        buffer_views.append(view)
        return len(buffer_views) - 1

    for mesh in meshes:
        positions = [value for vertex in mesh.vertices for value in vertex]
        normals = [value for normal in mesh_normals(mesh) for value in normal]
        grouped_indices = {}
        for face, face_material in zip(mesh.faces, mesh.face_materials):
            bucket = grouped_indices.setdefault(face_material, [])
            for i in range(1, len(face) - 1):
                bucket.extend((face[0], face[i], face[i + 1]))
        p_data = struct.pack("<" + "f" * len(positions), *positions)
        n_data = struct.pack("<" + "f" * len(normals), *normals)
        p_view = add_view(p_data, 34962)
        n_view = add_view(n_data, 34962)
        mins = [min(vertex[i] for vertex in mesh.vertices) for i in range(3)]
        maxs = [max(vertex[i] for vertex in mesh.vertices) for i in range(3)]
        p_accessor = len(accessors)
        accessors.append({"bufferView": p_view, "componentType": 5126, "count": len(mesh.vertices), "type": "VEC3", "min": mins, "max": maxs})
        n_accessor = len(accessors)
        accessors.append({"bufferView": n_view, "componentType": 5126, "count": len(mesh.vertices), "type": "VEC3"})
        primitives = []
        for material, indices in sorted(grouped_indices.items()):
            material = material if material in material_index else "skin"
            i_data = struct.pack("<" + "I" * len(indices), *indices)
            i_view = add_view(i_data, 34963)
            i_accessor = len(accessors)
            accessors.append({"bufferView": i_view, "componentType": 5125, "count": len(indices), "type": "SCALAR"})
            primitives.append({
                "attributes": {"POSITION": p_accessor, "NORMAL": n_accessor},
                "indices": i_accessor,
                "material": material_index[material],
                "mode": 4,
            })
        gltf_meshes.append({
            "name": mesh.name,
            "primitives": primitives,
            "extras": {"constructionMethod": mesh.method, "provenance": mesh.provenance},
        })
        nodes.append({
            "name": mesh.name,
            "mesh": len(gltf_meshes) - 1,
            "extras": {"attachmentParent": attachments.get(mesh.name), "localGeometryCoordinates": "characterHeight world frame; node transforms identity"},
        })

    node_by_name = {mesh.name: index for index, mesh in enumerate(meshes)}
    roots = []
    for mesh in meshes:
        parent_name = attachments.get(mesh.name)
        if parent_name in node_by_name:
            nodes[node_by_name[parent_name]].setdefault("children", []).append(node_by_name[mesh.name])
        else:
            roots.append(node_by_name[mesh.name])

    document = {
        "asset": {"version": "2.0", "generator": "EXVIDSkill CVR-02 procedural core"},
        "scene": 0,
        "scenes": [{"nodes": roots}],
        "nodes": nodes,
        "meshes": gltf_meshes,
        "materials": gltf_materials,
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
        "extras": {"coordinateSystem": "Y-up; +Z toward observed front", "heightUnits": "characterHeight"},
    }
    json_chunk = json.dumps(document, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    while len(json_chunk) % 4:
        json_chunk += b" "
    while len(binary) % 4:
        binary.append(0)
    total = 12 + 8 + len(json_chunk) + 8 + len(binary)
    with pathlib.Path(path).open("wb") as stream:
        stream.write(struct.pack("<4sII", b"glTF", 2, total))
        stream.write(struct.pack("<I4s", len(json_chunk), b"JSON"))
        stream.write(json_chunk)
        stream.write(struct.pack("<I4s", len(binary), b"BIN\x00"))
        stream.write(binary)


def export_obj(meshes, materials, obj_path):
    mtl_path = obj_path.with_suffix(".mtl")
    with mtl_path.open("w", encoding="utf-8") as stream:
        for name, spec in materials.items():
            r, g, b = [v / 255 for v in hex_color(spec["color"])]
            stream.write(f"newmtl {name}\nKd {r:.6f} {g:.6f} {b:.6f}\nKa 0.180000 0.180000 0.180000\nKs 0.12 0.12 0.12\nNs 32\n\n")
    with obj_path.open("w", encoding="utf-8") as stream:
        stream.write("mtllib " + mtl_path.name + "\n")
        base = 1
        for mesh in meshes:
            stream.write(f"o {mesh.name}\n")
            for v in mesh.vertices:
                stream.write(f"v {v[0]:.7f} {v[1]:.7f} {v[2]:.7f}\n")
            active_material = None
            for face, face_material in zip(mesh.faces, mesh.face_materials):
                if face_material != active_material:
                    stream.write(f"usemtl {face_material}\n")
                    active_material = face_material
                stream.write("f " + " ".join(str(base + i) for i in face) + "\n")
            base += len(mesh.vertices)


def write_viewer(path):
    html = """<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EXVID CVR-02 native mesh viewer</title>
<style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#d9dde1;font:14px system-ui;color:#16202a}#info{position:absolute;z-index:2;left:12px;top:10px;padding:8px 12px;background:#ffffffd8;border-radius:6px}canvas{display:block}</style></head>
<body><div id="info">EXVIDSkill CVR-02 · drag to orbit · scroll to zoom · character.glb</div>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}</script>
<script type="module">
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js';
import {OrbitControls} from 'https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/loaders/GLTFLoader.js';
const scene=new THREE.Scene();scene.background=new THREE.Color(0xd9dde1);
const camera=new THREE.PerspectiveCamera(32,innerWidth/innerHeight,.01,100);camera.position.set(1.8,1.1,2.7);
const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(devicePixelRatio);renderer.setSize(innerWidth,innerHeight);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;document.body.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xffffff,0x68707a,2.1));const key=new THREE.DirectionalLight(0xffffff,3.2);key.position.set(2,3,4);scene.add(key);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(5,5),new THREE.MeshStandardMaterial({color:0xc2c6ca,roughness:.9}));floor.rotation.x=-Math.PI/2;floor.position.y=-.018;scene.add(floor);
const controls=new OrbitControls(camera,renderer.domElement);controls.target.set(0,.5,0);controls.enableDamping=true;
new GLTFLoader().load('character.glb',g=>{scene.add(g.scene);},undefined,e=>{document.getElementById('info').textContent='GLB load failed: '+e.message;});
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
function frame(){requestAnimationFrame(frame);controls.update();renderer.render(scene,camera)}frame();
</script></body></html>"""
    pathlib.Path(path).write_text(html, encoding="utf-8")


def render_mesh(meshes, materials, output, yaw=0.0, width=640, height=960, scale=1.0, background=(235, 237, 239)):
    if Image is None:
        raise RuntimeError("Pillow is required only for offline preview rendering")
    if np is None:
        raise RuntimeError("NumPy is required only for depth-buffered offline preview rendering")
    color_buffer = np.empty((height, width, 3), dtype=np.uint8)
    color_buffer[:, :] = background
    depth_buffer = np.full((height, width), -np.inf, dtype=np.float32)
    cos_yaw, sin_yaw = math.cos(yaw), math.sin(yaw)
    all_points = []
    for mesh in meshes:
        for x, y, z in mesh.vertices:
            sx = x * cos_yaw - z * sin_yaw
            depth = x * sin_yaw + z * cos_yaw
            all_points.append((sx, y, depth))
    min_x = min(point[0] for point in all_points) - 0.035
    max_x = max(point[0] for point in all_points) + 0.035
    min_y = min(point[1] for point in all_points) - 0.025
    max_y = max(point[1] for point in all_points) + 0.025
    world_h = max_y - min_y
    pixels_per_unit = min(width * 0.84 / max(0.001, max_x - min_x), height * 0.88 / world_h) * scale
    center_x = (min_x + max_x) * 0.5
    offset_x = width * 0.5 - center_x * pixels_per_unit
    offset_y = height * 0.5 - (min_y + max_y) * 0.5 * pixels_per_unit

    light = unit((0.35, 0.65, 0.75))
    for mesh in meshes:
        normals = mesh_normals(mesh)
        color_by_material = {
            name: np.asarray(hex_color(materials.get(name, materials["skin"])["color"]), dtype=np.float32)
            for name in set(mesh.face_materials)
        }
        projected = []
        camera_depth = []
        vertex_shade = []
        for index, (x, y, z) in enumerate(mesh.vertices):
            sx = x * cos_yaw - z * sin_yaw
            projected.append((sx * pixels_per_unit + offset_x, height - (y * pixels_per_unit + offset_y)))
            camera_depth.append(x * sin_yaw + z * cos_yaw)
            vertex_shade.append(0.55 + 0.45 * abs(dot(normals[index], light)))
        for face_index, face in enumerate(mesh.faces):
            face_material = mesh.face_materials[face_index] if face_index < len(mesh.face_materials) else mesh.material
            if len(face) < 3:
                continue
            for i in range(1, len(face) - 1):
                ids = (face[0], face[i], face[i + 1])
                p0, p1, p2 = (projected[index] for index in ids)
                x0, y0 = p0
                x1, y1 = p1
                x2, y2 = p2
                min_px = max(0, int(math.floor(min(x0, x1, x2))))
                max_px = min(width - 1, int(math.ceil(max(x0, x1, x2))))
                min_py = max(0, int(math.floor(min(y0, y1, y2))))
                max_py = min(height - 1, int(math.ceil(max(y0, y1, y2))))
                if min_px > max_px or min_py > max_py:
                    continue
                denominator = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                if abs(denominator) < 1e-10:
                    continue
                yy, xx = np.mgrid[min_py:max_py + 1, min_px:max_px + 1]
                xx = xx + 0.5
                yy = yy + 0.5
                w0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / denominator
                w1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / denominator
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-5) & (w1 >= -1e-5) & (w2 >= -1e-5)
                if not inside.any():
                    continue
                z0, z1, z2 = (camera_depth[index] for index in ids)
                z = w0 * z0 + w1 * z1 + w2 * z2
                depth_region = depth_buffer[min_py:max_py + 1, min_px:max_px + 1]
                visible = inside & (z >= depth_region)
                if not visible.any():
                    continue
                s0, s1, s2 = (vertex_shade[index] for index in ids)
                shade = np.clip(w0 * s0 + w1 * s1 + w2 * s2, 0.42, 1.0)
                base_color = color_by_material[face_material]
                shaded = np.clip(shade[:, :, None] * base_color[None, None, :], 0, 255).astype(np.uint8)
                depth_region[visible] = z[visible]
                color_region = color_buffer[min_py:max_py + 1, min_px:max_px + 1]
                color_region[visible] = shaded[visible]
    image = Image.fromarray(color_buffer, "RGB")
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((width * 0.30, height * 0.925, width * 0.70, height * 0.955), fill=(85, 88, 92, 48))
    image = Image.alpha_composite(image.convert("RGBA"), shadow).convert("RGB")
    image.save(output, format="PNG", optimize=True)
    return image


def render_turntable(meshes, materials, output):
    if Image is None:
        return
    frames = []
    for index in range(12):
        yaw = TAU * index / 12
        frames.append(render_mesh(meshes, materials, output, yaw, 320, 480))
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0,
        optimize=True,
        disposal=2,
    )


def make_comparison(reference_path, mesh_front_path, output_path):
    if Image is None:
        return
    ref = Image.open(reference_path).convert("RGB")
    result = Image.open(mesh_front_path).convert("RGB")
    panel_h = 900
    panel_w = 600
    def fit(img):
        ratio = min((panel_w - 32) / img.width, (panel_h - 60) / img.height)
        size = (int(img.width * ratio), int(img.height * ratio))
        resized = img.resize(size, Image.Resampling.LANCZOS)
        panel = Image.new("RGB", (panel_w, panel_h), (244, 245, 246))
        panel.paste(resized, ((panel_w - size[0]) // 2, 48 + (panel_h - 48 - size[1]) // 2))
        return panel
    left, right = fit(ref), fit(result)
    draw = ImageDraw.Draw(left)
    draw.text((16, 14), "ORIGINAL FRONT — PRIMARY REFERENCE", fill=(30, 40, 50))
    draw = ImageDraw.Draw(right)
    draw.text((16, 14), "CVR-02 GENERATED MESH — FRONT VIEW", fill=(30, 40, 50))
    canvas = Image.new("RGB", (panel_w * 2, panel_h), "white")
    canvas.paste(left, (0, 0))
    canvas.paste(right, (panel_w, 0))
    canvas.save(output_path, format="PNG", optimize=True)


def write_manifest(path, input_paths, output_paths, stats, started, duration):
    manifest = {
        "schema": "TSA-EXVID-CVR02-OUTPUT/v1.0",
        "sourceHashes": {str(p): digest(p) for p in input_paths},
        "outputHashes": {str(p.name): digest(p) for p in output_paths if p.exists()},
        "meshCount": len(stats),
        "totalVertices": sum(item["vertices"] for item in stats),
        "totalFaces": sum(item["faces"] for item in stats),
        "nonManifoldMeshCount": sum(1 for item in stats if item["nonManifoldEdges"]),
        "durationSeconds": round(duration, 3),
        "meshes": stats,
    }
    pathlib.Path(path).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def generate(input_dir=INPUT, reference_dir=REFS, output_dir=OUT):
    started = time.perf_counter()
    output_dir = pathlib.Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "source_annotations": pathlib.Path(input_dir) / "source_annotations.json",
        "segments": pathlib.Path(input_dir) / "segments.json",
        "reference_analysis": pathlib.Path(input_dir) / "reference_analysis.json",
        "volumetric_profile": pathlib.Path(input_dir) / "volumetric_profile.json",
        "refinement": pathlib.Path(__file__).with_name("refinement.v1.json"),
    }
    inputs = {key: read_json(path) for key, path in paths.items()}
    expected_hashes = inputs["refinement"]["sourceBinding"]
    if digest(pathlib.Path(reference_dir) / "front.png") != expected_hashes["front"]:
        raise ValueError("front reference hash does not match refinement binding")
    if digest(pathlib.Path(reference_dir) / "side-back-hypotheses.png") != expected_hashes["sideBackHypotheses"]:
        raise ValueError("side/back hypothesis hash does not match refinement binding")
    meshes = build_character(inputs, inputs["refinement"])
    stats = validate_meshes(meshes)
    materials = inputs["refinement"]["materials"]
    validate_attachments(meshes, inputs["refinement"]["attachments"])

    glb = output_dir / "character.glb"
    obj = output_dir / "character.obj"
    export_glb(meshes, materials, glb, inputs["refinement"]["attachments"])
    export_obj(meshes, materials, obj)
    write_viewer(output_dir / "viewer.html")
    render_paths = []
    views = [
        ("front.png", 0.0),
        ("three_quarter.png", math.radians(35)),
        ("side.png", math.pi / 2),
        ("back.png", math.pi),
    ]
    for name, yaw in views:
        path = output_dir / name
        render_mesh(meshes, materials, path, yaw=yaw, width=512, height=768)
        render_paths.append(path)
    turntable = output_dir / "turntable.gif"
    render_turntable(meshes, materials, turntable)
    compare = output_dir / "reference_comparison.png"
    make_comparison(pathlib.Path(reference_dir) / "front.png", output_dir / "front.png", compare)
    output_paths = [glb, obj, obj.with_suffix(".mtl"), output_dir / "viewer.html", *render_paths, turntable, compare]
    manifest = write_manifest(output_dir / "geometry_manifest.json", list(paths.values()), output_paths, stats, started, time.perf_counter() - started)
    return {
        "character": str(glb),
        "obj": str(obj),
        "viewer": str(output_dir / "viewer.html"),
        "renders": [str(path) for path in render_paths],
        "turntable": str(turntable),
        "comparison": str(compare),
        "meshCount": len(meshes),
        "totalVertices": manifest["totalVertices"],
        "totalFaces": manifest["totalFaces"],
        "nonManifoldMeshCount": manifest["nonManifoldMeshCount"],
        "durationSeconds": manifest["durationSeconds"],
    }


def main():
    parser = argparse.ArgumentParser(description="Build CVR-01 data into a reusable native mesh and offline views")
    parser.add_argument("--input-dir", type=pathlib.Path, default=INPUT)
    parser.add_argument("--reference-dir", type=pathlib.Path, default=REFS)
    parser.add_argument("--output-dir", type=pathlib.Path, default=OUT)
    args = parser.parse_args()
    print(json.dumps(generate(args.input_dir, args.reference_dir, args.output_dir), indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("CVR-02 ERROR: " + str(error), file=sys.stderr)
        raise
