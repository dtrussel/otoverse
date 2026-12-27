"""Electrode arrays in the scala tympani: each a tapered silicone body with its lead, and its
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
from .meshing import Geometry, _membrane_fraction, _merge
from .params import _pchip, p
from .spiral import Spiral

# The arrays have a version of their own: the cochlea's is written into its GLB.
ARRAY_GENERATOR_VERSION = "0.1.0"

BODY_COLOR = (0.80, 0.84, 0.88, 1.0)
CONTACT_COLOR = (0.83, 0.68, 0.30, 1.0)

PATH_STEP_DEG = 0.25  # between the points of a centre line
RING_STEP_MM = 0.1  # between the rings of a mesh along it
RING_SIDES = 32
DOME_RINGS = 8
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
    # How far its label point lies from the centre line, down and away from the axis, as a share of
    # its radius: for an array that the partition covers but for that flank, seen from the default camera.
    label_offset: float = 0.0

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
    d = _pchip((0.0, *distance.angles_deg), (at_window, *distance.values), math.degrees(t))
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
        Array("perimodiolar-array", PERIMODIOLAR_ARRAY, _perimodiolar_course, label_offset=0.5),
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
    lead = array.value("lead_length")
    outside = points[0] + lead * out / np.linalg.norm(out)
    return Path3D(np.append(-lead, s), np.vstack([outside, points]), np.append(0.0, ts))


# --------------------------------------------------------------------------
# Meshes
# --------------------------------------------------------------------------


def _lathe(path: Path3D, profile: list[list[tuple[float, float]]]) -> Geometry:
    """A closed surface round a centre line. The profile's segments, polylines of (length along the
    line, distance from it), together lead from one end of the solid to the other, outside on their
    left, or round a closed loop; vertices are not shared between segments, giving crisp edges."""
    n = RING_SIDES
    a = np.linspace(0.0, 2 * math.pi, n + 1)
    a[-1] = 0.0  # the seam: the first column again, with its own uv
    parts = []
    for seg in profile:
        rings = []
        for s, r in seg:
            tangent = path.tangent(s)
            e2 = np.array([0.0, 0.0, 1.0]) - tangent[2] * tangent
            e2 = e2 / np.linalg.norm(e2)
            e1 = np.cross(tangent, e2)
            rings.append(path.point(s) + r * (np.outer(np.cos(a), e1) + np.outer(np.sin(a), e2)))
        pos = np.vstack(rings)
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
        for i, (_, r) in enumerate(seg):
            row = normals[i * (n + 1) : (i + 1) * (n + 1)]
            if r == 0:
                row[:] = row.sum(axis=0)
            else:
                row[0] = row[-1] = row[0] + row[-1]
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
        along = np.interp([s for s, _ in seg], (path.s[0], path.s[-1]), (0.0, 1.0))
        uvs = np.column_stack([np.repeat(along, n + 1), np.tile(np.linspace(0.0, 1.0, n + 1), len(seg))])
        parts.append(Geometry(pos, normals, uvs, tri.reshape(-1)))
    return _merge(parts)


def _stations(s0: float, s1: float) -> np.ndarray:
    return np.linspace(s0, s1, max(2, int(math.ceil((s1 - s0) / RING_STEP_MM)) + 1))


def _radius(array: Array, path: Path3D, s: float) -> float:
    """The array's radius: even along the lead, then tapering evenly to the tip."""
    ends = array.value("diameter_at_window"), array.value("diameter_at_tip")
    return 0.5 * float(np.interp(s, (0.0, path.s[-1]), ends))


def _body(array: Array, path: Path3D) -> Geometry:
    """The body and its lead: a flat cut end outside the window, a round tip."""
    start, end = float(path.s[0]), float(path.s[-1])
    dome = 0.5 * array.value("diameter_at_tip")
    side = [(float(s), _radius(array, path, s)) for s in _stations(start, 0.0)]
    side += [(float(s), _radius(array, path, s)) for s in _stations(0.0, end - dome)[1:]]
    last = side[-1][1]
    for b in np.linspace(0.0, 0.5 * math.pi, DOME_RINGS + 1)[1:-1]:
        side.append((end - dome + dome * math.sin(b), last * math.cos(b)))
    return _lathe(path, [[(start, 0.0), side[0]], [*side, (end, 0.0)]])


def _contact(array: Array, path: Path3D, s: float) -> Geometry:
    """A band round the array, a contact gap outside its surface."""
    half, height = 0.5 * array.value("contact_length"), array.value("contact_height")
    inner = [(float(x), _radius(array, path, x) + p("contact_gap")) for x in _stations(s - half, s + half)]
    outer = [(x, r + height) for x, r in inner]
    return _lathe(path, [outer, [outer[-1], inner[-1]], inner[::-1], [inner[0], outer[0]]])


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------


def _label_point(array: Array, path: Path3D) -> np.ndarray:
    t = math.radians(LABEL_ANGLE_DEG)
    s = path.at_angle(t)
    flank = np.array([math.cos(t), math.sin(t), -1.0]) / math.sqrt(2.0)
    return path.point(s) + array.label_offset * _radius(array, path, s) * flank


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

    def place(s: float) -> list[float]:
        return [float(x) for x in snap(ocf_to_gltf(path.point(s))[0], 4)]

    body = mesh(array_id, _body(array, path), BODY_COLOR)
    contacts = [mesh(f"contact-{k}", _contact(array, path, s), CONTACT_COLOR) for k, s in enumerate(at, start=1)]
    glb = write_glb(
        [body, *contacts], asset_extras={"otoverse": {"generatorVersion": ARRAY_GENERATOR_VERSION}}, scene=array_id
    )
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    out_glb.write_bytes(glb)

    manifest = {
        "$comment": "GENERATED by tools/assets/generate_arrays.py. Do not edit by hand.",
        "generator": {"script": "tools/assets/generate_arrays.py", "version": ARRAY_GENERATOR_VERSION},
        "asset": {"path": f"models/{array_id}.glb", "sha256": hashlib.sha256(glb).hexdigest(), "bytes": len(glb)},
        "id": array_id,
        # The body with its lead. The label points lie inside it; the section's, on the cut.
        "meshName": body.name,
        "anchor": [float(x) for x in snap(ocf_to_gltf(_label_point(array, path))[0], 4)],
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
