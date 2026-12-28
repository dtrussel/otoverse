"""Tests for the electrode array generator. Run: npm run assets:test"""

import functools
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cochlea.canal  # noqa: E402
import generate_arrays as gen  # noqa: E402
from glb import read_accessor, read_glb  # noqa: E402
from test_compress_glb import compress, meshes  # noqa: E402
from test_generate_cochlea import crossings, model_spiral  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]

# Mean angular insertion depth (deg) of each contact of a lateral-wall array, from the apex, in 48
# ears: Canfarotta et al. 2020, Table 3 (Flex28).
CANFAROTTA_FLEX28 = [558, 478, 409, 355, 308, 261, 208, 160, 118, 81, 49, 21]


@functools.lru_cache(maxsize=None)
def built(array_id):
    """An array's manifest, glTF document and binary: one generator run, shared by the classes."""
    with tempfile.TemporaryDirectory() as tmp:
        manifest = gen.build_array(array_id, Path(tmp) / "a.glb", Path(tmp) / "a.json")
        return manifest, *read_glb((Path(tmp) / "a.glb").read_bytes())


def distance_to_surface(point, triangles):
    """From a point to the closest point of a triangle mesh (n x 3 x 3)."""
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]

    def to_edge(p, q):
        e = q - p
        k = np.clip(((point - p) * e).sum(axis=1) / np.maximum((e * e).sum(axis=1), 1e-18), 0.0, 1.0)
        return np.linalg.norm(point - (p + k[:, None] * e), axis=1)

    normal = np.cross(b - a, c - a)
    size = np.maximum((normal * normal).sum(axis=1), 1e-18)
    v = (np.cross(point - a, c - a) * normal).sum(axis=1) / size
    w = (np.cross(b - a, point - a) * normal).sum(axis=1) / size
    over = (v >= 0) & (w >= 0) & (v + w <= 1)
    to_plane = np.abs(((point - a) * normal).sum(axis=1)) / np.sqrt(size)
    edges = np.minimum(np.minimum(to_edge(a, b), to_edge(b, c)), to_edge(c, a))
    return float(np.where(over, np.minimum(to_plane, edges), edges).min())


def least_distance(points, triangles):
    """From any of the points to the closest point of a triangle mesh (n x 3 x 3)."""
    lo, hi = triangles.min(axis=1), triangles.max(axis=1)
    least = distance_to_surface(points[0], triangles)
    for p in points:
        near = np.all((lo < p + least) & (hi > p - least), axis=1)
        if near.any():
            least = min(least, distance_to_surface(p, triangles[near]))
    return least


class ArrayFixture(unittest.TestCase):
    array_id: str

    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.doc, cls.bin = built(cls.array_id)

    def mesh(self, name):
        """A mesh's vertices in the OCF, and its triangles."""
        node = next(n for n in self.doc["nodes"] if n["name"] == name)
        prim = self.doc["meshes"][node["mesh"]]["primitives"][0]
        pos = read_accessor(self.doc, self.bin, prim["attributes"]["POSITION"]).astype(float)
        ocf = np.column_stack([pos[:, 0], -pos[:, 2], pos[:, 1]])
        return ocf, read_accessor(self.doc, self.bin, prim["indices"]).reshape(-1, 3).astype(int)

    def contacts(self):
        """Each contact's place on the array's centre line, from the apex."""
        at = np.array([c["position"] for c in self.manifest["contacts"]])
        return np.column_stack([at[:, 0], -at[:, 2], at[:, 1]])

    def plates(self, contact):
        """A contact's plates: one array of vertices for each connected piece of its mesh."""
        pos, tri = self.mesh(contact["meshName"])
        _, weld = np.unique(np.round(pos, 4), axis=0, return_inverse=True)
        t = weld.reshape(-1)[tri]
        piece = np.arange(t.max() + 1)
        while True:
            low = piece.copy()
            for k in range(3):
                np.minimum.at(low, t[:, k], piece[t].min(axis=1))
            if np.array_equal(low, piece):
                break
            piece = low
        of = piece[weld.reshape(-1)]
        return [pos[of == i] for i in np.unique(of)]

    def facing(self, contact, plate):
        """The way a plate faces, seen from the contact's place in the section there, in degrees: 0
        to the modiolus, 90 to the cochlear partition."""
        x, y, z = contact["position"]
        at = np.array([x, -z, y])
        out = np.array([at[0], at[1], 0.0]) / math.hypot(at[0], at[1])
        d = plate.mean(axis=0) - at
        return math.degrees(math.atan2(d[2], -(d @ out)))

    def sourced(self):
        return {name for name, param in self.manifest["parameters"].items() if param["status"] == "sourced"}


class LateralWallFixture(ArrayFixture):
    array_id = "lateral-wall-array"


class PerimodiolarFixture(ArrayFixture):
    array_id = "perimodiolar-array"


# What holds for every array: mixed into a class of each.


class MeshChecks:
    def test_glb_holds_the_body_the_wires_and_one_named_mesh_per_contact(self):
        names = [self.manifest["meshName"], "wires", *(c["meshName"] for c in self.manifest["contacts"])]
        self.assertEqual([n["name"] for n in self.doc["nodes"]], names)
        self.assertEqual(names[0], self.array_id)
        self.assertEqual(len(set(names)), 2 + len(self.manifest["contacts"]))

    def test_meshes_are_closed_with_outward_winding(self):
        # The section's caps and cut-face picking count crossings: every directed edge once, and
        # its reverse once, compared by position (vertices are split at crisp edges).
        for node in self.doc["nodes"]:
            pos, tri = self.mesh(node["name"])
            _, weld = np.unique(np.round(pos, 4), axis=0, return_inverse=True)
            t = weld.reshape(-1)[tri]
            self.assertTrue(np.all((t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])), node["name"])
            edges = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
            directed = {tuple(e) for e in edges.tolist()}
            self.assertEqual(len(directed), len(edges), node["name"])
            self.assertEqual([e for e in directed if (e[1], e[0]) not in directed], [], node["name"])
            volume = np.einsum("ij,ij->i", pos[tri[:, 0]], np.cross(pos[tri[:, 1]], pos[tri[:, 2]])).sum() / 6
            self.assertGreater(volume, 0, node["name"])

    def test_normals_are_unit_and_point_the_way_the_triangles_do(self):
        for mesh in self.doc["meshes"]:
            prim = mesh["primitives"][0]
            pos = read_accessor(self.doc, self.bin, prim["attributes"]["POSITION"]).astype(float)
            nrm = read_accessor(self.doc, self.bin, prim["attributes"]["NORMAL"]).astype(float)
            tri = read_accessor(self.doc, self.bin, prim["indices"]).reshape(-1, 3)
            np.testing.assert_allclose(np.linalg.norm(nrm, axis=1), 1.0, atol=1e-3)
            face = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
            for k in range(3):
                self.assertTrue(np.all(np.einsum("ij,ij->i", face, nrm[tri[:, k]]) > 0), mesh["name"])

    def test_contacts_do_not_touch_the_body(self):
        body = self.mesh(self.manifest["meshName"])
        for c in self.manifest["contacts"]:
            contact = self.mesh(c["meshName"])
            self.assertEqual(len(np.unique(contact[1])), len(contact[0]))
            near = body[0][np.linalg.norm(body[0] - contact[0].mean(axis=0), axis=1) < 1.0]
            self.assertTrue(np.all(crossings(contact[0], *body) % 2 == 0), c["number"])
            self.assertTrue(np.all(crossings(near, *contact) % 2 == 0), c["number"])

    def test_wires_run_inside_the_body_one_to_each_contact(self):
        pos, tri = self.mesh("wires")
        body = self.mesh(self.manifest["meshName"])
        self.assertTrue(np.all(crossings(pos[::3], *body) % 2 == 1))
        # They end just under the contacts: the last vertex of each tube is the middle of its end.
        for c in self.manifest["contacts"]:
            contact = self.mesh(c["meshName"])[0]
            gap = np.linalg.norm(pos[:, None] - contact[None, :: max(1, len(contact) // 200)], axis=2).min()
            self.assertLess(float(gap), 0.12, c["number"])


class PlaceChecks:
    """Where the array lies in the cochlea the app shows: the committed asset."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with tempfile.TemporaryDirectory() as tmp:
            plain = Path(tmp) / "cochlea.glb"
            compress(ROOT / "public/models/cochlea.glb", plain, "--decompress")
            decoded = meshes(plain)
        cls.cochlea = {}
        for name, m in decoded.items():
            pos = m["POSITION"].astype(float)
            cls.cochlea[name] = (
                np.column_stack([pos[:, 0], -pos[:, 2], pos[:, 1]]),
                m["indices"].reshape(-1, 3).astype(int),
            )
        cls.window = cochlea.canal.round_window(model_spiral())

    def surface(self):
        """Points on the body and the contacts, moved 0.01 mm outwards."""
        points = []
        for mesh in self.doc["meshes"]:
            if mesh["name"] == "wires":  # inside the body
                continue
            a = mesh["primitives"][0]["attributes"]
            pos, nrm = (read_accessor(self.doc, self.bin, a[k]).astype(float) for k in ("POSITION", "NORMAL"))
            # Every seventh vertex: the body's run round it in rows of 33, so all sides are met.
            points.append((pos + 0.01 * nrm)[::7])
        pos = np.vstack(points)
        return np.column_stack([pos[:, 0], -pos[:, 2], pos[:, 1]])

    def beyond_window(self, points):
        """How far each point lies outside the round window's plane, near the window."""
        d = points - self.window.centre
        return np.where(np.linalg.norm(d, axis=1) < 2.5, d @ self.window.normal, -np.inf)

    def test_lies_in_the_scala_tympani_from_the_window_on(self):
        points = self.surface()
        inside = points[self.beyond_window(points) < -0.02]
        self.assertGreater(len(inside), 1000)
        self.assertEqual(int((crossings(inside, *self.cochlea["scala-tympani"]) % 2 == 0).sum()), 0)

    def test_body_and_lead_touch_neither_the_partition_nor_the_modiolus(self):
        points = self.surface()[::4]
        for name in (
            "basilar-membrane",
            "osseous-spiral-lamina",
            "modiolus",
            "spiral-ligament",
            "scala-vestibuli",
            "scala-media",
        ):
            self.assertEqual(int((crossings(points, *self.cochlea[name]) % 2).sum()), 0, name)

    def test_passes_through_the_round_window_with_a_short_lead_outside(self):
        pos, tri = self.mesh(self.manifest["meshName"])
        beyond = self.beyond_window(pos)
        self.assertTrue(0.3 < beyond.max() < 1.5, beyond.max())
        cut = []
        for a, b in np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]):
            if beyond[a] < 0 < beyond[b]:
                cut.append(pos[a] + (pos[b] - pos[a]) * beyond[a] / (beyond[a] - beyond[b]))
        d = np.array(cut) - self.window.centre
        w = self.window
        self.assertGreater(len(cut), 20)
        self.assertLess(float(np.max(np.hypot(d @ w.long / w.half_long, d @ w.short / w.half_short))), 1.0)


class ManifestChecks:
    def test_positions_and_label_points_lie_on_the_array(self):
        contacts = np.array([c["position"] for c in self.manifest["contacts"]])
        ocf = np.column_stack([contacts[:, 0], -contacts[:, 2], contacts[:, 1]])
        body = self.mesh(self.manifest["meshName"])
        self.assertTrue(np.all(crossings(ocf, *body) % 2 == 1))
        for at, c in zip(ocf, self.manifest["contacts"]):
            away = np.linalg.norm(self.mesh(c["meshName"])[0] - at, axis=1)
            self.assertLess(float(away.max()), 0.55, c["number"])
            x, y, z = c["platePosition"]
            plate = np.linalg.norm(self.mesh(c["meshName"])[0] - np.array([x, -z, y]), axis=1)
            self.assertLess(float(plate.min()), 0.05, c["number"])
            facing = self.facing(c, np.array([[x, -z, y]]))
            self.assertLess(abs(facing), 62, c["number"])
        for key in ("anchor", "sectionAnchor"):
            x, y, z = self.manifest[key]
            self.assertEqual(int(crossings(np.array([[x, -z, y]]), *body)[0]) % 2, 1, key)

    def test_section_anchor_lies_on_the_cut(self):
        plane = json.loads((ROOT / "src/content/generated/cochlea-manifest.json").read_text())["section"]
        off = float(np.dot(plane["normal"], self.manifest["sectionAnchor"]) + plane["constant"])
        self.assertAlmostEqual(off, 0.0, places=3)

    def test_bounds_hold_every_mesh(self):
        lo, hi = [], []
        for mesh in self.doc["meshes"]:
            acc = self.doc["accessors"][mesh["primitives"][0]["attributes"]["POSITION"]]
            lo.append(acc["min"])
            hi.append(acc["max"])
        np.testing.assert_allclose(self.manifest["bounds"]["min"], np.min(lo, axis=0), atol=1e-4)
        np.testing.assert_allclose(self.manifest["bounds"]["max"], np.max(hi, axis=0), atol=1e-4)

    def test_every_parameter_is_tagged_with_a_note(self):
        for name, param in self.manifest["parameters"].items():
            self.assertIn(param["status"], {"sourced", "qualitative", "illustrative"}, name)
            self.assertGreater(len(param["note"]), 40, name)


class LateralWallContactsTest(LateralWallFixture):
    def test_contacts_lie_at_the_published_angles_numbered_from_the_apex(self):
        self.assertEqual([c["number"] for c in self.manifest["contacts"]], list(range(1, 13)))
        self.assertEqual([c["angle_deg"] for c in self.manifest["contacts"]], CANFAROTTA_FLEX28)
        for (x, y, _), angle in zip(self.contacts(), CANFAROTTA_FLEX28):
            off = (math.degrees(math.atan2(y, x)) - angle + 180) % 360 - 180
            self.assertAlmostEqual(off, 0.0, delta=0.5, msg=f"{angle} deg")

    def test_place_frequencies_come_out_as_measured_on_the_spiral_ganglion_map(self):
        # The manifest's fractions, read by the app's Greenwood function (Greenwood 1990), against
        # the frequencies Canfarotta et al. 2020 (Table 3) derive at the same angles: another map
        # (of the spiral ganglion), so near, not equal.
        published = [296, 453, 653, 880, 1160, 1560, 2252, 3255, 4635, 6482, 8821, 11775]
        for c, hz in zip(self.manifest["contacts"], published):
            place = 165.4 * (10 ** (2.1 * (1 - c["basilarMembraneFraction"])) - 0.88)
            self.assertAlmostEqual(place / hz, 1.0, delta=0.08, msg=c["number"])

    def test_the_five_apical_contacts_are_single_plates_the_others_pairs(self):
        # Dhanasingh 2021.
        counts = [len(self.plates(c)) for c in self.manifest["contacts"]]
        self.assertEqual(counts, [1] * 5 + [2] * 7)

    def test_contacts_face_the_published_way(self):
        # Sola et al. 2026: 28 deg on average for the apical contacts, 59 deg for the basal ones.
        contacts = self.manifest["contacts"]
        self.assertAlmostEqual(self.facing(contacts[0], self.plates(contacts[0])[0]), 28, delta=3)
        ways = sorted(self.facing(contacts[-1], plate) for plate in self.plates(contacts[-1]))
        self.assertAlmostEqual(ways[1], 59, delta=3)
        self.assertAlmostEqual(ways[0], 59 - 180, delta=3)

    def test_plates_have_the_published_surface(self):
        # Sanderson et al. 2018: 0.13-0.14 mm2. The outer face is a little under half of a plate's surface.
        pos, tri = self.mesh("contact-1")
        area = (
            0.5
            * np.linalg.norm(np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]), axis=1).sum()
        )
        rim = 0.02 * math.pi * 0.44
        self.assertAlmostEqual(0.5 * (area - rim), 0.138, delta=0.01)


class LateralWallMeshTest(MeshChecks, LateralWallFixture):
    def test_the_cross_section_is_the_published_one(self):
        # Dhanasingh 2021, Fig. 4B: width x height, at distances from the tip read off the drawing.
        # Between the contacts, across the array's course there.
        body, _ = self.mesh(self.manifest["meshName"])
        contacts = self.contacts()
        tip = 1.2
        s = tip + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(contacts, axis=0), axis=1))])
        for from_tip, width, height in ((7.5, 0.56, 0.41), (11.7, 0.60, 0.54), (16.1, 0.66, 0.69), (22.2, 0.74, 0.76)):
            at = np.array([np.interp(from_tip, s, contacts[:, k]) for k in range(3)])
            k = int(np.searchsorted(s, from_tip))
            near = body[np.linalg.norm(body - at, axis=1) < 0.75]
            along = np.linalg.svd(near - near.mean(axis=0))[2][0]
            slab = near[np.abs((near - near.mean(axis=0)) @ along) < 0.06]
            flat = slab - np.outer((slab - at) @ along, along)
            spread = [
                float(np.ptp(flat @ (math.cos(a) * u + math.sin(a) * v)))
                for u, v in [np.linalg.svd(near - near.mean(axis=0))[2][1:]]
                for a in np.linspace(0, math.pi, 60)
            ]
            self.assertAlmostEqual(max(spread), max(width, height), delta=0.05, msg=(from_tip, k))
            self.assertAlmostEqual(min(spread), min(width, height), delta=0.05, msg=(from_tip, k))


class LateralWallPlaceTest(PlaceChecks, LateralWallFixture):
    def test_distance_to_the_lateral_wall_is_the_published_one(self):
        # Sola et al. 2026: 0.69 mm at 90 deg, 0.34 mm at 360 deg. Here from the canal's lateral
        # wall at its widest to the middle of the array's cut at that azimuth.
        s = model_spiral()
        pos, _ = self.mesh(self.manifest["meshName"])
        for deg, mean in ((90, 0.69), (360, 0.34)):
            t = math.radians(deg)
            wall = float(s.lateral_radius(t))
            r = np.hypot(pos[:, 0], pos[:, 1])
            off = (np.degrees(np.arctan2(pos[:, 1], pos[:, 0])) - deg + 180) % 360 - 180
            # The body on this turn: between the scala's walls, and at its height.
            z = float(s.center_z(t))
            cut = (
                (np.abs(off) < 2) & (np.abs(pos[:, 2] - z) < 1.0) & (r > wall - 2 * float(s.half_width(t))) & (r < wall)
            )
            if deg == 360:  # not the lead and the window's stretch, a turn below
                cut &= pos[:, 2] > z - 0.75
            middle = 0.5 * (r[cut].min() + r[cut].max())
            self.assertAlmostEqual(wall - middle, mean, delta=0.03, msg=f"{deg} deg")

    def test_length_and_modiolar_distance_are_plausible(self):
        # Berg et al. 2021: 23.1 mm between the end contacts of the 28 mm array, 2.1 mm apart. The
        # measured mean angles lie in ears of other sizes: within a millimetre, not equal.
        contacts = self.contacts()
        d = self.manifest["derived"]
        self.assertAlmostEqual(d["endContactsLength_mm"], 23.1, delta=1.0)
        chords = np.linalg.norm(np.diff(contacts, axis=0), axis=1)
        self.assertLess(float(chords.sum()), d["endContactsLength_mm"])
        self.assertGreater(float(chords.sum()), 0.95 * d["endContactsLength_mm"])
        # Davis et al. 2016: straight arrays' contacts lie 1.15 mm from the modiolus on average.
        # Here radially to the scala's modiolar wall at its widest.
        s = model_spiral()
        radial = []
        for (x, y, _), deg in zip(contacts, CANFAROTTA_FLEX28):
            t = math.radians(deg)
            radial.append(math.hypot(x, y) - float(s.lateral_radius(t) - 2 * s.half_width(t)))
        self.assertAlmostEqual(float(np.mean(radial)), 1.15, delta=0.1)
        self.assertAlmostEqual(d["meanContactToModiolarWallRadial_mm"], float(np.mean(radial)), delta=0.02)


class LateralWallManifestTest(ManifestChecks, LateralWallFixture):
    def test_what_no_source_gives_is_not_sourced(self):
        self.assertEqual(
            self.sourced(),
            {
                "contact_angles",
                "lateral_wall_distance",
                "array_length",
                "section_width",
                "section_height",
                "single_contacts",
                "contact_orientation",
            },
        )


class PerimodiolarContactsTest(PerimodiolarFixture):
    def test_has_the_published_number_of_contacts_the_deepest_at_the_published_angle(self):
        # The most apical contact at 381 deg on average (Landsberger et al. 2015, Table 1); 22 contacts
        # on the same device (Rau et al. 2015).
        contacts = self.manifest["contacts"]
        self.assertEqual([c["number"] for c in contacts], list(range(1, 23)))
        self.assertEqual(contacts[0]["angle_deg"], 381)
        for (x, y, _), c in zip(self.contacts(), contacts):
            off = (math.degrees(math.atan2(y, x)) - c["angle_deg"] + 180) % 360 - 180
            self.assertAlmostEqual(off, 0.0, delta=0.6, msg=c["number"])

    def test_the_other_contacts_are_spaced_evenly_along_the_array(self):
        # Chords fall a little short of the length along the array, most where it bends most.
        chords = np.linalg.norm(np.diff(self.contacts(), axis=0), axis=1)
        self.assertLess(float(np.ptp(chords)), 0.02)
        d = self.manifest["derived"]
        self.assertEqual(d["contactSpacingMin_mm"], d["contactSpacingMax_mm"])
        self.assertAlmostEqual(float(chords.mean()), d["contactSpacingMean_mm"], delta=0.02)
        # Contacts of neighbours stay apart, so each can be told and picked.
        self.assertGreater(float(chords.min()), self.manifest["parameters"]["contact_length"]["value"] + 0.2)

    def test_contacts_are_half_bands_facing_the_modiolus(self):
        # Rau et al. 2015: half-banded.
        for c, at in zip(self.manifest["contacts"], self.contacts()):
            (band,) = self.plates(c)
            self.assertAlmostEqual(self.facing(c, band), 0, delta=6, msg=c["number"])
            self.assertGreater(float(np.linalg.norm(band.mean(axis=0) - at)), 0.1, c["number"])


class PerimodiolarMeshTest(MeshChecks, PerimodiolarFixture):
    pass


class PerimodiolarPlaceTest(PlaceChecks, PerimodiolarFixture):
    def test_lies_as_far_from_the_modiolus_as_published(self):
        # Davis et al. 2016: 0.471 mm on average from a precurved array's contact to the closest
        # point of the modiolar wall. Here from the middle of each contact to the closest point of
        # the drawn modiolus.
        pos, tri = self.cochlea["modiolus"]
        away = [distance_to_surface(c, pos[tri]) for c in self.contacts()]
        self.assertAlmostEqual(float(np.mean(away)), 0.471, delta=0.035)

    def test_keeps_the_documented_distance_to_what_it_lies_beside(self):
        # The surface of the body and the contacts; docs/science/cochlea-model.md states these.
        names = [self.manifest["meshName"], *(c["meshName"] for c in self.manifest["contacts"])]
        points = np.vstack([self.mesh(name)[0] for name in names])
        for name, mm in (("modiolus", 0.11), ("osseous-spiral-lamina", 0.01), ("basilar-membrane", 0.12)):
            pos, tri = self.cochlea[name]
            self.assertAlmostEqual(least_distance(points, pos[tri]), mm, delta=0.005, msg=name)

    def test_hugs_the_modiolus_from_the_basal_turn_on(self):
        s = model_spiral()
        for (x, y, _), c in zip(self.contacts(), self.manifest["contacts"]):
            t = math.radians(c["angle_deg"])
            across = (float(s.lateral_radius(t)) - math.hypot(x, y)) / (2 * float(s.half_width(t)))
            # 0 at the scala's lateral wall, 1 at its modiolar one.
            if c["angle_deg"] >= 150:
                self.assertGreater(across, 0.65, c["number"])


class PerimodiolarManifestTest(ManifestChecks, PerimodiolarFixture):
    def test_what_no_source_gives_is_not_sourced(self):
        self.assertEqual(
            self.sourced(),
            {"deepest_contact_angle", "contact_count", "diameter_at_window", "diameter_at_tip", "contact_span"},
        )


class CommittedArraysTest(unittest.TestCase):
    def test_committed_assets_match_the_generator(self):
        with tempfile.TemporaryDirectory() as tmp:
            for array_id in gen.ARRAYS:
                raw, packed, manifest = (Path(tmp) / f"{array_id}{x}" for x in (".glb", ".min.glb", ".json"))
                gen.build_array(array_id, raw, manifest)
                compress(raw, packed)
                committed = ROOT / f"public/models/{array_id}.glb"
                self.assertTrue(
                    committed.read_bytes() == packed.read_bytes(), f"{committed} is stale: run `npm run assets`"
                )
                facts = ROOT / f"src/content/generated/{array_id}-manifest.json"
                self.assertEqual(facts.read_text(), manifest.read_text(), f"{facts} is stale: run `npm run assets`")

    def test_assets_do_not_depend_on_cpu_simd_features(self):
        # As CpuIndependenceTest does for the cochlea.
        script = (
            "import sys, tempfile, pathlib; sys.path.insert(0, sys.argv[1]);"
            "import generate_arrays as g; d = pathlib.Path(tempfile.mkdtemp());"
            "print([g.build_array(a, d / 'a.glb', d / 'a.json')['asset']['sha256'] for a in g.ARRAYS])"
        )
        outputs = []
        for disabled in ("", "X86_V4 AVX512_ICL AVX512_SPR"):
            run = subprocess.run(
                [sys.executable, "-I", "-c", script, str(Path(__file__).resolve().parent)],
                env={**os.environ, "NPY_DISABLE_CPU_FEATURES": disabled},
                capture_output=True,
                text=True,
            )
            if disabled and run.returncode != 0:
                self.skipTest("this numpy/CPU cannot disable AVX-512 dispatch")
            self.assertEqual(run.returncode, 0, run.stderr)
            outputs.append(run.stdout)
        self.assertEqual(outputs[0], outputs[1])


if __name__ == "__main__":
    unittest.main()
