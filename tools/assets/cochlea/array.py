"""Electrode arrays in the scala tympani: each a tapered silicone body, the wires in it and its
contacts, written to a GLB and a manifest of its own.

A new array is a parameter table (array_params.py) and an entry in ARRAYS, which gives the course of
its centre line. Everything else is shared.
"""

from __future__ import annotations

import functools
import hashlib
import json
import math
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from glb import Mesh, write_glb

from .array_params import LATERAL_WALL_ARRAY, PERIMODIOLAR_ARRAY, ArrayParameters, Series
from .assemble import BASAL_SECTION_DEG, ocf_to_gltf, snap
from .canal import hook_start, round_window, scala_tympani_floor, section
from .meshing import Geometry, _membrane_fraction, _merge, _vertex_normals
from .params import _pchip, p
from .spiral import Spiral

# The arrays have a version of their own: the cochlea's is written into its GLB.
ARRAY_GENERATOR_VERSION = "0.2.0"

BODY_COLOR = (0.78, 0.80, 0.83, 1.0)
METAL_COLOR = (0.85, 0.86, 0.88, 1.0)
WIRES = "wires"  # the name of their mesh

PATH_STEP_DEG = 0.25  # between the points of a centre line
RING_STEP_MM = 0.1  # between the rings of a mesh along it
RING_SIDES = 32
DOME_RINGS = 8
WIRE_SIDES = 5
WAVE_STEPS = 16  # rings to a wave
WIRE_SWING = 0.5  # of a wavy wire, round the array to either side (radians)
# Where an array is labelled, facing the default camera (which looks from about -49 deg).
LABEL_ANGLE_DEG = 290.0


# --------------------------------------------------------------------------
# Centre line
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Array:
    id: str
    parameters: ArrayParameters
    # The centre line in the section at an angle (radians, from 0): u radial, v axial. It starts at
    # the round window's centre.
    course: Callable[[Spiral, float], tuple[float, float]]

    def value(self, name: str) -> float:
        param = self.parameters[name]
        if isinstance(param, Series):
            raise TypeError(f"{name} is a series")
        return param.value

    def series(self, name: str) -> Series:
        param = self.parameters[name]
        if not isinstance(param, Series):
            raise TypeError(f"{name} is a single value")
        return param

    @property
    def deepest(self) -> float:
        """The angle of the most apical contact, in degrees."""
        if "contact_angles" in self.parameters:
            return max(self.series("contact_angles").values)
        return self.value("deepest_contact_angle")

    def lead(self, inserted: float) -> float:
        """The length drawn outside the round window's centre, for an array this long inside it."""
        if "array_length" in self.parameters:
            return self.value("array_length") - inserted
        return self.value("lead_length")

    def size(self, path: Path3D, s: float) -> tuple[float, float]:
        """The cross-section's width, and its height the way the contacts face."""
        if "section_width" in self.parameters:
            width, height = self.series("section_width"), self.series("section_height")
            x = float(path.s[-1]) - s
            return float(np.interp(x, width.from_tip_mm, width.values)), float(
                np.interp(x, height.from_tip_mm, height.values)
            )
        d = float(np.interp(s, (0.0, path.s[-1]), (self.value("diameter_at_window"), self.value("diameter_at_tip"))))
        return d, d

    def orientation(self, path: Path3D, s: float) -> float:
        """The way the contacts face, in radians: 0 to the modiolus, a quarter turn to the partition."""
        param = self.parameters["contact_orientation"]
        if isinstance(param, Series):
            ends = [path.at_angle(math.radians(a)) for a in reversed(param.angles_deg)]
            return math.radians(float(np.interp(s, ends, param.values[::-1])))
        return math.radians(param.value)

    def contacts(self, path: Path3D) -> list[tuple[float, float]]:
        """Each contact's angle (degrees) and place along the centre line, from the most apical one:
        at the angles given, or evenly spaced along the array between its two end contacts."""
        if "contact_angles" in self.parameters:
            return [(a, path.at_angle(math.radians(a))) for a in self.series("contact_angles").values]
        ends = self.deepest, self.value("most_basal_contact_angle")
        s0, s1 = (path.at_angle(math.radians(a)) for a in ends)
        places = np.linspace(s0, s1, int(self.value("contact_count")))
        return [(round(math.degrees(path.angle_at(float(s))), 1), float(s)) for s in places]


def _window_offsets(spiral: Spiral) -> tuple[float, float]:
    """The round window's centre in the section at 0 deg."""
    x, y, z = round_window(spiral).centre
    return math.hypot(x, y) - float(spiral.center_radius(0.0)), z - float(spiral.center_z(0.0))


def _height(spiral: Spiral, t: float, u: float, share: float) -> float:
    """The height v of a centre line at (t, u): ``share`` of the way from the scala tympani's floor
    to the partition from 360 deg on, and evenly from the round window's centre up to there."""

    def room(angle: float, at: float) -> tuple[float, float]:
        sec = section(spiral, angle)
        return scala_tympani_floor(sec, at), -sec.lamina

    window_u, window_v = _window_offsets(spiral)
    floor, roof = room(0.0, window_u)
    k = _pchip((0.0, 360.0), ((window_v - floor) / (roof - floor), share), math.degrees(t))
    floor, roof = room(t, u)
    return floor + k * (roof - floor)


def _lateral_wall_course(spiral: Spiral, t: float) -> tuple[float, float]:
    distance = LATERAL_WALL_ARRAY["lateral_wall_distance"]
    at_window = float(spiral.half_width(0.0)) - _window_offsets(spiral)[0]
    deepest = max(LATERAL_WALL_ARRAY["contact_angles"].values)
    far = LATERAL_WALL_ARRAY["lateral_wall_distance_deepest"].value
    d = _pchip((0.0, *distance.angles_deg, deepest), (at_window, *distance.values, far), math.degrees(t))
    u = float(spiral.half_width(t)) - d
    return u, _height(spiral, t, u, LATERAL_WALL_ARRAY["height_share"].value)


def _perimodiolar_course(spiral: Spiral, t: float) -> tuple[float, float]:
    distance = PERIMODIOLAR_ARRAY["modiolar_wall_distance"].value
    reached = PERIMODIOLAR_ARRAY["modiolar_wall_reached"].value
    w = float(spiral.half_width(t))
    # The way across, 0 at the round window's centre and 1 at that distance, which it joins smoothly.
    k = _pchip((0.0, reached, 360.0), (0.0, 1.0, 1.0), math.degrees(t))
    at_window = _window_offsets(spiral)[0]
    u = at_window + k * (distance - w - at_window)
    return u, _height(spiral, t, u, PERIMODIOLAR_ARRAY["height_share"].value)


ARRAYS = {
    a.id: a
    for a in (
        Array("lateral-wall-array", LATERAL_WALL_ARRAY, _lateral_wall_course),
        Array("perimodiolar-array", PERIMODIOLAR_ARRAY, _perimodiolar_course),
    )
}


@dataclass(frozen=True)
class Path3D:
    """A centre line by length: 0 at the round window's centre, negative along the lead."""

    s: np.ndarray
    points: np.ndarray
    angles: np.ndarray  # radians; 0 along the lead

    def point(self, s: float) -> np.ndarray:
        return np.array([np.interp(s, self.s, self.points[:, k]) for k in range(3)])

    def tangent(self, s: float) -> np.ndarray:
        h = 0.05
        d = self.point(min(s + h, self.s[-1])) - self.point(max(s - h, self.s[0]))
        return d / np.linalg.norm(d)

    def at_angle(self, t: float) -> float:
        inside = self.s >= 0
        return float(np.interp(t, self.angles[inside], self.s[inside]))

    def angle_at(self, s: float) -> float:
        return float(np.interp(s, self.s, self.angles))


@functools.lru_cache(maxsize=None)
def _path(spiral: Spiral, array_id: str) -> Path3D:
    """An array's centre line, from the end of its lead to its tip."""
    array = ARRAYS[array_id]
    # Far enough past the deepest contact for the tip, then cut to its length.
    ts = np.radians(np.arange(0.0, array.deepest + 60.0, PATH_STEP_DEG))
    points = np.array([spiral.point(t, *array.course(spiral, float(t))) for t in ts])
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    end = float(np.interp(math.radians(array.deepest), ts, s)) + array.value("tip_length")
    if not (end < s[-1]):
        raise ValueError("the array's tip reaches past its centre line")
    tip = np.array([np.interp(end, s, points[:, k]) for k in range(3)])
    keep = s < end - 1e-9
    points, ts = np.vstack([points[keep], tip]), np.append(ts[keep], np.interp(end, s, ts))
    s = np.append(s[keep], end)
    # The lead: straight on, out of the window.
    out = points[0] - points[1]
    lead = array.lead(end)
    outside = points[0] + lead * out / np.linalg.norm(out)
    return Path3D(np.append(-lead, s), np.vstack([outside, points]), np.append(0.0, ts))


# --------------------------------------------------------------------------
# Meshes
# --------------------------------------------------------------------------


def _on_surface(
    array: Array, path: Path3D, s: float, a: np.ndarray | float, out: float = 0.0, scale: float = 1.0
) -> np.ndarray:
    """Points round the array at a place along it: at the angles ``a``, a quarter turn being where
    its contacts face; ``out`` beyond its surface, or at ``scale`` of the way there from its middle.

    A cross-section as wide as it is high is a circle. The flatter it is, the flatter is its side
    away from the contacts, and the nearer to that side the centre line."""
    a = np.atleast_1d(np.asarray(a, dtype=float))
    width, height = array.size(path, s)
    flat = min(1.0, max(0.0, width / height - 1.0) / 0.36)
    sin = np.sin(a)
    x = (0.5 * width + out) * np.cos(a)
    top = ((0.5 + 0.1 * flat) * height + out) * sin
    bottom = -((0.5 - 0.1 * flat) * height + out) * np.abs(sin) ** (1.0 - 0.4 * flat)
    y = np.where(sin >= 0, top, bottom)
    tangent = path.tangent(s)
    up = np.array([0.0, 0.0, 1.0]) - tangent[2] * tangent
    up = up / np.linalg.norm(up)
    outward = np.cross(tangent, up)
    o = array.orientation(path, s)
    facing = math.sin(o) * up - math.cos(o) * outward
    across = math.sin(o) * outward + math.cos(o) * up
    return path.point(s) + scale * (np.outer(x, across) + np.outer(y, facing))


def _lathe(array: Array, path: Path3D, profile: list[list[tuple[float, float]]]) -> Geometry:
    """A closed surface round a centre line. The profile's segments, polylines of (length along the
    line, share of the way to the array's surface), together lead from one end of the solid to the
    other, outside on their left; vertices are not shared between segments, giving crisp edges."""
    n = RING_SIDES
    a = np.linspace(0.0, 2 * math.pi, n + 1)
    a[-1] = 0.0  # the seam: the first column again, with its own uv
    parts = []
    for seg in profile:
        pos = np.vstack([_on_surface(array, path, s, a, scale=k) for s, k in seg])
        tris = []
        for i in range(len(seg) - 1):
            for j in range(n):
                q, b = i * (n + 1) + j, (i + 1) * (n + 1) + j
                if seg[i][1] > 0:
                    tris.append((q, b, q + 1))
                if seg[i + 1][1] > 0:
                    tris.append((q + 1, b, b + 1))
        tri = np.array(tris)
        # Smooth normals over the segment: one per place, though the seam and a pole hold several
        # vertices there.
        normals = np.zeros_like(pos)
        face = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
        for k in range(3):
            np.add.at(normals, tri[:, k], face)
        for i, (_, share) in enumerate(seg):
            row = normals[i * (n + 1) : (i + 1) * (n + 1)]
            if share == 0:
                row[:] = row.sum(axis=0)
            else:
                row[0] = row[-1] = row[0] + row[-1]
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
        along = np.interp([s for s, _ in seg], (path.s[0], path.s[-1]), (0.0, 1.0))
        uvs = np.column_stack([np.repeat(along, n + 1), np.tile(np.linspace(0.0, 1.0, n + 1), len(seg))])
        parts.append(Geometry(pos, normals, uvs, tri.reshape(-1)))
    return _merge(parts)


def _body(array: Array, path: Path3D) -> Geometry:
    """The body: a flat cut end outside the window, a round tip."""
    start, end = float(path.s[0]), float(path.s[-1])
    dome = 0.5 * array.size(path, end)[1]
    stations = np.linspace(start, end - dome, int(math.ceil((end - dome - start) / RING_STEP_MM)) + 1)
    side = [(float(s), 1.0) for s in stations]
    for b in np.linspace(0.0, 0.5 * math.pi, DOME_RINGS + 1)[1:-1]:
        side.append((end - dome + dome * math.sin(b), math.cos(b)))
    return _lathe(array, path, [[(start, 0.0), side[0]], [*side, (end, 0.0)]])


def _plate(array: Array, path: Path3D, s: float, towards: float, half_angle: float, oval: bool) -> Geometry:
    """A thin plate that follows the array's surface, a contact gap outside it: ``contact_length``
    long, reaching ``half_angle`` round the array to either side of the angle ``towards``."""
    half = 0.5 * array.value("contact_length")
    rows = 10 if oval else max(2, int(math.ceil(2 * half / RING_STEP_MM)))
    cols = max(10, int(math.ceil(2 * half_angle / (2 * math.pi / RING_SIDES))))
    v, w = np.meshgrid(np.linspace(-1, 1, rows + 1), np.linspace(-1, 1, cols + 1), indexing="ij")
    if oval:  # the square onto the disc
        v, w = v * np.sqrt(1 - w * w / 2), w * np.sqrt(1 - v * v / 2)
    v, w = v.reshape(-1), w.reshape(-1)

    def face(out: float) -> np.ndarray:
        return np.vstack([_on_surface(array, path, s + half * x, towards + half_angle * y, out) for x, y in zip(v, w)])

    gap = p("contact_gap")
    inner, outer = face(gap), face(gap + array.value("contact_height"))
    at = np.arange(len(v)).reshape(rows + 1, cols + 1)
    q, r, below, beside = (x.reshape(-1) for x in (at[:-1, :-1], at[1:, 1:], at[1:, :-1], at[:-1, 1:]))
    # Each cell cut along the shorter way at the disc's corners, so no triangle there is flat.
    turn = ((v[q] * w[q]) > 0) & oval
    tris = np.where(
        turn[:, None],
        np.column_stack([q, below, beside, beside, below, r]),
        np.column_stack([q, below, r, q, r, beside]),
    ).reshape(-1, 3)
    # Round the edge, from the inner face to the outer one.
    edge = np.concatenate([at[0, :-1], at[:-1, -1], at[-1, :0:-1], at[:0:-1, 0]])
    m = len(edge)
    k = np.arange(m)
    n = (k + 1) % m
    rim = np.concatenate([np.column_stack([k, m + k, n]), np.column_stack([n, m + k, m + n])])
    uv = 0.5 + 0.5 * np.column_stack([v, w])
    parts = []
    for pos, tri, uvs in (
        (outer, tris, uv),
        (inner, tris[:, ::-1], uv),
        (np.vstack([inner[edge], outer[edge]]), rim, np.vstack([uv[edge], uv[edge]])),
    ):
        parts.append(Geometry(pos, _vertex_normals(pos, tri), uvs, tri.reshape(-1)))
    return _merge(parts)


def _contact(array: Array, path: Path3D, number: int, s: float) -> Geometry:
    """A half band facing one way, or oval plates: one, or a pair on opposite sides."""
    front, back = 0.5 * math.pi, 1.5 * math.pi
    if "contact_span" in array.parameters:
        return _plate(array, path, s, front, 0.5 * math.radians(array.value("contact_span")), oval=False)
    half_angle = math.asin(array.value("contact_width") / array.size(path, s)[0])
    sides = (front,) if number <= array.value("single_contacts") else (front, back)
    return _merge([_plate(array, path, s, side, half_angle, oval=True) for side in sides])


def _wires(array: Array, path: Path3D, contacts: list[float]) -> Geometry:
    """A wire from the cut end to under each contact, side by side in the body; wavy if the array
    has a ``wire_wave``, neighbours in opposite phase."""
    r = 0.5 * array.value("wire_diameter")
    wave = array.value("wire_wave") if "wire_wave" in array.parameters else None
    count = len(contacts)
    parts = []
    for k, end in enumerate(contacts):
        start = float(path.s[0]) + RING_STEP_MM
        n = int(math.ceil((end - start) / (wave / WAVE_STEPS if wave else 2 * RING_STEP_MM))) + 1
        # Its place round the array, so that the way to the contact, a quarter turn, is the short one.
        place = (2 * math.pi * ((k * 5 % count) / count) + math.pi / 2) % (2 * math.pi) - math.pi / 2
        points = []
        for s in np.linspace(start, end, n):
            # Over the last 0.8 mm, to just under the contact.
            near = 1.0 - min(1.0, (end - s) / 0.8)
            near = near * near * (3 - 2 * near)
            swing = WIRE_SWING * math.sin(2 * math.pi * s / wave + k * math.pi) if wave else 0.0
            a = place + swing
            a += near * (0.5 * math.pi - a)
            share = (0.5, 0.66)[k % 2]
            scale = share + near * (0.85 - share)
            points.append(_on_surface(array, path, float(s), a, scale=scale)[0])
        parts.append(_tube(np.array(points), r))
    return _merge(parts)


def _tube(points: np.ndarray, r: float) -> Geometry:
    """A closed round tube along a polyline."""
    n, m = len(points), WIRE_SIDES
    tangents = np.gradient(points, axis=0)
    tangents /= np.linalg.norm(tangents, axis=1, keepdims=True)
    e1 = np.cross(tangents[0], [0.0, 0.0, 1.0])
    rings, a = [], np.linspace(0.0, 2 * math.pi, m, endpoint=False)
    for point, tangent in zip(points, tangents):
        e1 = e1 - (e1 @ tangent) * tangent  # carried along without twist
        e1 = e1 / np.linalg.norm(e1)
        rings.append(point + r * (np.outer(np.cos(a), e1) + np.outer(np.sin(a), np.cross(tangent, e1))))
    pos = np.vstack([*rings, points[:1], points[-1:]])
    j = np.arange(m)
    q = (np.arange(n - 1)[:, None] * m + j).reshape(-1)
    b = (np.arange(n - 1)[:, None] * m + (j + 1) % m).reshape(-1)
    last = (n - 1) * m
    tris = np.concatenate(
        [
            np.column_stack([q, b, q + m]),
            np.column_stack([b, b + m, q + m]),
            np.column_stack([np.full(m, n * m), (j + 1) % m, j]),
            np.column_stack([np.full(m, n * m + 1), last + j, last + (j + 1) % m]),
        ]
    )
    return Geometry(pos, _vertex_normals(pos, tris), np.zeros((len(pos), 2)), tris.reshape(-1))


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------


def _bounds(pos: np.ndarray) -> dict:
    return {
        "min": [round(float(v), 4) for v in pos.min(axis=0)],
        "max": [round(float(v), 4) for v in pos.max(axis=0)],
    }


def _derived(spiral: Spiral, path: Path3D, contacts: list[tuple[float, float]]) -> dict:
    """Metrics of the drawn array (model outputs, not measurements)."""

    def to_walls(deg: float) -> tuple[float, float]:
        """From the centre line, radially, to the scala's lateral and modiolar walls at their widest."""
        x, y, _ = path.point(path.at_angle(math.radians(deg)))
        lateral = float(spiral.lateral_radius(math.radians(deg))) - math.hypot(x, y)
        return lateral, 2 * float(spiral.half_width(math.radians(deg))) - lateral

    angles, at = zip(*contacts)
    spacing = -np.diff(at)
    return {
        "insertedLength_mm": round(float(path.s[-1]), 2),
        "endContactsLength_mm": round(at[0] - at[-1], 2),
        "contactSpacingMin_mm": round(float(spacing.min()), 2),
        "contactSpacingMean_mm": round(float(spacing.mean()), 2),
        "contactSpacingMax_mm": round(float(spacing.max()), 2),
        "lateralWallDistance90_mm": round(to_walls(90.0)[0], 2),
        "lateralWallDistance360_mm": round(to_walls(360.0)[0], 2),
        "meanContactToModiolarWallRadial_mm": round(float(np.mean([to_walls(a)[1] for a in angles])), 2),
    }


def build_array(array_id: str, out_glb: Path, out_manifest: Path) -> dict:
    array = ARRAYS[array_id]
    spiral = Spiral.from_parameters()
    path = _path(spiral, array_id)
    places = array.contacts(path)
    angles, at = zip(*places)
    t_part = math.radians(p("angular_length") - p("helicotrema_extent"))
    fractions = _membrane_fraction(spiral, np.radians(angles), (hook_start(spiral), t_part))

    def mesh(name: str, geo: Geometry, color: tuple[float, float, float, float]) -> Mesh:
        # Snapped like the cochlea, so the bytes do not depend on the CPU (assemble.build).
        return Mesh(
            name,
            snap(ocf_to_gltf(geo.positions), 4),
            snap(ocf_to_gltf(geo.normals), 5),
            snap(geo.uvs, 6),
            geo.indices.astype(np.uint32),
            color,
        )

    def rounded(point: np.ndarray) -> list[float]:
        return [float(x) for x in snap(ocf_to_gltf(point)[0], 4)]

    def place(s: float) -> list[float]:
        return rounded(path.point(s))

    def plate(s: float) -> list[float]:
        out = p("contact_gap") + array.value("contact_height")
        return rounded(_on_surface(array, path, s, 0.5 * math.pi, out)[0])

    body = mesh(array_id, _body(array, path), BODY_COLOR)
    wires = mesh(WIRES, _wires(array, path, list(at)), METAL_COLOR)
    contacts = [mesh(f"contact-{k}", _contact(array, path, k, s), METAL_COLOR) for k, s in enumerate(at, start=1)]
    glb = write_glb(
        [body, wires, *contacts],
        asset_extras={"otoverse": {"generatorVersion": ARRAY_GENERATOR_VERSION}},
        scene=array_id,
    )
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    out_glb.write_bytes(glb)

    manifest = {
        "$comment": "GENERATED by tools/assets/generate_arrays.py. Do not edit by hand.",
        "generator": {"script": "tools/assets/generate_arrays.py", "version": ARRAY_GENERATOR_VERSION},
        "asset": {"path": f"models/{array_id}.glb", "sha256": hashlib.sha256(glb).hexdigest(), "bytes": len(glb)},
        "id": array_id,
        # The silicone body. The label points lie on its centre line; the section's, on the cut.
        "meshName": body.name,
        "anchor": place(path.at_angle(math.radians(LABEL_ANGLE_DEG))),
        "sectionAnchor": place(path.at_angle(math.radians(BASAL_SECTION_DEG))),
        # Of the body and the contacts together.
        "bounds": _bounds(np.vstack([m.positions for m in (body, *contacts)])),
        # Numbered from the apex.
        "contacts": [
            {
                "number": k,
                "meshName": contacts[k - 1].name,
                "angle_deg": angle,
                # On the array's centre line.
                "position": place(s),
                # The middle of its plate, or of the one facing the modiolus if it is a pair.
                "platePosition": plate(s),
                # By length along the middle of the basilar membrane, from its basal end (0) to its
                # apical one (1), like uv.x of the cochlea's basilar membrane.
                "basilarMembraneFraction": round(float(fraction), 5),
            }
            for k, (angle, s, fraction) in enumerate(zip(angles, at, fractions), start=1)
        ],
        "parameters": {
            k: {f: v for f, v in asdict(param).items() if v is not None} for k, param in array.parameters.items()
        },
        "derived": _derived(spiral, path, places),
    }
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
