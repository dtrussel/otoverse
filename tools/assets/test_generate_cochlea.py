"""Tests for the cochlea asset generator. Run: npm run assets:test"""

import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_cochlea as gen  # noqa: E402
from glb import read_accessor, read_glb  # noqa: E402

EXPECTED = {
    "scala-tympani",
    "scala-vestibuli",
    "scala-media",
    "basilar-membrane",
    "osseous-spiral-lamina",
    "modiolus",
    "helicotrema",
    "round-window",
    "otic-capsule",
    "spiral-ligament",
    "stria-vascularis",
    "spiral-limbus",
    "spiral-ganglion",
    "cochlear-nerve",
}


class BuildFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.glb_path, cls.manifest_path = root / "c.glb", root / "m.json"
        cls.manifest = gen.build(cls.glb_path, cls.manifest_path)
        cls.doc, cls.bin = read_glb(cls.glb_path.read_bytes())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def mesh(self, name):
        node = next(n for n in self.doc["nodes"] if n["name"] == name)
        prim = self.doc["meshes"][node["mesh"]]["primitives"][0]
        pos = read_accessor(self.doc, self.bin, prim["attributes"]["POSITION"]).astype(float)
        return pos, read_accessor(self.doc, self.bin, prim["indices"]).reshape(-1, 3)


def model_spiral() -> "gen.Spiral":
    theta_max = math.radians(gen.p("angular_length"))
    return gen.Spiral.fit(gen.p("basal_turn_diameter"), theta_max, gen.p("apex_lateral_radius"))


class SpiralModelTest(unittest.TestCase):
    def test_fit_reproduces_basal_turn_diameter_and_apex_radius(self):
        theta_max = math.radians(929)
        s = gen.Spiral.fit(9.23, theta_max, 1.0)
        self.assertAlmostEqual(s.lateral_radius(0) + s.lateral_radius(math.pi), 9.23, places=6)
        self.assertAlmostEqual(float(s.lateral_radius(theta_max)), 1.0, places=6)

    def test_canal_never_crosses_modiolar_axis(self):
        s = gen.Spiral.fit(9.23, math.radians(929), 1.0)
        ts = np.linspace(0, s.theta_max, 500)
        self.assertTrue(np.all(s.center_radius(ts) - s.half_width(ts) > 0))

    def test_modiolus_keeps_its_clearance_from_the_canal(self):
        # Room for the otic capsule's two cavities, each grown by the capsule clearance, between.
        s = model_spiral()
        modiolus = gen.Modiolus(s, s.theta_max - math.radians(gen.p("helicotrema_extent")))
        a = np.linspace(0, 2 * math.pi, 120)
        for t in np.radians(np.arange(0, gen.p("angular_length"), 1.0)):
            r = s.center_radius(t) + s.half_width(t) * np.cos(a)
            z = s.center_z(t) + s.half_height(t) * np.sin(a)
            reach = np.array([modiolus.radius_at(t, zi) for zi in z])
            self.assertTrue(np.all(r - reach >= gen.p("modiolus_clearance") - 1e-3), math.degrees(t))
        self.assertGreater(gen.p("modiolus_clearance"), 2 * gen.p("capsule_clearance"))

    def test_modiolus_reaches_the_inner_wall_of_every_turn(self):
        # The bony core carries the lamina: at the partition it stops just short of the canal.
        s = model_spiral()
        modiolus = gen.Modiolus(s, s.theta_max - math.radians(gen.p("helicotrema_extent")))
        for deg in (10, 200, 400, 600, 800):
            t = math.radians(deg)
            inner = float(s.center_radius(t) - s.half_width(t))
            reach = modiolus.radius_at(t, float(s.center_z(t)))
            self.assertLess(inner - reach, gen.p("modiolus_clearance") + 0.05, deg)

    def test_every_parameter_declares_provenance(self):
        for name, param in gen.PARAMETERS.items():
            self.assertIn(param.status, {"sourced", "qualitative", "illustrative"}, name)
            self.assertTrue(param.note, name)

    def test_frame_conversion_is_a_proper_rotation(self):
        m = gen.ocf_to_gltf(np.eye(3))
        self.assertAlmostEqual(float(np.linalg.det(m)), 1.0)
        # modiolar axis (+z) becomes glTF up (+y)
        np.testing.assert_allclose(gen.ocf_to_gltf(np.array([0, 0, 1.0]))[0], [0, 1, 0])


class GlbOutputTest(BuildFixture):
    def test_glb_contains_one_named_mesh_per_structure(self):
        self.assertEqual({n["name"] for n in self.doc["nodes"]}, EXPECTED)
        self.assertEqual({s["id"] for s in self.manifest["structures"]}, EXPECTED)

    def test_accessors_are_consistent(self):
        for mesh in self.doc["meshes"]:
            prim = mesh["primitives"][0]
            pos = read_accessor(self.doc, self.bin, prim["attributes"]["POSITION"])
            nrm = read_accessor(self.doc, self.bin, prim["attributes"]["NORMAL"])
            uv = read_accessor(self.doc, self.bin, prim["attributes"]["TEXCOORD_0"])
            idx = read_accessor(self.doc, self.bin, prim["indices"])
            self.assertEqual(len(pos), len(nrm), mesh["name"])
            self.assertEqual(len(pos), len(uv), mesh["name"])
            self.assertEqual(len(idx) % 3, 0)
            self.assertLess(int(idx.max()), len(pos))
            self.assertTrue(np.all(np.isfinite(pos)))
            np.testing.assert_allclose(np.linalg.norm(nrm, axis=1), 1.0, atol=1e-3)
            self.assertGreaterEqual(float(uv.min()), -1e-6)
            self.assertLessEqual(float(uv.max()), 1 + 1e-6)

    def test_closed_tubes_have_positive_volume(self):
        # Outward winding gives a positive signed volume for closed surfaces.
        for mesh in self.doc["meshes"]:
            prim = mesh["primitives"][0]
            pos = read_accessor(self.doc, self.bin, prim["attributes"]["POSITION"]).astype(float)
            tri = read_accessor(self.doc, self.bin, prim["indices"]).reshape(-1, 3)
            vol = np.einsum("ij,ij->i", pos[tri[:, 0]], np.cross(pos[tri[:, 1]], pos[tri[:, 2]])).sum() / 6
            self.assertGreater(vol, 0, mesh["name"])

    def test_meshes_are_closed_and_consistently_wound(self):
        # Section caps and cut-face picking count crossings, which needs watertight surfaces:
        # every directed edge appears once, and its reverse once (in the neighbouring triangle).
        # Vertices are split at crisp edges, so edges are compared by position, not index.
        for mesh in self.doc["meshes"]:
            prim = mesh["primitives"][0]
            pos = read_accessor(self.doc, self.bin, prim["attributes"]["POSITION"])
            tri = read_accessor(self.doc, self.bin, prim["indices"]).reshape(-1, 3)
            _, weld = np.unique(np.round(pos, 4), axis=0, return_inverse=True)
            t = weld.reshape(-1)[tri]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            edges = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
            directed = {tuple(e) for e in edges.tolist()}
            self.assertEqual(len(directed), len(edges), f"{mesh['name']}: repeated directed edge")
            open_edges = [e for e in directed if (e[1], e[0]) not in directed]
            self.assertEqual(open_edges, [], mesh["name"])

    def test_overall_dimensions_are_anatomically_plausible(self):
        d = self.manifest["derived"]
        self.assertAlmostEqual(d["basalTurnDiameterModel_mm"], 9.23, places=2)
        self.assertTrue(3.0 < d["modelHeight_mm"] < 6.0)
        self.assertTrue(25 < d["basilarMembraneLength_mm"] < 45)

    def test_anchors_lie_near_their_structure(self):
        for s in self.manifest["structures"]:
            lo, hi = np.array(s["bounds"]["min"]), np.array(s["bounds"]["max"])
            a = np.array(s["anchor"])
            self.assertTrue(np.all(a >= lo - 0.5) and np.all(a <= hi + 0.5), s["id"])

    def signed_distance(self, point):
        plane = self.manifest["section"]
        return float(np.dot(plane["normal"], point) + plane["constant"])

    def test_section_plane_contains_the_modiolar_axis(self):
        plane = self.manifest["section"]
        self.assertAlmostEqual(float(np.linalg.norm(plane["normal"])), 1.0, places=5)
        self.assertAlmostEqual(plane["normal"][1], 0.0)
        self.assertEqual(plane["constant"], 0.0)

    def test_section_keeps_the_round_window_and_the_helicotrema(self):
        for s in self.manifest["structures"]:
            if s["id"] in ("round-window", "helicotrema"):
                self.assertGreater(self.signed_distance(s["anchor"]), 0.0, s["id"])

    def test_section_anchors_lie_on_the_kept_side_of_the_section_plane(self):
        for s in self.manifest["structures"]:
            a = np.array(s["sectionAnchor"])
            self.assertGreaterEqual(self.signed_distance(a), -1e-3, s["id"])
            lo, hi = np.array(s["bounds"]["min"]), np.array(s["bounds"]["max"])
            self.assertTrue(np.all(a >= lo - 0.5) and np.all(a <= hi + 0.5), s["id"])

    def test_canal_structures_are_labelled_on_the_cut_face(self):
        for s in self.manifest["structures"]:
            if s["id"] in gen.SECTIONED:
                self.assertAlmostEqual(self.signed_distance(s["sectionAnchor"]), 0.0, places=3, msg=s["id"])

    def test_output_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            again = gen.build(Path(tmp) / "c.glb", Path(tmp) / "m.json")
        self.assertEqual(again["asset"]["sha256"], self.manifest["asset"]["sha256"])


def crossings(points: np.ndarray, pos: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """How many times a ray from each point crosses the surface (Moller-Trumbore)."""
    d = np.array([1.0, 0.0123, 0.0071])  # skewed off the mesh's grid to avoid edge hits
    d /= np.linalg.norm(d)
    v0, e1, e2 = pos[tri[:, 0]], pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]
    pvec = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, pvec)
    ok = np.abs(det) > 1e-12
    v0, e1, e2, pvec, inv = v0[ok], e1[ok], e2[ok], pvec[ok], 1.0 / det[ok]
    counts = np.zeros(len(points), dtype=int)
    for k in range(0, len(points), 64):
        o = points[k : k + 64, None, :] - v0[None]
        u = np.einsum("pij,ij->pi", o, pvec) * inv
        q = np.cross(o, e1[None])
        v = np.einsum("j,pij->pi", d, q) * inv
        t = np.einsum("pij,ij->pi", q, e2) * inv
        counts[k : k + 64] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)).sum(axis=1)
    return counts


class OticCapsuleTest(BuildFixture):
    def test_capsule_encloses_and_clears_every_other_structure(self):
        # A point in a cavity of the bone crosses its surface an even, non-zero number of times:
        # inside the outer surface (enclosed) but not in the bone itself (clear).
        capsule = self.mesh("otic-capsule")
        bottom = float(capsule[0][:, 1].min())
        for name in EXPECTED - {"otic-capsule"}:
            pos, _ = self.mesh(name)
            pos = pos[pos[:, 1] > bottom]  # the cochlear nerve leaves through the base
            sample = pos[:: max(1, len(pos) // 400)]
            n = crossings(sample, *capsule)
            self.assertTrue(np.all(n % 2 == 0), f"{name}: {int((n % 2).sum())} points inside the bone")
            self.assertTrue(np.all(n > 0), f"{name}: {int((n == 0).sum())} points outside the capsule")

    def test_bone_lies_between_the_canal_and_the_outer_surface(self):
        # Sanity check of the test above: points in the bone lateral to each turn count as inside.
        s = model_spiral()
        mid = 0.5 * (gen.p("capsule_wall") + gen.p("capsule_clearance"))

        def lateral(t):
            centre, a_out, _ = gen._lateral_wall(s, t)
            return s.point(t, centre + a_out + mid, 0.0)

        pts = gen.ocf_to_gltf(np.array([lateral(math.radians(a)) for a in (90, 450, 800)]))
        np.testing.assert_array_equal(crossings(pts, *self.mesh("otic-capsule")) % 2, 1)

    def test_model_height_leaves_out_what_lies_outside_the_canal(self):
        # The capsule is context around the canal; the reported height is the canal's own.
        others = [s for s in self.manifest["structures"] if s["id"] not in gen.OUTSIDE_CANAL]
        top = max(s["bounds"]["max"][1] for s in others)
        bottom = min(s["bounds"]["min"][1] for s in others)
        self.assertAlmostEqual(self.manifest["derived"]["modelHeight_mm"], top - bottom, places=2)


class SoftTissueTest(BuildFixture):
    """The lateral wall and the limbus sit between the fluid spaces and the bone."""

    NEIGHBOURS = {
        "spiral-ligament": ["scala-tympani", "scala-vestibuli", "scala-media", "basilar-membrane", "helicotrema", "stria-vascularis"],
        "stria-vascularis": ["scala-media", "scala-vestibuli", "scala-tympani", "basilar-membrane"],
        "spiral-limbus": ["scala-vestibuli", "scala-media", "osseous-spiral-lamina", "basilar-membrane"],
    }

    def assert_apart(self, a, b):
        # No sampled vertex of one lies inside the other (an odd crossing count), both ways.
        for x, y in ((a, b), (b, a)):
            pos, _ = self.mesh(x)
            n = crossings(pos[:: max(1, len(pos) // 250)], *self.mesh(y))
            self.assertEqual(int((n % 2).sum()), 0, f"{x} inside {y}")

    def test_new_structures_do_not_intersect_their_neighbours(self):
        for name, neighbours in self.NEIGHBOURS.items():
            for other in neighbours:
                with self.subTest(name=name, other=other):
                    self.assert_apart(name, other)

    def test_strial_area_falls_in_the_measured_human_range(self):
        # Kurata et al. 2016 (6535-9105 um2) and Pillutla et al. 2019 bracket about 0.005-0.02 mm2.
        s = model_spiral()
        for deg in (10, 360, 720, 880):
            ring = np.array([pt for seg in gen.profile_stria(s, math.radians(deg)) for pt in seg])
            area = 0.5 * abs(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))
            self.assertTrue(0.005 <= area <= 0.02, f"{deg} deg: {area:.4f} mm2")

    def test_spiral_ligament_is_thickest_at_the_partition(self):
        s = model_spiral()
        for deg in (10, 450, 880):
            inner, _, outer, _ = gen.profile_spiral_ligament(s, math.radians(deg))
            thickness = np.linalg.norm(np.array(outer[::-1]) - np.array(inner), axis=1)
            middle = gen.LIGAMENT_SAMPLES // 2
            self.assertIn(int(np.argmax(thickness)), (middle - 1, middle))
            self.assertGreaterEqual(float(thickness.min()), gen.p("min_drawn_thickness"))

    def test_section_labels_lie_inside_their_own_cut_face(self):
        for name in ("otic-capsule", *self.NEIGHBOURS):
            anchor = next(s["sectionAnchor"] for s in self.manifest["structures"] if s["id"] == name)
            self.assertEqual(int(crossings(np.array([anchor]), *self.mesh(name))[0]) % 2, 1, name)


class NeuralTest(BuildFixture):
    """The spiral ganglion and the cochlear nerve run inside the bony core."""

    SCALAE = ("scala-tympani", "scala-vestibuli", "scala-media", "helicotrema")

    def sample(self, name, step=300):
        pos, _ = self.mesh(name)
        return pos[:: max(1, len(pos) // step)]

    def assert_housed_in_modiolus(self, pts, name):
        # In a cavity of the bone: inside its outer surface, not in the bone itself.
        n = crossings(pts, *self.mesh("modiolus"))
        self.assertTrue(np.all(n % 2 == 0), f"{name}: {int((n % 2).sum())} points inside the bone")
        self.assertTrue(np.all(n > 0), f"{name}: {int((n == 0).sum())} points outside the modiolus")

    def test_ganglion_lies_inside_the_modiolus(self):
        self.assert_housed_in_modiolus(self.sample("spiral-ganglion"), "spiral-ganglion")

    def test_ganglion_lies_outside_the_scalae(self):
        pts = self.sample("spiral-ganglion")
        for scala in self.SCALAE:
            n = crossings(pts, *self.mesh(scala))
            self.assertEqual(int((n % 2).sum()), 0, scala)

    def test_ganglion_spans_its_angular_extent(self):
        pos, _ = self.mesh("spiral-ganglion")
        ocf = np.column_stack([pos[:, 0], -pos[:, 2], pos[:, 1]])
        start, end = (math.radians(d) for d in gen.GANGLION_DEG)
        # The turn a point belongs to: of the angles at its azimuth, the one nearest in height.
        s = model_spiral()
        az = np.mod(np.arctan2(ocf[:, 1], ocf[:, 0]), 2 * math.pi)
        candidates = az[:, None] + 2 * math.pi * np.arange(0, 4)[None, :]
        nearest = np.argmin(np.abs(s.center_z(candidates) - ocf[:, 2:3]), axis=1)
        turns = candidates[np.arange(len(az)), nearest]
        self.assertAlmostEqual(float(turns.min()), start, delta=math.radians(3))
        self.assertAlmostEqual(float(turns.max()), end, delta=math.radians(3))

    def test_nerve_runs_inside_the_modiolus_then_leaves_below_the_capsule(self):
        pos, _ = self.mesh("cochlear-nerve")
        capsule = self.mesh("otic-capsule")
        bottom = float(capsule[0][:, 1].min())
        inside, below = pos[pos[:, 1] > bottom], pos[pos[:, 1] < bottom]
        self.assertGreater(len(inside), 0)
        self.assertGreater(len(below), 0)
        self.assert_housed_in_modiolus(inside[:: max(1, len(inside) // 300)], "cochlear-nerve")
        self.assertLessEqual(float(below[:, 1].max()), bottom - gen.p("capsule_clearance") + 1e-4)

    def test_nerve_and_ganglion_do_not_touch(self):
        for x, y in (("spiral-ganglion", "cochlear-nerve"), ("cochlear-nerve", "spiral-ganglion")):
            n = crossings(self.sample(x), *self.mesh(y))
            self.assertEqual(int((n % 2).sum()), 0, f"{x} inside {y}")

    def test_section_labels_lie_inside_their_own_cut_face(self):
        for name in ("spiral-ganglion", "cochlear-nerve", "modiolus"):
            anchor = next(s["sectionAnchor"] for s in self.manifest["structures"] if s["id"] == name)
            self.assertEqual(int(crossings(np.array([anchor]), *self.mesh(name))[0]) % 2, 1, name)


class CpuIndependenceTest(unittest.TestCase):
    """numpy picks SIMD kernels per CPU (e.g. AVX-512 vs AVX2) whose trig results differ in
    the last bit. CI runners vary, so the asset must not depend on them."""

    SCRIPT = (
        "import sys, tempfile, pathlib; sys.path.insert(0, sys.argv[1]);"
        "import generate_cochlea as g; d = pathlib.Path(tempfile.mkdtemp());"
        "print(g.build(d / 'c.glb', d / 'm.json')['asset']['sha256'])"
    )

    def _hash(self, disabled: str) -> str | None:
        import os
        import subprocess

        env = {**os.environ, "NPY_DISABLE_CPU_FEATURES": disabled}
        tools = str(Path(__file__).resolve().parent)
        run = subprocess.run(
            [sys.executable, "-I", "-c", self.SCRIPT, tools], env=env, capture_output=True, text=True
        )
        return run.stdout.strip().splitlines()[-1] if run.returncode == 0 and run.stdout.strip() else None

    def test_asset_does_not_depend_on_cpu_simd_features(self):
        baseline = self._hash("")
        without_avx512 = self._hash("X86_V4 AVX512_ICL AVX512_SPR")
        if without_avx512 is None:
            self.skipTest("this numpy/CPU cannot disable AVX-512 dispatch")
        self.assertEqual(baseline, without_avx512)


class CommittedAssetTest(unittest.TestCase):
    def test_committed_asset_matches_generator(self):
        root = Path(__file__).resolve().parents[2]
        committed = root / "public/models/cochlea.glb"
        with tempfile.TemporaryDirectory() as tmp:
            fresh = gen.build(Path(tmp) / "c.glb", Path(tmp) / "m.json")
        import hashlib

        self.assertEqual(
            hashlib.sha256(committed.read_bytes()).hexdigest(),
            fresh["asset"]["sha256"],
            "public/models/cochlea.glb is stale: run `npm run assets`",
        )


if __name__ == "__main__":
    unittest.main()
