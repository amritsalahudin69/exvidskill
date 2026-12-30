import pathlib
import sys
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import surface_core as core


class SurfaceCoreTests(unittest.TestCase):
    def test_sdf_signs_and_smooth_union(self):
        sdf = lambda x, y, z: core.ellipsoid_sdf(x, y, z, (0, 0, 0), (1, 1, 1))
        self.assertLess(float(sdf(np.asarray(0.), np.asarray(0.), np.asarray(0.))), 0)
        self.assertGreater(float(sdf(np.asarray(2.), np.asarray(0.), np.asarray(0.))), 0)
        self.assertLess(float(core.smooth_min(np.asarray(-.2), np.asarray(-.2), .1)), -.2)

    def test_marching_tetra_sphere_has_outward_closed_surface(self):
        component = {
            "id": "fixture",
            "material": "skin",
            "provenance": "test fixture",
        }
        sdf = lambda x, y, z: core.ellipsoid_sdf(x, y, z, (0, 0, 0), (.35, .3, .25))
        mesh = core.extract_isosurface(component, sdf, (-.5, -.5, -.5, .5, .5, .5), .055)
        self.assertIsNotNone(mesh)
        self.assertGreater(core.signed_volume(mesh), 0)
        self.assertEqual(core.topology(mesh), 0)
        self.assertTrue(all(core.signed_volume(mesh) > 0 for _ in range(1)))
        for point, normal in zip(mesh.vertices[::max(1, len(mesh.vertices)//12)], mesh.normals[::max(1, len(mesh.normals)//12)]):
            radial = np.asarray(point) / np.asarray((.35**2, .3**2, .25**2))
            self.assertGreater(float(np.dot(radial, normal)), 0)

    def test_profile_sections_produce_finite_inside_outside_values(self):
        volume = core.read_json(ROOT / "development" / "cvr01" / "results" / "volumetric_profile.json")
        sdf = core.profile_sdf(
            np.asarray([0., .4]),
            np.asarray([.67, .67]),
            np.asarray([0., 0.]),
            volume["profiles"]["torso"],
        )
        self.assertTrue(np.isfinite(sdf).all())
        self.assertLess(float(sdf[0]), 0)
        self.assertGreater(float(sdf[1]), 0)

    def test_surface_sampling_is_deterministic(self):
        component = {"id":"deterministic","material":"skin","provenance":"fixture"}
        sdf = lambda x,y,z: core.ellipsoid_sdf(x,y,z,(0,0,0),(.2,.3,.15))
        first = core.extract_isosurface(component,sdf,(-.3,-.4,-.25,.3,.4,.25),.07)
        second = core.extract_isosurface(component,sdf,(-.3,-.4,-.25,.3,.4,.25),.07)
        self.assertEqual(first.vertices,second.vertices)
        self.assertEqual(first.faces,second.faces)


if __name__ == "__main__":
    unittest.main()
