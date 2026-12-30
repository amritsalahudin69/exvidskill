import unittest

import numpy as np

from shape_library import (
    Frame2D,
    almond,
    attach,
    bezier,
    camera_point_visibility,
    circle,
    closed_bezier,
    contour_fit,
    crescent,
    deform,
    ellipse,
    fit_contour_curve,
    intersect_polygons,
    offset_shapes,
    project_orthographic,
    project_perspective,
    polygon,
    polyline_distances,
)


class ShapeLibraryTests(unittest.TestCase):
    def test_basic_shapes_and_bezier_are_deterministic(self):
        self.assertEqual(circle((0, 0), 2).shape, (64, 2))
        self.assertEqual(ellipse((1, 2), (3, 4), samples=12).shape, (12, 2))
        self.assertEqual(polygon(((0, 0), (1, 0), (1, 1))).shape, (3, 2))
        curve = bezier(((0, 0), (1, 0), (1, 1), (2, 1)), samples=9)
        np.testing.assert_allclose(curve[0], (0, 0))
        np.testing.assert_allclose(curve[-1], (2, 1))
        np.testing.assert_array_equal(curve, bezier(((0, 0), (1, 0), (1, 1), (2, 1)), samples=9))

    def test_almond_crescent_and_contour_fit(self):
        eye = almond((0, 0), (10, 0), 2, samples_per_side=12)
        self.assertEqual(eye.shape, (22, 2))
        crescent_mask = crescent((32, 32), (18, 12), (15, 10), (6, 0), (64, 64))
        self.assertEqual(crescent_mask.shape, (64, 64))
        self.assertGreater(int(crescent_mask.sum()), 0)
        fit = contour_fit(((0, 0), (10, 0), (10, 10), (0, 10), (0, 0.5)), 0.5)
        self.assertGreaterEqual(len(fit), 3)
        smooth = closed_bezier(fit, samples_per_edge=5)
        self.assertEqual(len(smooth), len(fit) * 5)
        fitted, strategy = fit_contour_curve(
            ((0, 0), (10, 0), (10, 10), (0, 10), (0, 0.5)), 0.5, samples_per_edge=5
        )
        self.assertIn(strategy, (
            "simplified_cubic_within_tolerance",
            "observed_vertex_refinement",
            "observed_contour_polyline_tolerance_fallback",
        ))
        raw = np.asarray(((0, 0), (10, 0), (10, 10), (0, 10), (0, 0.5)), dtype=float)
        self.assertLessEqual(float(polyline_distances(raw, fitted).max()), 0.5)
        self.assertLessEqual(float(polyline_distances(fitted, raw).max()), 0.5)

    def test_local_frame_round_trip(self):
        frame = Frame2D.from_eye_line((10, 20), (30, 21))
        points = np.asarray(((10, 20), (30, 21), (15, 40)), dtype=np.float64)
        np.testing.assert_allclose(frame.from_local(frame.to_local(points)), points, atol=1e-10)

    def test_deformation_attachment_and_polygon_intersection(self):
        original = np.asarray(((0, 0), (2, 0), (2, 2)), dtype=np.float64)
        moved = attach(original, (0, 0), (5, 6), rotation_radians=0)
        np.testing.assert_allclose(moved, original + (5, 6))
        scaled = deform(original, ((2, 0), (0, 1)), center=(0, 0))
        np.testing.assert_allclose(scaled[:, 0], original[:, 0] * 2)
        overlap = intersect_polygons(
            ((1, 1), (8, 1), (8, 8), (1, 8)),
            ((5, 5), (10, 5), (10, 10), (5, 10)),
            (12, 12),
        )
        self.assertEqual(len(overlap), 1)
        self.assertAlmostEqual(cv2_area(overlap[0]), 9.0, delta=3.0)

    def test_parameter_offset_changes_only_named_shapes(self):
        shapes = {
            "eye": np.asarray(((0, 0), (1, 0), (1, 1))),
            "face": np.asarray(((4, 4), (5, 4), (5, 5))),
        }
        updated = offset_shapes(shapes, ("eye",), (0, 2))
        np.testing.assert_allclose(updated["eye"], shapes["eye"] + (0, 2))
        np.testing.assert_array_equal(updated["face"], shapes["face"])
        np.testing.assert_array_equal(shapes["eye"], ((0, 0), (1, 0), (1, 1)))

    def test_camera_projection_and_depth_hypothesis(self):
        point = (0.25, 0.5, 0.0)
        center = (512, 1510)
        ortho = project_orthographic(point, center, 1470)
        perspective = project_perspective(point, center, 4116, 2.8)
        np.testing.assert_allclose(perspective, ortho, atol=1e-10)
        rotated = project_orthographic((1, 0, 0), center, 10, pose_degrees=(0, 0, 90))
        np.testing.assert_allclose(rotated, (512, 1500), atol=1e-10)
        nearer = project_perspective((0.25, 0.5, 0.1), center, 4116, 2.8)
        self.assertGreater(nearer[0] - center[0], ortho[0] - center[0])
        self.assertEqual(camera_point_visibility((0.25, 0.5, 0), 2.8), "IN_FRONT_OF_CAMERA_PLANE")
        self.assertEqual(camera_point_visibility((0, 0, 3), 2.8), "ON_OR_BEHIND_CAMERA_PLANE")
        with self.assertRaises(ValueError):
            project_perspective((0, 0, 3), center, 100, 2.8)


def cv2_area(points):
    import cv2

    return float(cv2.contourArea(np.asarray(points, dtype=np.float32)))


if __name__ == "__main__":
    unittest.main()
