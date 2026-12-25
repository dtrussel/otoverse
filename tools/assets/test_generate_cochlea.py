"""Tests for the cochlea asset generator. Run: npm run assets:test"""

import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cochlea.assemble  # noqa: E402
import cochlea.canal  # noqa: E402
import cochlea.capsule  # noqa: E402
import cochlea.core  # noqa: E402
import cochlea.meshing  # noqa: E402
import cochlea.organ  # noqa: E402
import cochlea.params  # noqa: E402
import cochlea.spiral  # noqa: E402
import generate_cochlea as gen  # noqa: E402
from cochlea.params import p  # noqa: E402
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
    "organ-of-corti",
    "tectorial-membrane",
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


def model_spiral() -> "cochlea.spiral.Spiral":
    return cochlea.spiral.Spiral.from_parameters()


class SpiralModelTest(unittest.TestCase):
    def test_canal_never_crosses_modiolar_axis(self):
        s = model_spiral()
        ts = np.linspace(0, s.theta_max, 500)
        self.assertTrue(np.all(s.center_radius(ts) - s.half_width(ts) > 0))

    def test_modiolus_keeps_its_clearance_from_the_canal(self):
        # Room for the otic capsule's two cavities, each grown by the capsule clearance, between.
        s = model_spiral()
        modiolus = cochlea.core.Modiolus(s)
        for t in np.radians(np.arange(0, p("angular_length"), 1.0)):
            uv = np.array(cochlea.canal.canal_outline(s, t, samples=60))
            r, z = s.center_radius(t) + uv[:, 0], s.center_z(t) + uv[:, 1]
            reach = np.array([modiolus.radius_at(t, zi) for zi in z])
            self.assertTrue(np.all(r - reach >= p("modiolus_clearance") - 1e-3), math.degrees(t))
        self.assertGreater(p("modiolus_clearance"), 2 * p("capsule_clearance"))

    def test_modiolus_reaches_the_inner_wall_of_every_turn(self):
        # The bony core carries the lamina: at the partition it stops just short of the canal.
        s = model_spiral()
        modiolus = cochlea.core.Modiolus(s)
        for deg in (10, 200, 400, 600, 800):
            t = math.radians(deg)
            inner = float(s.center_radius(t) - s.half_width(t))
            reach = modiolus.radius_at(t, float(s.center_z(t)))
            self.assertLess(inner - reach, p("modiolus_clearance") + 0.05, deg)

    def test_every_parameter_declares_provenance(self):
        for name, param in cochlea.params.PARAMETERS.items():
            self.assertIn(param.status, {"sourced", "qualitative", "illustrative"}, name)
            self.assertTrue(param.note, name)

    def test_every_keyframed_parameter_declares_provenance(self):
        for name, frames in cochlea.params.KEYFRAMES.items():
            self.assertIn(frames.status, {"sourced", "qualitative", "illustrative"}, name)
            self.assertTrue(frames.note, name)
            self.assertEqual(len(frames.values), len(cochlea.params.KEYFRAME_DEG), name)

    def test_frame_conversion_is_a_proper_rotation(self):
        m = cochlea.assemble.ocf_to_gltf(np.eye(3))
        self.assertAlmostEqual(float(np.linalg.det(m)), 1.0)
        # modiolar axis (+z) becomes glTF up (+y)
        np.testing.assert_allclose(cochlea.assemble.ocf_to_gltf(np.array([0, 0, 1.0]))[0], [0, 1, 0])


def polygon_area(profile) -> float:
    ring = np.array([pt for seg in profile for pt in seg])
    return 0.5 * abs(float(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1])))


# Agrawal et al. 2026 (100 human bones, SR-PCI), Table 7: per-angle mean and SD of the sectional
# area (mm2) of the scala tympani and of the scala vestibuli and media together.
AGRAWAL_ST = {180: (1.35, 0.23), 360: (1.01, 0.14), 540: (0.73, 0.13), 720: (0.68, 0.14)}
AGRAWAL_SVM = {180: (1.19, 0.22), 360: (1.24, 0.25), 540: (1.07, 0.21), 720: (0.88, 0.17)}


class ScalaCrossSectionTest(unittest.TestCase):
    """The scalae's outlines follow measured human sections along the spiral."""

    def test_scala_tympani_area_lies_within_one_sd_of_the_measured_mean(self):
        s = model_spiral()
        for deg, (mean, sd) in AGRAWAL_ST.items():
            area = polygon_area(cochlea.canal.profile_scala_tympani(s, math.radians(deg)))
            self.assertLessEqual(abs(area - mean), sd, f"{deg} deg: {area:.3f} mm2")

    def test_scala_vestibuli_and_media_area_lies_within_one_sd_of_the_measured_mean(self):
        s = model_spiral()
        for deg, (mean, sd) in AGRAWAL_SVM.items():
            t = math.radians(deg)
            area = polygon_area(cochlea.canal.profile_scala_vestibuli(s, t)) + polygon_area(cochlea.organ.profile_scala_media(s, t))
            self.assertLessEqual(abs(area - mean), sd, f"{deg} deg: {area:.3f} mm2")

    def test_upper_scalae_outgrow_the_scala_tympani_beyond_the_first_turn(self):
        # Agrawal et al. 2026: ST larger at 180 deg, SV + SM larger from 360 deg on.
        s = model_spiral()
        for deg in (180, 360, 540, 720):
            t = math.radians(deg)
            st = polygon_area(cochlea.canal.profile_scala_tympani(s, t))
            svm = polygon_area(cochlea.canal.profile_scala_vestibuli(s, t)) + polygon_area(cochlea.organ.profile_scala_media(s, t))
            self.assertEqual(svm > st, deg >= 360, f"{deg} deg: ST {st:.3f}, SV + SM {svm:.3f}")

    def test_scala_tympani_becomes_a_wedge_deepest_next_to_the_modiolus(self):
        # Avci et al. 2014: lateral/modiolar depth 0.2 mm from the walls ~1 at the base, ~0.5
        # by the end of the second turn.
        s = model_spiral()

        def depth(t, u):
            floor = np.array(cochlea.canal.profile_scala_tympani(s, t)[0])
            return -float(np.interp(u, floor[:, 0], floor[:, 1]))

        for deg, lo, hi in ((180, 0.9, 1.1), (720, 0.4, 0.7)):
            t = math.radians(deg)
            w = float(s.half_width(t))
            ratio = depth(t, w - 0.2) / depth(t, -w + 0.2)
            self.assertTrue(lo <= ratio <= hi, f"{deg} deg: {ratio:.2f}")

    def test_basilar_membrane_widens_from_base_to_apex(self):
        # Liu et al. 2015: 0.13-0.14 mm at the base to 0.42 mm at the apex.
        s = model_spiral()

        def width(deg):
            (a, b), *_ = cochlea.canal.profile_basilar_membrane(s, math.radians(deg))
            return b[0] - a[0]

        self.assertTrue(0.1 <= width(10) <= 0.2, width(10))
        self.assertGreater(width(720), 2 * width(10))

    def test_turns_stacked_in_a_section_keep_bone_between_them(self):
        # Each turn's bony canal (canal and spiral ligament) stays clear of the turn above it by
        # more than the capsule's two cavity clearances.
        s = model_spiral()

        def outline(t):
            uv = np.array(cochlea.canal.bony_canal_outline(s, t, 0.0))
            return np.column_stack([s.center_radius(t) + uv[:, 0], s.center_z(t) + uv[:, 1]])

        def gap(a, b):
            ends = np.roll(b, -1, axis=0)
            e = ends - b
            best = math.inf
            for q in a:
                k = np.clip(((q - b) * e).sum(1) / (e * e).sum(1), 0, 1)
                best = min(best, float(np.linalg.norm(q - b - e * k[:, None], axis=1).min()))
            return best

        for deg in range(0, int(p("angular_length")) - 360 + 1, 10):
            t = math.radians(deg)
            low, high = outline(t), outline(t + 2 * math.pi)
            self.assertGreater(min(gap(low, high), gap(high, low)), 2 * p("capsule_clearance") + 0.05, deg)

    def test_canal_height_stays_within_the_measured_cochlear_height(self):
        # Agrawal et al. 2026: bony height 4.12 +/- 0.26 mm (3.52-4.62), bone included.
        s = model_spiral()
        ts = np.radians(np.arange(0.0, p("angular_length") + 1, 5.0))
        z = np.concatenate([s.center_z(t) + np.array(cochlea.canal.canal_outline(s, t))[:, 1] for t in ts])
        self.assertTrue(3.52 <= z.max() - z.min() <= 4.62, z.max() - z.min())


# Agrawal et al. 2026 (100 human bones, SR-PCI), per-angle mean, SD and range (mm), from the
# round window's centre (0 deg). Table 5: distance from the lateral wall to the basilar
# membrane's centre line.
AGRAWAL_LW_TO_BM = {180: (0.63, 0.07), 360: (0.48, 0.07), 540: (0.51, 0.10), 720: (0.44, 0.08)}
# Table 2: length of the lateral wall from 0 deg to the angle.
AGRAWAL_LW_PARTIAL = {180: (13.76, 0.73), 360: (22.80, 1.07), 540: (29.43, 1.33), 720: (35.08, 1.59)}

# Table 3: length of the basilar membrane from its basal tip (the hook included) to the angle.
AGRAWAL_BM_PARTIAL = {180: (14.24, 0.72), 360: (21.55, 1.10), 540: (26.69, 1.40), 720: (30.88, 1.72)}
# Table 3: the same as a share of the whole membrane (%): the published range.
AGRAWAL_BM_POSITION_RANGE = {180: (37.01, 45.53), 360: (57.77, 65.50), 540: (71.83, 80.91), 720: (84.81, 92.53)}


def lateral_wall(s, t0: float, t1: float, n: int = 2000) -> np.ndarray:
    ts = np.linspace(t0, t1, n)
    r = s.lateral_radius(ts)
    return np.column_stack([r * np.cos(ts), r * np.sin(ts), s.center_z(ts)])


class MorphometryTest(unittest.TestCase):
    """The spiral's lengths and the basilar membrane's position match measured human cochleae
    (docs/science/research/morphometry-validation.md)."""

    def test_basilar_membrane_lies_at_the_measured_distance_from_the_lateral_wall(self):
        s = model_spiral()
        for deg, (mean, sd) in AGRAWAL_LW_TO_BM.items():
            t = math.radians(deg)
            x, y, _ = cochlea.canal.basilar_membrane_midline(s, np.array([t]))[0]
            distance = float(s.lateral_radius(t)) - math.hypot(x, y)
            self.assertLessEqual(abs(distance - mean), sd, f"{deg} deg: {distance:.3f} mm")

    def test_lateral_wall_partial_lengths_lie_within_one_sd_of_the_measured_means(self):
        s = model_spiral()
        for deg, (mean, sd) in AGRAWAL_LW_PARTIAL.items():
            length = cochlea.canal.polyline_length(lateral_wall(s, 0.0, math.radians(deg)))
            self.assertLessEqual(abs(length - mean), sd, f"{deg} deg: {length:.2f} mm")

    def test_basilar_membrane_partial_lengths_lie_within_one_sd_of_the_measured_means(self):
        s = model_spiral()
        t_hook = cochlea.canal.hook_start(s)
        for deg, (mean, sd) in AGRAWAL_BM_PARTIAL.items():
            mid = cochlea.canal.basilar_membrane_midline(s, np.linspace(t_hook, math.radians(deg), 2000))
            length = cochlea.canal.polyline_length(mid)
            self.assertLessEqual(abs(length - mean), sd, f"{deg} deg: {length:.2f} mm")

    def test_tonotopic_map_follows_the_length_of_the_basilar_membrane(self):
        # The app reads frequencies from uv.x, by relative length along the membrane, hook included
        # (#36). By the canal's centre line instead, 360 deg lay above the measured range.
        s = model_spiral()
        t_end = s.theta_max - math.radians(p("helicotrema_extent"))
        bm = cochlea.assemble.basilar_membrane_geometry(s, t_end)
        ts = np.linspace(cochlea.canal.hook_start(s), t_end, 4000)
        mid = cochlea.canal.basilar_membrane_midline(s, ts)
        length = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
        # Each vertex's own angle: its direction from the axis, on the turn of the nearest point of
        # the middle.
        near = ts[[int(np.argmin(np.linalg.norm(mid - q, axis=1))) for q in bm.positions]]
        turn = np.arctan2(bm.positions[:, 1], bm.positions[:, 0]) - near
        angles = near + (turn + math.pi) % (2 * math.pi) - math.pi
        expected = np.interp(angles, ts, length / length[-1])
        self.assertLess(float(np.abs(bm.uvs[:, 0] - expected).max()), 0.001)
        for deg, (lo, hi) in AGRAWAL_BM_POSITION_RANGE.items():
            at = cochlea.canal.basilar_membrane_midline(s, np.radians([deg]))[0]
            position = 100 * float(bm.uvs[np.argmin(np.linalg.norm(bm.positions - at, axis=1)), 0])
            self.assertTrue(lo <= position <= hi, f"{deg} deg: {position:.2f} %")

    def test_basilar_membrane_relative_positions_lie_in_the_measured_ranges(self):
        # What the tonotopic map uses (#36): the share of the whole membrane, hook included.
        s = model_spiral()
        t_hook = cochlea.canal.hook_start(s)
        t_end = s.theta_max - math.radians(p("helicotrema_extent"))

        def length(t):
            return cochlea.canal.polyline_length(cochlea.canal.basilar_membrane_midline(s, np.linspace(t_hook, t, 2000)))

        whole = length(t_end)
        for deg, (lo, hi) in AGRAWAL_BM_POSITION_RANGE.items():
            position = 100 * length(math.radians(deg)) / whole
            self.assertTrue(lo <= position <= hi, f"{deg} deg: {position:.2f} %")

    def test_drawn_canal_width_at_720_deg_lies_within_two_sd_of_the_measured_mean(self):
        # Agrawal et al. 2026, Table 5: lateral wall to modiolar wall 1.46 +/- 0.16 mm at 720 deg.
        # Measured on the drawn outline, so whatever caps the width counts.
        outline = np.array(cochlea.canal.canal_outline(model_spiral(), math.radians(720)))
        width = float(np.ptp(outline[:, 0]))
        self.assertLessEqual(abs(width - 1.46), 2 * 0.16, width)

    def test_lateral_wall_never_widens_towards_the_apex(self):
        s = model_spiral()
        self.assertTrue(np.all(np.diff(s.lateral_radius(np.linspace(0.0, s.theta_max, 500))) < 0))

    def test_spiral_is_the_least_squares_fit_to_the_measured_lateral_wall(self):
        # Its scale and decay are fitted to Table 2's means, given its limit: a small change of
        # either does not bring the model's partial lengths closer to them.
        def misfit(c, b):
            spiral = cochlea.spiral.Spiral(
                c=c, b=b, limit=p("lateral_wall_spiral_limit"), theta_max=math.radians(p("angular_length"))
            )
            lengths = [cochlea.canal.polyline_length(lateral_wall(spiral, 0.0, math.radians(d))) for d in AGRAWAL_LW_PARTIAL]
            return sum((x - m) ** 2 for x, (m, _) in zip(lengths, AGRAWAL_LW_PARTIAL.values()))

        c, b = p("lateral_wall_spiral_scale"), p("lateral_wall_spiral_decay")
        best = misfit(c, b)
        for dc, db in ((0.01, 0), (-0.01, 0), (0, 0.0002), (0, -0.0002)):
            self.assertGreaterEqual(misfit(c + dc, b + db), best, (dc, db))


class MorphometryBuildTest(BuildFixture):
    """The manifest's derived lengths and height lie in the measured human ranges."""

    def test_basilar_membrane_length_lies_in_the_measured_range(self):
        # Agrawal et al. 2026 (n = 100): 35.04 +/- 2.14 mm (30.08-40.44), hook included.
        length = self.manifest["derived"]["basilarMembraneLength_mm"]
        self.assertTrue(30.08 <= length <= 40.44, length)
        self.assertLessEqual(abs(length - 35.04), 2 * 2.14, length)

    def test_lateral_wall_length_lies_in_the_measured_range(self):
        # Agrawal et al. 2026 (n = 100): 41.58 +/- 2.19 mm (37.20-48.14) to the bony apex; the
        # model's runs to the end of the partition, short of the canal's end.
        length = self.manifest["derived"]["lateralWallLengthToHelicotrema_mm"]
        self.assertTrue(37.20 <= length <= 48.14, length)

    def test_scala_media_volume_lies_in_the_measured_range(self):
        # Cochlear duct volume from 3D reconstruction of celloidin histology: 7.67 +/- 1.66 mm3
        # (3.45-11.53), n = 31 (Morita et al. 2009); 4.48 +/- 0.52 mm3, n = 6 (Kanaris et al.
        # 2026). The two disagree; the model must lie in the larger series' range.
        pos, tri = self.mesh("scala-media")
        volume = float(np.einsum("ij,ij->i", pos[tri[:, 0]], np.cross(pos[tri[:, 1]], pos[tri[:, 2]])).sum() / 6)
        self.assertTrue(3.45 <= volume <= 11.53, volume)

    def test_model_height_lies_in_the_measured_range(self):
        # Agrawal et al. 2026 (n = 100): 4.12 +/- 0.26 mm (3.52-4.62); Avci et al. 2014 (n = 16):
        # 4.4 +/- 0.3 mm (3.9-4.8).
        height = self.manifest["derived"]["modelHeight_mm"]
        self.assertTrue(3.9 <= height <= 4.62, height)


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
            if s["id"] in cochlea.assemble.SECTIONED:
                self.assertAlmostEqual(self.signed_distance(s["sectionAnchor"]), 0.0, places=3, msg=s["id"])

    def test_manifest_lists_the_keyframed_parameters(self):
        frames = self.manifest["keyframes"]
        self.assertEqual(frames["angles_deg"], list(cochlea.params.KEYFRAME_DEG))
        self.assertEqual(set(frames["parameters"]), set(cochlea.params.KEYFRAMES))

    def test_output_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            again = gen.build(Path(tmp) / "c.glb", Path(tmp) / "m.json")
        self.assertEqual(again["asset"]["sha256"], self.manifest["asset"]["sha256"])


class ScalaVolumeTest(BuildFixture):
    def volume(self, name):
        pos, tri = self.mesh(name)
        return float(np.einsum("ij,ij->i", pos[tri[:, 0]], np.cross(pos[tri[:, 1]], pos[tri[:, 2]])).sum() / 6)

    def test_scala_volumes_lie_in_the_measured_human_range(self):
        # Agrawal et al. 2026, 100 bones: ST 33.0 +/- 5.3 mm3 (21.7-45.5), SV + SM 30.7 +/- 4.7
        # mm3 (21.2-43.8).
        st = self.volume("scala-tympani")
        svm = self.volume("scala-vestibuli") + self.volume("scala-media")
        self.assertTrue(21.7 <= st <= 45.5, st)
        self.assertTrue(21.2 <= svm <= 43.8, svm)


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


def distance_to_outline(points: np.ndarray, poly: np.ndarray) -> np.ndarray:
    """Distance from each (r, z) point to a closed polygon's outline."""
    a, e = poly, np.roll(poly, -1, axis=0) - poly
    f = np.clip(((points[:, None] - a[None]) * e[None]).sum(2) / np.maximum((e * e).sum(1), 1e-12)[None], 0, 1)
    return np.linalg.norm(points[:, None] - a[None] - e[None] * f[..., None], axis=2).min(1)


class CapsuleShapeTest(unittest.TestCase):
    """The capsule's outer surface follows the turns like a snail's shell, not a straight hull."""

    def test_outer_surface_hugs_the_turns(self):
        # Everywhere on its side, the outer surface lies within the wall thickness (plus the
        # rounding of the grooves between turns) of a turn or of the modiolus, and never closer
        # than the wall. A hull spanning the turns would stand more than 1.1 mm off them.
        s = model_spiral()
        capsule = cochlea.capsule.Capsule(s, s.theta_max - math.radians(p("helicotrema_extent")))
        modiolus = cochlea.core.Modiolus(s)
        wall = p("capsule_wall")
        for phi_deg in range(0, 360, 30):
            phi = math.radians(phi_deg)
            shapes = []
            t = phi
            while True:
                end = min(t, s.theta_max)
                uv = np.array(cochlea.canal.bony_canal_outline(s, end, 0.0))
                shapes.append(np.column_stack([s.center_radius(end) + uv[:, 0], s.center_z(end) + uv[:, 1]]))
                if t >= s.theta_max:
                    break
                t += 2 * math.pi
            zs = np.linspace(modiolus.z_bot, modiolus.z_top, 300)
            core = [[modiolus.radius_at(phi, z), z] for z in zs]
            shapes.append(np.vstack([[0.0, modiolus.z_bot], core, [0.0, modiolus.z_top]]))
            side = capsule.profile(phi)[1:-1]
            gap = np.min([distance_to_outline(side, shape) for shape in shapes], axis=0)
            self.assertGreaterEqual(float(gap.min()), wall - 0.03, phi_deg)
            self.assertLessEqual(float(gap.max()), wall + 0.5, phi_deg)


class OrganicSurfaceTest(unittest.TestCase):
    """Outer surfaces carry a subtle, smooth irregularity instead of a machine-smooth finish."""

    @classmethod
    def setUpClass(cls):
        s = model_spiral()
        cls.capsule = cochlea.capsule.Capsule(s, s.theta_max - math.radians(p("helicotrema_extent")))

    def test_capsule_shell_departs_from_the_smooth_shell_by_a_few_hundredths_of_a_mm(self):
        # Off the smooth shell both ways, by far less than the wall: the bone stays bone.
        pos = self.capsule.outer().positions
        r, z = np.hypot(pos[:, 0], pos[:, 1]), pos[:, 2]
        side = (r > 0.3) & (z > self.capsule.z_bot + 0.6)
        phi = np.degrees(np.arctan2(pos[:, 1], pos[:, 0])) - p("capsule_basal_cut")
        ring = np.round(np.mod(phi, 360.0) / cochlea.capsule.CAPSULE_OUTER_STEP_DEG) % round(360.0 / cochlea.capsule.CAPSULE_OUTER_STEP_DEG)
        centre = self.capsule.origin

        def off(rz, prof):
            # Signed: outside the smooth shell is farther from the point it is traced towards.
            nearest = prof[np.argmin(np.linalg.norm(prof[None] - rz[:, None], axis=2), axis=1)]
            outside = np.linalg.norm(rz - centre, axis=1) >= np.linalg.norm(nearest - centre, axis=1)
            d = distance_to_outline(rz, prof)
            return np.where(outside, d, -d)

        signed = []
        for k in np.unique(ring[side]):
            here = side & (ring == k)
            rz = np.column_stack([r[here], z[here]])
            phi_k = math.radians(p("capsule_basal_cut") + k * cochlea.capsule.CAPSULE_OUTER_STEP_DEG)
            # At the basal cut the last profile (without the basal turn) meets the first.
            both = np.stack([off(rz, self.capsule.profile(phi_k)), off(rz, self.capsule.profile(phi_k + 2 * math.pi))])
            signed.append(both[np.argmin(np.abs(both), axis=0), np.arange(len(rz))])
        signed = np.concatenate(signed)
        self.assertGreater(float(signed.max()), 0.02)
        self.assertLess(float(signed.min()), -0.02)
        self.assertLess(float(np.abs(signed).max()), 0.2 * p("capsule_wall"))

    def test_capsule_base_stays_flat(self):
        # The nerve leaves just below it: bumps there would push the bone into it.
        pos = self.capsule.outer().positions
        self.assertAlmostEqual(float(pos[:, 2].min()), self.capsule.z_bot, places=9)

    def test_irregularity_is_deterministic(self):
        pts = np.random.default_rng(1).uniform(-5, 5, (50, 3))
        np.testing.assert_array_equal(cochlea.meshing.surface_relief(pts), cochlea.meshing.surface_relief(pts.copy()))
        self.assertLessEqual(float(np.abs(cochlea.meshing.surface_relief(pts)).max()), 1.0)

    def test_nerve_below_shows_its_fascicles_and_stays_within_its_smooth_width(self):
        # Grooves between bundles of fibres, cut inward only, so the nerve never grows into bone.
        g = cochlea.core.nerve_below(-3.0)
        r = np.hypot(g.positions[:, 0], g.positions[:, 1])
        side = r > 0.3
        r0 = 0.5 * p("cochlear_nerve_diameter") * (1 + p("cochlear_nerve_ovality"))
        self.assertLessEqual(float(r[side].max()), r0 + 1e-9)
        # The smooth oval's narrowest radius: the grooves cut below it.
        smooth = 0.5 * p("cochlear_nerve_diameter") * (1 - p("cochlear_nerve_ovality"))
        self.assertLess(float(r[side].min()), smooth - 0.01)


class OticCapsuleTest(BuildFixture):
    def test_capsule_encloses_and_clears_every_other_structure(self):
        # A point in a cavity of the bone crosses its surface an even, non-zero number of times:
        # inside the outer surface (enclosed) but not in the bone itself (clear). The modiolus,
        # which shares its surface with the capsule's cavity, is checked below.
        capsule = self.mesh("otic-capsule")
        bottom = float(capsule[0][:, 1].min())
        for name in EXPECTED - {"otic-capsule", "modiolus"}:
            pos, _ = self.mesh(name)
            pos = pos[pos[:, 1] > bottom]  # the cochlear nerve leaves through the base
            sample = pos[:: max(1, len(pos) // 400)]
            n = crossings(sample, *capsule)
            self.assertTrue(np.all(n % 2 == 0), f"{name}: {int((n % 2).sum())} points inside the bone")
            self.assertTrue(np.all(n > 0), f"{name}: {int((n == 0).sum())} points outside the capsule")

    def test_capsule_meets_the_modiolus_without_a_gap(self):
        # One bone in the section: the capsule's cavity for the modiolus is the modiolus's own
        # outer surface, wound the other way (no gap, no overlap), a closed surface.
        def welded(name):
            pos, tri = self.mesh(name)
            keys = [tuple(k) for k in np.round(pos, 4).tolist()]
            return {tuple(keys[i] for i in t) for t in tri.tolist()}

        def rotations(t):
            return {t, (t[1], t[2], t[0]), (t[2], t[0], t[1])}

        capsule = set().union(*(rotations(t) for t in welded("otic-capsule")))
        shared = [t for t in welded("modiolus") if (t[0], t[2], t[1]) in capsule]
        edges = {e for a, b, c in shared for e in ((a, b), (b, c), (c, a))}
        self.assertGreater(len(shared), 1000)
        self.assertEqual([e for e in edges if (e[1], e[0]) not in edges], [])
        # It is the outer surface: it encloses the cochlear nerve inside the modiolus.
        pos = np.array([v for t in shared for v in t], dtype=float)
        tri = np.arange(len(pos)).reshape(-1, 3)
        nerve, _ = self.mesh("cochlear-nerve")
        inside = nerve[nerve[:, 1] > float(self.mesh("otic-capsule")[0][:, 1].min())]
        self.assertTrue(np.all(crossings(inside[:: max(1, len(inside) // 100)], pos, tri) % 2 == 1))

    def test_bone_lies_between_the_canal_and_the_outer_surface(self):
        # Sanity check of the test above: points in the bone lateral to each turn count as inside.
        s = model_spiral()
        mid = 0.5 * (p("capsule_wall") + p("capsule_clearance"))

        def lateral(t):
            outer = max(u for u, _ in cochlea.canal.bony_canal_outline(s, t, 0.0))
            return s.point(t, outer + mid, 0.0)

        pts = cochlea.assemble.ocf_to_gltf(np.array([lateral(math.radians(a)) for a in (90, 450, 800)]))
        np.testing.assert_array_equal(crossings(pts, *self.mesh("otic-capsule")) % 2, 1)

    def test_bone_fills_the_space_under_the_hooks_partition(self):
        # Basal to the round window the hook has no scala tympani: under its partition there is
        # bone, not a void (#32). Points under the partition, within the canal's floor as it would
        # be there, and clear of the round window's plane by more than the membrane, its gap and
        # the capsule's clearance, lie in the bone.
        s = model_spiral()
        window = cochlea.canal.round_window(s)
        margin = 0.1  # mm beyond the plane: more than gap + membrane + clearance (0.065 mm)
        pts = []
        for t in np.linspace(cochlea.canal.hook_start(s) + math.radians(1.0), 0.0, 16):
            sec = cochlea.canal.section(s, float(t))
            for u in np.linspace(-0.9, 0.9, 9) * sec.w:
                for depth in (0.1, 0.25, 0.4):  # mm below the lamina; its floor is >= 0.49 mm deep
                    pt = s.point(float(t), float(u), -(sec.lamina + depth))
                    if window.normal @ (pt - window.centre) > margin:
                        pts.append(pt)
        self.assertGreater(len(pts), 200)
        n = crossings(cochlea.assemble.ocf_to_gltf(np.array(pts)), *self.mesh("otic-capsule"))
        self.assertEqual(int((n % 2 == 0).sum()), 0, f"{int((n % 2 == 0).sum())} of {len(pts)} points in a void")

    def test_model_height_leaves_out_what_lies_outside_the_canal(self):
        # The capsule is context around the canal; the reported height is the canal's own.
        others = [s for s in self.manifest["structures"] if s["id"] not in cochlea.assemble.OUTSIDE_CANAL]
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
            ring = np.array([pt for seg in cochlea.canal.profile_stria(s, math.radians(deg)) for pt in seg])
            area = 0.5 * abs(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))
            self.assertTrue(0.005 <= area <= 0.02, f"{deg} deg: {area:.4f} mm2")

    def test_spiral_ligament_is_thickest_at_the_partition(self):
        s = model_spiral()
        for deg in (10, 450, 880):
            inner, _, outer, _ = cochlea.canal.profile_spiral_ligament(s, math.radians(deg))
            thickness = np.linalg.norm(np.array(outer[::-1]) - np.array(inner), axis=1)
            middle = cochlea.canal.LIGAMENT_SAMPLES // 2
            self.assertIn(int(np.argmax(thickness)), (middle - 1, middle))
            self.assertGreaterEqual(float(thickness.min()), p("min_drawn_thickness"))

    def test_scala_media_labels_lie_inside_the_scala_media(self):
        # It is narrow at the base: a fixed offset in the canal would miss it.
        s = next(s for s in self.manifest["structures"] if s["id"] == "scala-media")
        n = crossings(np.array([s["anchor"], s["sectionAnchor"]]), *self.mesh("scala-media"))
        np.testing.assert_array_equal(n % 2, 1)

    def test_capsule_section_label_lies_well_inside_the_bone(self):
        # Clicking just beside the label must still hit bone, not the canal or the ligament.
        s = model_spiral()
        anchor = next(x["sectionAnchor"] for x in self.manifest["structures"] if x["id"] == "otic-capsule")
        ocf = np.array([anchor[0], -anchor[2], anchor[1]])
        t = math.radians(cochlea.assemble.CAPSULE_SECTION_LABEL_DEG)
        uv = np.array(cochlea.canal.bony_canal_outline(s, t, 0.0))
        pts = np.column_stack([s.center_radius(t) + uv[:, 0], s.center_z(t) + uv[:, 1]])
        here = np.array([math.hypot(ocf[0], ocf[1]), ocf[2]])
        self.assertGreater(float(np.linalg.norm(pts - here, axis=1).min()), 0.15)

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
        start, end = (math.radians(d) for d in cochlea.core.GANGLION_DEG)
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
        self.assertLessEqual(float(below[:, 1].max()), bottom - p("capsule_clearance") + 1e-4)

    def test_nerve_and_ganglion_do_not_touch(self):
        for x, y in (("spiral-ganglion", "cochlear-nerve"), ("cochlear-nerve", "spiral-ganglion")):
            n = crossings(self.sample(x), *self.mesh(y))
            self.assertEqual(int((n % 2).sum()), 0, f"{x} inside {y}")

    def test_section_labels_lie_inside_their_own_cut_face(self):
        for name in ("spiral-ganglion", "cochlear-nerve", "modiolus"):
            anchor = next(s["sectionAnchor"] for s in self.manifest["structures"] if s["id"] == name)
            self.assertEqual(int(crossings(np.array([anchor]), *self.mesh(name))[0]) % 2, 1, name)


class NerveShapeTest(unittest.TestCase):
    """The cochlear nerve reads as a rounded bundle: no flat ends, no pinched top."""

    def setUp(self):
        self.modiolus = cochlea.core.core(model_spiral())

    @staticmethod
    def flat_area(g) -> float:
        """Area of the faces that lie flat, across the modiolar axis (a flat end's faces)."""
        tri = g.positions[g.indices.reshape(-1, 3)]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        area = 0.5 * np.linalg.norm(n, axis=1)
        flat = np.abs(n[:, 2]) > 0.995 * np.linalg.norm(n, axis=1)
        return float(area[flat].sum())

    def test_nerve_has_no_flat_ends(self):
        # Two flat ends of the 1.2 mm nerve would be over 2 mm2; rounded ends leave only the
        # crowns of their domes, a tenth of that.
        flat_ends = 2 * math.pi * (0.5 * p("cochlear_nerve_diameter")) ** 2
        for name, g in (("trunk", cochlea.core.nerve_geometry(self.modiolus)), ("below", cochlea.core.nerve_below(-3.0))):
            self.assertLess(self.flat_area(g), 0.1 * flat_ends, name)

    def test_trunk_closes_on_the_axis_at_both_ends(self):
        zs, radii = cochlea.core.nerve_profile(self.modiolus)
        np.testing.assert_allclose(radii[0], 0.0)
        np.testing.assert_allclose(radii[-1], 0.0)

    def test_trunk_rounds_off_to_a_dome_at_the_top(self):
        # Above its widest, the trunk narrows steadily and its outline bulges outward (concave
        # radius), like a dome: no pinch into a spike.
        zs, radii = cochlea.core.nerve_profile(self.modiolus)
        mean = radii.mean(axis=1)
        top = int(np.argmax(mean))
        self.assertTrue(np.all(np.diff(mean[top:]) <= 1e-9))
        z = np.linspace(zs[-1] - 0.4, zs[-1], 41)
        r = np.interp(z, zs, mean)
        self.assertLessEqual(float(np.diff(r, 2).max()), 1e-6)
        # Round, not pointed: 0.1 mm below the tip it is still well over half as wide as 0.2 mm below.
        self.assertGreater(float(np.interp(zs[-1] - 0.1, zs, mean)), 0.6 * float(np.interp(zs[-1] - 0.2, zs, mean)))


def inside_polygon(points: np.ndarray, poly: np.ndarray) -> np.ndarray:
    """Even-odd test of (u, v) points against a closed polygon (not repeating its first point)."""
    u, v = points[:, 0:1], points[:, 1:2]
    a, b = poly, np.roll(poly, -1, axis=0)
    straddle = (a[:, 1] > v) != (b[:, 1] > v)
    with np.errstate(divide="ignore", invalid="ignore"):
        at = a[:, 0] + (v - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
    return ((straddle & (u < at)).sum(axis=1) % 2) == 1


def is_simple(poly: np.ndarray) -> bool:
    """No two non-adjacent edges of the closed polygon cross or touch."""
    n = len(poly)
    a, b = poly, np.roll(poly, -1, axis=0)

    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    def on(p, q, r):  # r on the segment pq, given the three are collinear
        return min(p[0], q[0]) <= r[0] <= max(p[0], q[0]) and min(p[1], q[1]) <= r[1] <= max(p[1], q[1])

    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            d1, d2 = orient(a[i], b[i], a[j]), orient(a[i], b[i], b[j])
            d3, d4 = orient(a[j], b[j], a[i]), orient(a[j], b[j], b[i])
            if d1 * d2 < 0 and d3 * d4 < 0:
                return False
            touching = (d1 == 0 and on(a[i], b[i], a[j])) or (d2 == 0 and on(a[i], b[i], b[j]))
            touching |= (d3 == 0 and on(a[j], b[j], a[i])) or (d4 == 0 and on(a[j], b[j], b[i]))
            if touching:
                return False
    return True


def top_at(poly: np.ndarray, u: float) -> float:
    """Highest point of a closed polygon on the vertical line at u."""
    a, b = poly, np.roll(poly, -1, axis=0)
    lo, hi = np.minimum(a[:, 0], b[:, 0]), np.maximum(a[:, 0], b[:, 0])
    k = (lo <= u) & (u <= hi) & (hi > lo)
    f = (u - a[k, 0]) / (b[k, 0] - a[k, 0])
    return float(np.max(a[k, 1] + f * (b[k, 1] - a[k, 1])))


def bottom_at(poly: np.ndarray, u: float) -> float:
    return -top_at(poly * np.array([1.0, -1.0]), u)


ORGAN_DEGS = (10, 180, 360, 545, 720, 880)


class OrganOfCortiShapeTest(unittest.TestCase):
    """The organ of Corti and the tectorial membrane in the canal's section frame."""

    def setUp(self):
        self.s = model_spiral()

    def organ(self, deg):
        return cochlea.organ.organ_of_corti(self.s, math.radians(deg))

    def test_width_to_height_ratio_lies_in_the_measured_human_range(self):
        # Jang et al. 2026: 2.1-2.6 (X-ray microscopy) and 2.4-2.9 (histology), base to apex.
        for deg in ORGAN_DEGS:
            o = np.array(self.organ(deg).outline)
            ratio = np.ptp(o[:, 0]) / np.ptp(o[:, 1])
            self.assertTrue(2.0 <= ratio <= 2.9, f"{deg} deg: {ratio:.2f}")

    def test_tunnel_lies_inside_the_organ_with_walls_round_it(self):
        for deg in ORGAN_DEGS:
            o = self.organ(deg)
            outline, tunnel = np.array(o.outline), np.array(o.tunnel)
            self.assertTrue(np.all(inside_polygon(tunnel, outline)), deg)
            self.assertGreater(float(distance_to_outline(tunnel, outline).min()), 0.003, deg)

    def test_tunnel_floor_is_a_third_of_the_basilar_membrane_and_widens_to_the_apex(self):
        # Giese et al. 2024: pillar cells over 30-37 % of the membrane, 39 -> 111 um wide.
        widths = []
        for deg in ORGAN_DEGS:
            o, sec = self.organ(deg), cochlea.canal.section(self.s, math.radians(deg))
            share = o.tunnel_floor / sec.bm_width
            self.assertTrue(0.29 <= share <= 0.38, f"{deg} deg: {share:.2f}")
            widths.append(o.tunnel_floor)
        self.assertGreater(widths[-1], 2.0 * widths[0])

    def test_organ_rests_on_the_partition_between_limbus_and_stria(self):
        c = p("contact_gap")
        for deg in ORGAN_DEGS:
            t = math.radians(deg)
            sec, o = cochlea.canal.section(self.s, t), np.array(self.organ(deg).outline)
            on_membrane = o[o[:, 0] > sec.bm_edge + 1e-9]
            self.assertGreaterEqual(float(on_membrane[:, 1].min()), sec.membrane + c - 1e-9, deg)
            self.assertGreaterEqual(float(o[:, 1].min()), sec.membrane + c - 1e-9, deg)
            self.assertGreater(float(o[:, 0].min()), sec.lip + 2 * c, deg)
            self.assertLess(float(o[:, 0].max()), sec.w - cochlea.canal._stria_inset(self.s, t) - c, deg)

    def test_tectorial_membrane_hangs_from_the_limbus_over_the_organ(self):
        gap = p("subtectorial_gap")
        for deg in ORGAN_DEGS:
            t = math.radians(deg)
            sec, o = cochlea.canal.section(self.s, t), np.array(self.organ(deg).outline)
            tm = np.array(cochlea.organ.tectorial_outline(self.s, t))
            foot, _, lip, _ = cochlea.canal._limbus(self.s, t)
            medial = tm[np.isclose(tm[:, 0], tm[:, 0].min())]
            # Attached to the limbus's lateral face, a contact gap away from it.
            self.assertAlmostEqual(float(tm[:, 0].min()), lip[0] + p("contact_gap"), places=6)
            self.assertTrue(np.all((medial[:, 1] > foot[1]) & (medial[:, 1] < lip[1])), deg)
            # It reaches over the organ, its edge over the Hensen's cells, short of the organ's end.
            self.assertGreater(float(tm[:, 0].max()), self.organ(deg).pillar_head[0], deg)
            self.assertLess(float(tm[:, 0].max()), float(o[:, 0].max()), deg)
            # And clears the organ by the subtectorial gap.
            for u in np.linspace(o[:, 0].min() + 1e-4, tm[:, 0].max() - 1e-4, 25):
                self.assertGreaterEqual(bottom_at(tm, u) - top_at(o, u), gap - 1e-6, f"{deg} deg, u={u:.3f}")

    def test_organ_carries_the_tonotopic_map_of_the_basilar_membrane_under_it(self):
        # The app colours both by uv.x and reads frequencies from it (`tonotopic` in content), so
        # a point of the organ must read the fraction along the partition of the membrane under it.
        t_part = math.radians(p("angular_length") - p("helicotrema_extent"))
        # The membrane sampled finely, so the nearest vertex of the organ's underside lies at
        # nearly the same angle (higher up, the membrane's end caps can be nearer).
        bm = cochlea.assemble.basilar_membrane_geometry(self.s, t_part, step_deg=0.25)
        organ = cochlea.organ.organ_geometry(self.s, t_part)
        pts, xs = organ.positions[::5], organ.uvs[::5, 0]
        errors = []
        for chunk in np.array_split(np.arange(len(pts)), 40):
            d = np.linalg.norm(pts[chunk, None, :] - bm.positions[None, :, :], axis=2)
            near = d.min(axis=1) < 0.05
            errors.append(np.abs(xs[chunk] - bm.uvs[d.argmin(axis=1), 0])[near])
        errors = np.concatenate(errors)
        self.assertGreater(len(errors), 100)
        self.assertLess(float(errors.max()), 0.001)

    def test_scala_media_stays_one_simple_outline_round_them(self):
        for deg in ORGAN_DEGS:
            ring = np.array([pt for seg in cochlea.organ.profile_scala_media(self.s, math.radians(deg)) for pt in seg])
            keep = np.concatenate([[True], np.any(np.abs(np.diff(ring, axis=0)) > 1e-12, axis=1)])
            ring = ring[keep]
            if np.allclose(ring[0], ring[-1]):
                ring = ring[:-1]
            self.assertTrue(is_simple(ring), deg)

    def test_scala_media_keeps_its_gap_from_the_tectorial_membrane(self):
        # At every angle, not only where the build's sampled vertices fall: near the apex, where
        # the membrane's upper side is steep at the limbus, the scala once cut into it there.
        for deg in range(0, 900, 20):
            t = math.radians(deg)
            tm = np.array(cochlea.organ.tectorial_outline(self.s, t))
            ring = np.array([pt for seg in cochlea.organ.profile_scala_media(self.s, t) for pt in seg])
            self.assertFalse(np.any(inside_polygon(ring, tm)), deg)
            self.assertGreaterEqual(float(distance_to_outline(ring, tm).min()), 0.8 * p("contact_gap"), deg)


class PartitionShapeTest(unittest.TestCase):
    """The lamina thins to the basilar membrane, so the partition under the organ is continuous."""

    def setUp(self):
        self.s = model_spiral()

    def plate(self, profile, deg):
        ring = [pt for seg in profile(self.s, math.radians(deg)) for pt in seg]
        return np.array(ring)

    def test_lamina_keeps_its_thickness_medially_and_thins_to_the_membrane_at_its_edge(self):
        for deg in ORGAN_DEGS:
            sec = cochlea.canal.section(self.s, math.radians(deg))
            osl, bm = self.plate(cochlea.canal.profile_osl, deg), self.plate(cochlea.canal.profile_basilar_membrane, deg)

            def thickness(poly, u):
                return top_at(poly, u) - bottom_at(poly, u)

            # The sourced 0.1 mm, out to the limbus's lip.
            for u in np.linspace(-0.9 * sec.w, sec.lip, 5):
                self.assertAlmostEqual(thickness(osl, u), p("lamina_thickness"), places=6, msg=f"{deg} deg")
            # Then thinner and thinner, to the membrane's thickness where the membrane begins.
            us = np.linspace(sec.lip, sec.bm_edge - 1e-6, 30)
            th = np.array([thickness(osl, u) for u in us])
            self.assertTrue(np.all(np.diff(th) <= 1e-9), deg)
            edge = sec.bm_edge
            self.assertAlmostEqual(top_at(osl, edge - 1e-6), top_at(bm, edge + 1e-6), places=4, msg=f"{deg} deg")
            self.assertAlmostEqual(bottom_at(osl, edge - 1e-6), bottom_at(bm, edge + 1e-6), places=4, msg=f"{deg} deg")

    def test_organ_rests_on_the_partition_without_a_step(self):
        # Its floor follows the partition a contact gap above it, never steeper than 45 deg.
        c = p("contact_gap")
        for deg in ORGAN_DEGS:
            o = cochlea.organ.organ_of_corti(self.s, math.radians(deg))
            floor = np.array(o.floor)
            d = np.diff(floor, axis=0)
            self.assertTrue(np.all(np.abs(d[:, 1]) <= np.abs(d[:, 0]) + 1e-12), f"{deg} deg: a step in the floor")
            osl, bm = self.plate(cochlea.canal.profile_osl, deg), self.plate(cochlea.canal.profile_basilar_membrane, deg)
            sec = cochlea.canal.section(self.s, math.radians(deg))
            for u, v in floor:
                below = top_at(osl, u) if u < sec.bm_edge else top_at(bm, u)
                self.assertAlmostEqual(v - below, c, delta=1e-3, msg=f"{deg} deg, u={u:.4f}")


class OrganOfCortiTest(BuildFixture):
    """The organ of Corti and the tectorial membrane sit in the scala media without touching."""

    NEIGHBOURS = {
        "organ-of-corti": [
            "scala-media",
            "scala-vestibuli",
            "scala-tympani",
            "basilar-membrane",
            "osseous-spiral-lamina",
            "spiral-limbus",
            "stria-vascularis",
            "tectorial-membrane",
        ],
        "tectorial-membrane": ["scala-media", "scala-vestibuli", "spiral-limbus", "osseous-spiral-lamina", "basilar-membrane"],
    }

    def test_do_not_intersect_their_neighbours(self):
        for name, neighbours in self.NEIGHBOURS.items():
            for other in neighbours:
                with self.subTest(name=name, other=other):
                    SoftTissueTest.assert_apart(self, name, other)

    def test_tunnel_of_corti_is_a_cavity_in_the_organ(self):
        s = model_spiral()
        t = math.radians(cochlea.assemble.ORGAN_SECTION_DEG + 0.7)
        o = cochlea.organ.organ_of_corti(s, t)
        tunnel = np.array(o.tunnel)
        cavity = s.point(t, *tunnel.mean(axis=0))
        # Between a foot of the tunnel and the organ's outline: in the pillar.
        pillar = s.point(t, tunnel[1][0] + 0.5 * (o.pillar_foot_out[0] - tunnel[1][0]), tunnel[1][1])
        pts = ocf_points([cavity, pillar])
        n = crossings(pts, *self.mesh("organ-of-corti"))
        self.assertEqual(int(n[0]) % 2, 0, "tunnel centre lies in tissue")
        self.assertGreater(int(n[0]), 0)
        self.assertEqual(int(n[1]) % 2, 1, "pillar wall is not tissue")

    def test_section_labels_lie_inside_their_own_cut_face(self):
        for name in self.NEIGHBOURS:
            s = next(x for x in self.manifest["structures"] if x["id"] == name)
            self.assertIn(name, cochlea.assemble.SECTIONED)
            self.assertEqual(int(crossings(np.array([s["sectionAnchor"]]), *self.mesh(name))[0]) % 2, 1, name)
            self.assertEqual(int(crossings(np.array([s["anchor"]]), *self.mesh(name))[0]) % 2, 1, name)


def ocf_points(points) -> np.ndarray:
    """OCF points in the GLB's frame."""
    return cochlea.assemble.ocf_to_gltf(np.array(points))


def azimuth_deg(pos: np.ndarray) -> np.ndarray:
    """OCF azimuth (degrees from the round window, about the modiolar axis) of glTF points."""
    return np.degrees(np.arctan2(-pos[:, 2], pos[:, 0]))


def basal_end(pos: np.ndarray) -> np.ndarray:
    """Which glTF points lie within 35 deg of the round window, in the basal turn or the hook."""
    return (np.abs(azimuth_deg(pos)) < 35.0) & (np.hypot(pos[:, 0], pos[:, 2]) > 3.2)


class BasalHookTest(BuildFixture):
    """The partition runs on past the round window (0 deg, Verbist et al. 2010) into the hook."""

    def midline_length_below_zero(self, name):
        # Each ring of a swept plate shares one angle; its centroid follows the plate's midline.
        pos, _ = self.mesh(name)
        pos = pos[basal_end(pos)]
        pos = pos[np.argsort(azimuth_deg(pos))]
        phi = azimuth_deg(pos)
        # Rings lie a few degrees apart; within one, the angles differ only by rounding.
        groups = np.split(np.arange(len(pos)), np.flatnonzero(np.diff(phi) > 0.5) + 1)
        rings = [float(phi[g].mean()) for g in groups]
        centres = np.array([pos[g].mean(axis=0) for g in groups])
        length = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(centres, axis=0), axis=1))])
        return float(np.interp(0.0, rings, length)), rings[0]

    def test_basilar_membrane_runs_the_measured_hook_length_below_zero(self):
        # Agrawal et al. 2026 (n = 100): 2.38 +/- 0.20 mm of basilar membrane basal to 0 deg.
        length, tip = self.midline_length_below_zero("basilar-membrane")
        self.assertLess(tip, -10.0)
        self.assertAlmostEqual(length, 2.38, delta=0.05)
        self.assertAlmostEqual(self.manifest["derived"]["hookBasilarMembraneLength_mm"], 2.38, delta=0.05)

    def test_partition_and_scala_vestibuli_continue_into_the_hook(self):
        _, tip = self.midline_length_below_zero("basilar-membrane")
        for name in ("osseous-spiral-lamina", "scala-vestibuli", "spiral-limbus", "spiral-ligament"):
            pos, _ = self.mesh(name)
            self.assertAlmostEqual(float(azimuth_deg(pos[basal_end(pos)]).min()), tip, delta=0.5, msg=name)
        # The scala media and what it holds end just short of the hook's tip, inside the canal.
        for name in ("scala-media", "organ-of-corti", "tectorial-membrane", "stria-vascularis"):
            pos, _ = self.mesh(name)
            self.assertTrue(tip < float(azimuth_deg(pos[basal_end(pos)]).min()) < tip + 5.0, name)

    # What ends at the hook's tip, and what ends just short of it inside the canal.
    TIP_STRUCTURES = ("osseous-spiral-lamina", "basilar-membrane", "spiral-limbus", "scala-vestibuli", "spiral-ligament")
    DUCT_STRUCTURES = ("scala-media", "organ-of-corti", "tectorial-membrane", "stria-vascularis")

    def hook_points(self, name, until_deg):
        """The structure's vertices from the hook's tip to ``until_deg``, basal end only."""
        pos, _ = self.mesh(name)
        pos = pos[basal_end(pos)]
        return pos[azimuth_deg(pos) < until_deg]

    def test_partition_tapers_and_closes_together_at_the_hooks_tip(self):
        # No flat cut across the canal (#35): together the structures that end there span a small
        # part of the partition's width and height by the round window, each narrowing steadily.
        def section_at(names, deg, tol):
            """Radial and axial extent, and centre, of the vertices within tol of the angle."""
            pos = np.vstack([self.hook_points(n, 0.0) for n in names])
            pos = pos[np.abs(azimuth_deg(pos) - deg) < tol]
            rz = np.column_stack([np.hypot(pos[:, 0], pos[:, 2]), pos[:, 1]])
            return np.ptp(rz, axis=0), 0.5 * (rz.min(axis=0) + rz.max(axis=0))

        tip = float(azimuth_deg(self.hook_points("basilar-membrane", 0.0)).min())
        full, _ = section_at(self.TIP_STRUCTURES, -13.0, 1.5)
        end, _ = section_at(self.TIP_STRUCTURES, tip, 0.1)
        self.assertGreater(full[0], 1.5)  # the whole partition is in view there
        self.assertLess(end[0], 0.2 * full[0])
        self.assertLess(end[1], 0.2 * full[1])
        for name in self.TIP_STRUCTURES:
            with self.subTest(name=name):
                widths = [float(section_at((name,), tip + d, 0.1)[0][0]) for d in (0, 2, 4, 6, 8)]
                self.assertEqual(widths, sorted(widths))
                self.assertLess(widths[0], 0.25 * widths[-1])

    def test_structures_stay_apart_and_clear_of_the_bone_in_the_tapering_tip(self):
        # Every vertex there, not a sample: the taper brings the structures close together. The
        # lamina shares its faces with the membrane and the scalae (no gap is drawn), so whether a
        # point on them counts as inside is rounding only: those pairs are left out.
        touching = {"basilar-membrane", "scala-vestibuli", "scala-media"}
        capsule = self.mesh("otic-capsule")
        names = (*self.TIP_STRUCTURES, *self.DUCT_STRUCTURES)
        for a in names:
            pts = self.hook_points(a, -14.0)
            self.assertGreater(len(pts), 20, a)
            n = crossings(pts, *capsule)
            self.assertTrue(np.all((n % 2 == 0) & (n > 0)), f"{a} meets the bone")
            for b in names:
                if a != b and not ("osseous-spiral-lamina" in (a, b) and touching & {a, b}):
                    with self.subTest(a=a, b=b):
                        self.assertEqual(int((crossings(pts, *self.mesh(b)) % 2).sum()), 0)

    def test_bone_follows_the_tapering_tip(self):
        # The capsule's cavity narrows with the canal, so no void is left where the canal was
        # drawn full width: points near its old walls just inside the tip lie in the bone.
        s = model_spiral()
        t = cochlea.canal.hook_start(s) + math.radians(1.0)
        sec = cochlea.canal.section(s, t)
        up = sec.lamina + 0.5 * sec.sv_height
        pts = [s.point(t, -0.8 * sec.w, 0.0), s.point(t, -0.6 * sec.w, up), s.point(t, 0.0, up)]
        np.testing.assert_array_equal(crossings(ocf_points(pts), *self.mesh("otic-capsule")) % 2, 1)

    def test_hook_joins_the_spiral_smoothly_and_opens_out(self):
        s = model_spiral()
        eps = 1e-4
        for f in (s.lateral_radius, s.center_z):
            self.assertAlmostEqual(float(f(-1e-9)), float(f(1e-9)), places=6)
        slope_below = (float(s.lateral_radius(-eps)) - float(s.lateral_radius(-2 * eps))) / eps
        slope_above = (float(s.lateral_radius(2 * eps)) - float(s.lateral_radius(eps))) / eps
        self.assertAlmostEqual(slope_below, slope_above, places=2)
        # The hook curves less tightly than the spiral it leaves (illustrative).
        t = math.radians(-25.0)
        self.assertGreater(float(s.lateral_radius(t)), s.limit + s.c * math.exp(-s.b * t))


class RoundWindowTest(BuildFixture):
    """The round window closes the scala tympani at 0 deg (Verbist et al. 2010), obliquely."""

    def window(self):
        pos, _ = self.mesh("round-window")
        centre = pos.mean(axis=0)
        _, _, axes = np.linalg.svd(pos - centre)
        return pos, centre, axes  # rows: long axis, short axis, normal

    def test_round_window_is_centred_at_zero_degrees(self):
        _, centre, _ = self.window()
        self.assertAlmostEqual(float(azimuth_deg(centre[None])[0]), 0.0, delta=0.5)

    def drawn_axes(self) -> tuple[float, float]:
        """The membrane's long axis, its longest edge-to-edge chord, and its short axis, its
        longest extent perpendicular to that: Agrawal et al. 2026's definitions."""
        pos, centre, axes = self.window()
        xy = (pos - centre) @ axes[:2].T
        chords = xy[:, None, :] - xy[None, :, :]
        lengths = np.linalg.norm(chords, axis=2)
        i, j = np.unravel_index(int(np.argmax(lengths)), lengths.shape)
        along = chords[i, j] / lengths[i, j]
        return float(lengths[i, j]), float(np.ptp(xy @ np.array([-along[1], along[0]])))

    def test_round_window_has_the_measured_proportions_within_the_measured_ranges(self):
        # Agrawal et al. 2026 (n = 100): long axis 2.20 mm (range 1.68-2.64), short axis 1.64 mm
        # (range 1.20-2.01). The model's scala tympani is too small at 0 deg for the means, so
        # the membrane keeps their ratio and is as large as fits; no area is claimed.
        pos, centre, axes = self.window()
        long, short = self.drawn_axes()
        self.assertTrue(1.68 <= long <= 2.64, long)
        self.assertTrue(1.20 <= short <= 2.01, short)
        self.assertAlmostEqual(long / short, 2.20 / 1.64, delta=0.03)
        self.assertLess(float(np.ptp((pos - centre) @ axes[2])), 0.1)  # a thin membrane

    def test_only_the_round_windows_proportions_are_a_sourced_parameter(self):
        params = self.manifest["parameters"]
        self.assertNotIn("round_window_long_axis", params)
        self.assertNotIn("round_window_short_axis", params)
        aspect = params["round_window_aspect"]
        self.assertEqual(aspect["status"], "sourced")
        self.assertAlmostEqual(aspect["value"], 2.20 / 1.64, places=9)

    def test_manifest_records_the_drawn_size_as_fitted_to_the_model(self):
        long, short = self.drawn_axes()
        derived = self.manifest["derived"]
        # Edge-to-edge of the drawn ellipse, polygonised and snapped: within 0.02 mm.
        self.assertAlmostEqual(derived["roundWindowLongAxisFittedToModel_mm"], long, delta=0.02)
        self.assertAlmostEqual(derived["roundWindowShortAxisFittedToModel_mm"], short, delta=0.02)

    def test_round_window_lies_at_the_measured_angle_to_the_scala_tympani(self):
        # Anschuetz et al. 2019 (3D CT, n = 28): the window's plane meets the tangent to the scala
        # tympani's centre line at the window's centre at 28.2 +/- 10.9 deg.
        s = model_spiral()
        sec = cochlea.canal.section(s, 0.0)
        v = -(sec.lamina + 0.5 * sec.st_depth)
        d = math.radians(0.5)
        tangent = cochlea.assemble.ocf_to_gltf(s.point(d, 0.0, v) - s.point(-d, 0.0, v))[0]
        _, _, axes = self.window()
        angle = 90.0 - math.degrees(math.acos(abs(float(axes[2] @ tangent)) / float(np.linalg.norm(tangent))))
        self.assertAlmostEqual(angle, 28.2, delta=1.0)

    def test_manifest_gives_the_window_centre_and_outward_normal(self):
        _, centre, axes = self.window()
        rw = self.manifest["roundWindow"]
        np.testing.assert_allclose(rw["centre"], centre, atol=0.01)
        self.assertAlmostEqual(abs(float(np.dot(rw["normal"], axes[2]))), 1.0, places=4)
        st, st_tri = self.mesh("scala-tympani")
        # Outward: a step along it leaves the scala tympani, a step against it enters it.
        steps = np.array([centre + 0.2 * np.array(rw["normal"]), centre - 0.2 * np.array(rw["normal"])])
        np.testing.assert_array_equal(crossings(steps, st, st_tri) % 2, [0, 1])

    def test_scala_tympani_ends_at_the_round_window(self):
        window, centre, axes = self.window()
        st, st_tri = self.mesh("scala-tympani")
        normal = axes[2] if axes[2][1] < 0 else -axes[2]  # out of the scala: downward
        # It reaches past 0 deg to the window's plane, and no further into the hook.
        near = st[basal_end(st)]
        self.assertLess(float(azimuth_deg(near).min()), -5.0)
        self.assertLess(float(((near - centre) @ normal).max()), 0.0)
        # The membrane closes it from outside: on its far side lies the scala, on its near side not.
        inside = crossings(np.array([centre - 0.2 * normal, centre + 0.2 * normal]), st, st_tri) % 2
        np.testing.assert_array_equal(inside, [1, 0])
        self.assertEqual(int((crossings(window, st, st_tri) % 2).sum()), 0)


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


if __name__ == "__main__":
    unittest.main()
