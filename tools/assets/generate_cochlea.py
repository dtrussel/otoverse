#!/usr/bin/env python3
"""Procedural, research-informed model of the human cochlea.

Generates ``cochlea.glb`` (one named mesh per anatomical structure) and a JSON
manifest (anchor points, parameters, derived metrics, provenance) consumed by
the web application.

Coordinate frame ("Otoverse Cochlear Frame", OCF), see docs/architecture.md:
  * units: millimetres
  * +z: along the modiolar axis, from base towards the apex/helicotrema
  * origin: on the modiolar axis, at the height of the basal-turn canal centre
  * angle 0 (the +x axis): the basal end of the canal, at the round window
  * angles increase counter-clockwise when looking down +z (from apex to base
    the spiral is seen clockwise). Chirality is illustrative, see docs.
This follows the conventions of the consensus cochlear coordinate system
(Verbist et al., 2010: z through the modiolus, angular depth measured from the
round window) but the origin is our own choice.

glTF is Y-up, so OCF (x, y, z) is written as glTF (x, z, -y), a proper
rotation (no mirroring).

Cross-sections are defined in the meridional (radial / axial) plane, the plane
of a classic mid-modiolar section: ``u`` points radially away from the
modiolus, ``v`` points along +z.

Every parameter below is tagged as ``sourced`` (a cited literature value),
``qualitative`` (a well-established trend, magnitude chosen by us) or
``illustrative`` (chosen for a plausible, legible visual). Do not present
illustrative values as anatomy.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Mesh, write_glb  # noqa: E402

GENERATOR_VERSION = "0.1.0"


@dataclass(frozen=True)
class Param:
    value: float
    unit: str
    status: str  # "sourced" | "qualitative" | "illustrative"
    note: str


PARAMETERS: dict[str, Param] = {
    "basal_turn_diameter": Param(
        9.23,
        "mm",
        "sourced",
        "Mean distance A (round window through the modiolar axis to the opposite "
        "lateral wall), 9.23 mm (SD 0.53, range 7.9-10.8). Escude et al. 2006. "
        "Modelled here as lateral-wall radius at 0 deg plus at 180 deg.",
    ),
    "angular_length": Param(
        929.0,
        "deg",
        "sourced",
        "Mean number of turns 2.6 (929 deg; range 774-1037 deg), corrosion casts. "
        "Erixon et al. 2009.",
    ),
    "apex_lateral_radius": Param(
        1.0, "mm", "illustrative", "Lateral-wall radius at the apex; sets the spiral's taper."
    ),
    "canal_half_width_base": Param(
        0.95, "mm", "illustrative", "Half radial width of the cochlear canal at the base."
    ),
    "canal_half_width_apex": Param(
        0.45, "mm", "illustrative", "Half radial width of the cochlear canal at the apex."
    ),
    "canal_aspect": Param(
        0.85, "ratio", "illustrative", "Canal half-height / half-width (elliptical section)."
    ),
    "centerline_rise": Param(
        3.0,
        "mm",
        "illustrative",
        "Axial rise of the canal centre from base to apex. Overall height of the "
        "model (~4.3 mm) is of the order reported for micro-CT specimens.",
    ),
    "rise_exponent": Param(
        1.25, "-", "illustrative", ">1 keeps the basal turn flatter than the apical turns."
    ),
    "osl_fraction_base": Param(
        0.55,
        "ratio",
        "qualitative",
        "Fraction of canal width spanned by the osseous spiral lamina at the base. "
        "The basilar membrane widens from base to apex (qualitative trend).",
    ),
    "osl_fraction_apex": Param(
        0.25, "ratio", "qualitative", "Fraction of canal width spanned by the lamina at the apex."
    ),
    "reissner_height": Param(
        0.55,
        "ratio",
        "illustrative",
        "Where Reissner's membrane meets the lateral wall, as a fraction of the "
        "upper half-height of the canal.",
    ),
    "helicotrema_extent": Param(
        25.0,
        "deg",
        "illustrative",
        "Apical angular segment beyond the end of the cochlear partition where "
        "scala vestibuli and scala tympani communicate.",
    ),
    "partition_thickness": Param(
        0.04, "mm", "illustrative", "Rendering thickness of the lamina / basilar membrane plates."
    ),
}

ANGULAR_STEP_DEG = 2.5
ARC_SAMPLES = 24


def p(name: str) -> float:
    return PARAMETERS[name].value


# --------------------------------------------------------------------------
# Spiral model
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Spiral:
    """Logarithmic lateral-wall spiral R(t) = c * exp(-b t), t in radians."""

    c: float
    b: float
    theta_max: float

    @staticmethod
    def fit(diameter_a: float, theta_max: float, apex_radius: float) -> Spiral:
        # Solve c * (1 + e^{-b pi}) = A and c * e^{-b theta_max} = r_apex for b.
        def residual(b: float) -> float:
            return apex_radius * math.exp(b * theta_max) * (1 + math.exp(-b * math.pi)) - diameter_a

        lo, hi = 1e-6, 2.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if residual(mid) > 0:
                hi = mid
            else:
                lo = mid
        b = 0.5 * (lo + hi)
        c = apex_radius * math.exp(b * theta_max)
        return Spiral(c=c, b=b, theta_max=theta_max)

    def lateral_radius(self, t: np.ndarray | float) -> np.ndarray | float:
        return self.c * np.exp(-self.b * np.asarray(t))

    def fraction(self, t: np.ndarray | float) -> np.ndarray:
        return np.clip(np.asarray(t) / self.theta_max, 0.0, 1.0)

    def half_width(self, t: np.ndarray | float) -> np.ndarray:
        s = self.fraction(t)
        w = p("canal_half_width_base") + (p("canal_half_width_apex") - p("canal_half_width_base")) * s
        return np.minimum(w, 0.42 * self.lateral_radius(t))

    def half_height(self, t: np.ndarray | float) -> np.ndarray:
        return p("canal_aspect") * self.half_width(t)

    def center_radius(self, t: np.ndarray | float) -> np.ndarray:
        return self.lateral_radius(t) - self.half_width(t)

    def center_z(self, t: np.ndarray | float) -> np.ndarray:
        s = self.fraction(t)
        return p("centerline_rise") * s ** p("rise_exponent")

    def osl_fraction(self, t: np.ndarray | float) -> np.ndarray:
        s = self.fraction(t)
        return p("osl_fraction_base") + (p("osl_fraction_apex") - p("osl_fraction_base")) * s

    def point(self, t: float, u: float, v: float) -> np.ndarray:
        """OCF point at angle t with in-section offsets (u radial, v axial)."""
        r = float(self.center_radius(t)) + u
        return np.array([r * math.cos(t), r * math.sin(t), float(self.center_z(t)) + v])


# --------------------------------------------------------------------------
# Cross-section profiles, in units of (half_width, half_height) at angle t.
# A profile is a list of segments; each segment is a polyline. Vertices are not
# shared between segments, giving crisp edges where segments meet.
# --------------------------------------------------------------------------

Profile = list[list[tuple[float, float]]]


def _arc(a0: float, a1: float, n: int, w: float, h: float) -> list[tuple[float, float]]:
    return [(w * math.cos(a), h * math.sin(a)) for a in np.linspace(a0, a1, n)]


def profile_scala_tympani(spiral: Spiral, t: float) -> Profile:
    w, h = float(spiral.half_width(t)), float(spiral.half_height(t))
    g = p("partition_thickness") / 2
    arc = _arc(math.pi, 2 * math.pi, ARC_SAMPLES, w, h)
    arc = [(u, min(v, -g)) for u, v in arc]
    return [arc, [arc[-1], arc[0]]]


def _reissner_lateral(spiral: Spiral, t: float) -> tuple[float, float, float]:
    w, h = float(spiral.half_width(t)), float(spiral.half_height(t))
    phi = math.asin(p("reissner_height"))
    return w * math.cos(phi), h * math.sin(phi), phi


def _limbus_u(spiral: Spiral, t: float) -> float:
    w = float(spiral.half_width(t))
    return -w + 2 * w * float(spiral.osl_fraction(t))


def profile_scala_vestibuli(spiral: Spiral, t: float) -> Profile:
    w, h = float(spiral.half_width(t)), float(spiral.half_height(t))
    g = p("partition_thickness") / 2
    ru, rv, phi = _reissner_lateral(spiral, t)
    arc = _arc(phi, math.pi, ARC_SAMPLES, w, h)
    arc[-1] = (arc[-1][0], g)
    limbus = (_limbus_u(spiral, t), g)
    return [arc, [arc[-1], limbus], [limbus, (ru, rv)]]


def profile_scala_media(spiral: Spiral, t: float) -> Profile:
    w, h = float(spiral.half_width(t)), float(spiral.half_height(t))
    g = p("partition_thickness") / 2
    ru, rv, phi = _reissner_lateral(spiral, t)
    inset = 0.97
    stria = [(inset * u, max(inset * v, g)) for u, v in _arc(0.0, phi, 10, w, h)]
    limbus = (_limbus_u(spiral, t) + 0.02, g)
    return [[limbus, stria[0]], stria, [stria[-1], limbus]]


def _plate(u0: float, u1: float, thickness: float) -> Profile:
    g = thickness / 2
    a, b, c, d = (u0, -g), (u1, -g), (u1, g), (u0, g)
    return [[a, b], [b, c], [c, d], [d, a]]


def profile_osl(spiral: Spiral, t: float) -> Profile:
    w = float(spiral.half_width(t))
    return _plate(-w * 0.995, _limbus_u(spiral, t), p("partition_thickness"))


def profile_basilar_membrane(spiral: Spiral, t: float) -> Profile:
    w = float(spiral.half_width(t))
    return _plate(_limbus_u(spiral, t), w * 0.995, p("partition_thickness") * 0.75)


def profile_full(spiral: Spiral, t: float) -> Profile:
    w, h = float(spiral.half_width(t)), float(spiral.half_height(t))
    return [_arc(0.0, 2 * math.pi, 2 * ARC_SAMPLES, w, h)]


def profile_round_window(spiral: Spiral, t: float) -> Profile:
    # A slightly smaller copy of the scala tympani section.
    return [[(0.88 * u, 0.88 * v) for u, v in seg] for seg in profile_scala_tympani(spiral, 0.0)]


# --------------------------------------------------------------------------
# Mesh construction
# --------------------------------------------------------------------------


@dataclass
class Geometry:
    positions: np.ndarray
    normals: np.ndarray
    uvs: np.ndarray
    indices: np.ndarray


def _orient(tris: list[tuple[int, int, int]], pos: np.ndarray, outward: np.ndarray) -> np.ndarray:
    """Wind each triangle so its normal agrees with the supplied outward hint."""
    t = np.asarray(tris, dtype=np.int64)
    n = np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]])
    flip = np.einsum("ij,ij->i", n, outward) < 0
    t[flip] = t[flip][:, [0, 2, 1]]
    return t


def _vertex_normals(pos: np.ndarray, tris: np.ndarray) -> np.ndarray:
    n = np.cross(pos[tris[:, 1]] - pos[tris[:, 0]], pos[tris[:, 2]] - pos[tris[:, 0]])
    acc = np.zeros_like(pos)
    for k in range(3):
        np.add.at(acc, tris[:, k], n)
    length = np.linalg.norm(acc, axis=1, keepdims=True)
    return acc / np.where(length == 0, 1, length)


def sweep(spiral: Spiral, profile_fn, t0: float, t1: float, caps: bool = True) -> Geometry:
    """Sweep a (possibly angle-dependent) profile along the spiral from t0 to t1."""
    steps = max(2, int(math.ceil(math.degrees(t1 - t0) / ANGULAR_STEP_DEG)) + 1)
    ts = np.linspace(t0, t1, steps)

    centers = np.array([spiral.point(t, 0.0, 0.0) for t in ts])
    seglen = np.linalg.norm(np.diff(centers, axis=0), axis=1)
    arclen = np.concatenate([[0.0], np.cumsum(seglen)])
    along = arclen / arclen[-1]

    profiles = [profile_fn(spiral, t) for t in ts]
    seg_sizes = [len(seg) for seg in profiles[0]]
    ring = sum(seg_sizes)

    pos = np.zeros((steps * ring, 3))
    uvs = np.zeros((steps * ring, 2))
    out_hint_v = np.zeros((steps * ring, 3))
    for i, (t, prof) in enumerate(zip(ts, profiles)):
        cu = np.mean([u for seg in prof for u, _ in seg])
        cv = np.mean([v for seg in prof for _, v in seg])
        er = np.array([math.cos(t), math.sin(t), 0.0])
        ez = np.array([0.0, 0.0, 1.0])
        k = i * ring
        flat = [pt for seg in prof for pt in seg]
        perim = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(np.array(flat), axis=0), axis=1))])
        perim = perim / (perim[-1] or 1.0)
        for j, (u, v) in enumerate(flat):
            pos[k + j] = spiral.point(t, u, v)
            uvs[k + j] = (along[i], perim[j])
            out_hint_v[k + j] = (u - cu) * er + (v - cv) * ez

    tris: list[tuple[int, int, int]] = []
    hints: list[np.ndarray] = []
    for i in range(steps - 1):
        offset = 0
        for size in seg_sizes:
            for j in range(size - 1):
                a = i * ring + offset + j
                b, c, d = a + 1, a + ring, a + ring + 1
                tris += [(a, c, b), (b, c, d)]
                hint = out_hint_v[a] + out_hint_v[b]
                hints += [hint, hint]
            offset += size
    strip = _orient(tris, pos, np.asarray(hints))
    all_pos, all_uv, all_tris = [pos], [uvs], [strip]
    base = len(pos)

    if caps:
        for i, sign in ((0, -1.0), (steps - 1, 1.0)):
            ring_pts = []
            seen: list[np.ndarray] = []
            for seg in profiles[i]:
                for u, v in seg:
                    pt = spiral.point(ts[i], u, v)
                    if not any(np.allclose(pt, s) for s in seen[-1:]):
                        ring_pts.append(pt)
                        seen.append(pt)
            if np.allclose(ring_pts[0], ring_pts[-1]):
                ring_pts.pop()
            ring_arr = np.array(ring_pts)
            center = ring_arr.mean(axis=0)
            tangent = centers[min(i + 1, steps - 1)] - centers[max(i - 1, 0)]
            tangent = sign * tangent / np.linalg.norm(tangent)
            cap_pos = np.vstack([center, ring_arr])
            n = len(ring_arr)
            cap_tris = [(base, base + 1 + j, base + 1 + (j + 1) % n) for j in range(n)]
            local = np.vstack(all_pos + [cap_pos])
            oriented = _orient(cap_tris, local, np.tile(tangent, (n, 1)))
            all_pos.append(cap_pos)
            all_uv.append(np.tile([along[i], 0.5], (n + 1, 1)))
            all_tris.append(oriented)
            base += n + 1

    positions = np.vstack(all_pos)
    indices = np.vstack(all_tris)
    # Caps get flat normals (their own vertices); strips get smooth normals.
    normals = _vertex_normals(positions, indices)
    return Geometry(positions, normals, np.vstack(all_uv), indices.reshape(-1))


def lathe_modiolus(spiral: Spiral, t_end: float) -> Geometry:
    """Tapered core whose radius always clears the canal's inner wall."""
    ts = np.radians(np.arange(0.0, math.degrees(t_end) + 0.1, 1.0))
    inner = spiral.center_radius(ts) - spiral.half_width(ts)
    zc, hh = spiral.center_z(ts), spiral.half_height(ts)
    z_bottom = float(zc[0] - hh[0] - 0.4)
    z_top = float(zc[-1])
    zs = np.linspace(z_bottom, z_top, 48)
    radii = []
    for z in zs:
        covering = (z >= zc - hh - 0.15) & (z <= zc + hh + 0.15)
        limit = inner[covering].min() if covering.any() else inner[0]
        radii.append(max(0.18, min(1.25, 0.8 * limit)))
    radii = np.convolve(np.pad(radii, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    radii[-1] = 0.12  # rounded tip

    seg = 48
    angles = np.linspace(0, 2 * math.pi, seg + 1)
    pos, uvs = [], []
    for k, (z, r) in enumerate(zip(zs, radii)):
        for a in angles:
            pos.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((k / (len(zs) - 1), a / (2 * math.pi)))
    pos_arr = np.array(pos)
    tris, hints = [], []
    ring = seg + 1
    for k in range(len(zs) - 1):
        for j in range(seg):
            a = k * ring + j
            tris += [(a, a + ring, a + 1), (a + 1, a + ring, a + ring + 1)]
            mid = pos_arr[a] * np.array([1, 1, 0])
            hints += [mid, mid]
    strip = _orient(tris, pos_arr, np.asarray(hints))
    # Bottom and tip caps close the surface (section caps and picking need it watertight).
    base = len(pos_arr)
    top_ring = (len(zs) - 1) * ring
    centres = np.array([[0.0, 0.0, z_bottom], [0.0, 0.0, z_top]])
    bottom_cap = [(base, j, j + 1) for j in range(seg)]
    top_cap = [(base + 1, top_ring + j, top_ring + j + 1) for j in range(seg)]
    all_pos = np.vstack([pos_arr, centres])
    bottom_o = _orient(bottom_cap, all_pos, np.tile([0, 0, -1.0], (seg, 1)))
    top_o = _orient(top_cap, all_pos, np.tile([0, 0, 1.0], (seg, 1)))
    indices = np.vstack([strip, bottom_o, top_o])
    all_uv = np.vstack([np.array(uvs), [[0.0, 0.5], [1.0, 0.5]]])
    return Geometry(all_pos, _vertex_normals(all_pos, indices), all_uv, indices.reshape(-1))


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------


def ocf_to_gltf(points: np.ndarray) -> np.ndarray:
    points = np.atleast_2d(points)
    return np.column_stack([points[:, 0], points[:, 2], -points[:, 1]])


STRUCTURE_COLORS = {
    "scala-tympani": (0.42, 0.62, 0.86, 1.0),
    "scala-vestibuli": (0.90, 0.66, 0.45, 1.0),
    "scala-media": (0.36, 0.78, 0.70, 1.0),
    "basilar-membrane": (0.93, 0.42, 0.45, 1.0),
    "osseous-spiral-lamina": (0.93, 0.89, 0.80, 1.0),
    "modiolus": (0.86, 0.82, 0.74, 1.0),
    "helicotrema": (0.70, 0.60, 0.90, 1.0),
    "round-window": (0.75, 0.50, 0.85, 1.0),
}


# Labels of the canal structures: in-section offsets (u, v as fractions of the half width and
# half height) and the angle of the ordinary label. Illustrative: chosen for legibility.
CANAL_LABEL_OFFSETS = {
    "scala-tympani": (0.0, -1.0),
    "scala-vestibuli": (-0.2, 1.0),
    "scala-media": (0.6, 0.25),
    "basilar-membrane": (0.6, 0.0),
    "osseous-spiral-lamina": (-0.6, 0.0),
}
CANAL_LABEL_ANGLES_DEG = {
    "scala-tympani": 200.0,
    "scala-vestibuli": 150.0,
    "scala-media": 60.0,
    "basilar-membrane": 250.0,
    "osseous-spiral-lamina": 320.0,
}

# Mid-modiolar section: a plane containing the modiolar axis at azimuth SECTION_AZIMUTH_DEG, so
# the canal is cut at that angle + k·180°. The viewer clips the half from that azimuth to +180°
# and keeps the round window and the helicotrema. A viewing choice, not a geometry parameter
# (illustrative). Not exactly 0°: the canal's basal end cap lies
# at 0° and a coplanar surface breaks the stencil-drawn cut faces.
SECTION_AZIMUTH_DEG = 5.0
# Where each cut structure is labelled on the cut face, spread over turns so labels don't overlap;
# the others are not cut and keep their anchor.
SECTION_LABEL_ANGLES_DEG = {
    "scala-tympani": 185.0,
    "scala-vestibuli": 185.0,
    "scala-media": 185.0,
    "basilar-membrane": 545.0,
    "osseous-spiral-lamina": 365.0,
}
SECTIONED = tuple(SECTION_LABEL_ANGLES_DEG)


def section_plane() -> dict:
    """glTF plane {normal, constant}: points with normal · p + constant < 0 are clipped."""
    phi = math.radians(SECTION_AZIMUTH_DEG)
    # OCF normal (sin φ, -cos φ, 0): perpendicular to the azimuth, pointing to the kept half.
    normal = ocf_to_gltf(np.array([math.sin(phi), -math.cos(phi), 0.0]))[0]
    return {"normal": [float(x) for x in snap(normal, 6)], "constant": 0.0}


def snap(values: np.ndarray, decimals: int) -> np.ndarray:
    """Rounds to a fixed grid; `+ 0.0` turns -0.0 into 0.0, which differ in their bytes."""
    return np.round(values, decimals) + 0.0


def build(out_glb: Path, out_manifest: Path) -> dict:
    theta_max = math.radians(p("angular_length"))
    spiral = Spiral.fit(p("basal_turn_diameter"), theta_max, p("apex_lateral_radius"))
    t_part = theta_max - math.radians(p("helicotrema_extent"))
    deg = math.radians

    geometries: dict[str, Geometry] = {
        "scala-tympani": sweep(spiral, profile_scala_tympani, 0.0, t_part),
        "scala-vestibuli": sweep(spiral, profile_scala_vestibuli, 0.0, t_part),
        "scala-media": sweep(spiral, profile_scala_media, deg(3.0), t_part - deg(4.0)),
        "basilar-membrane": sweep(spiral, profile_basilar_membrane, 0.0, t_part),
        "osseous-spiral-lamina": sweep(spiral, profile_osl, 0.0, t_part),
        "helicotrema": sweep(spiral, profile_full, t_part, theta_max),
        "round-window": sweep(spiral, profile_round_window, -deg(2.0), -deg(0.6)),
        "modiolus": lathe_modiolus(spiral, t_part),
    }

    def anchor(t_deg: float, u: float, v: float) -> list[float]:
        pt = spiral.point(deg(t_deg), u, v)
        return [float(x) for x in snap(ocf_to_gltf(pt)[0], 4)]

    def wh(t_deg: float) -> tuple[float, float]:
        t = deg(t_deg)
        return float(spiral.half_width(t)), float(spiral.half_height(t))

    def canal_anchor(name: str, t_deg: float) -> list[float]:
        """The label point of a canal structure at angle t, from its in-section offsets."""
        u_frac, v_frac = CANAL_LABEL_OFFSETS[name]
        w, h = wh(t_deg)
        return anchor(t_deg, u_frac * w, v_frac * h)

    t_hel = math.degrees((t_part + theta_max) / 2)
    _, h_hel = wh(t_hel)
    anchors = {
        **{name: canal_anchor(name, t) for name, t in CANAL_LABEL_ANGLES_DEG.items()},
        "helicotrema": anchor(t_hel, 0.0, h_hel),
        "round-window": anchor(-1.3, 0.0, -0.5 * wh(0)[1]),
        "modiolus": [0.0, round(float(spiral.center_z(t_part)) * 0.55, 4), 0.0],
    }
    # Same in-section offsets, moved to where the canal crosses the section plane.
    section_anchors = {
        **anchors,
        **{name: canal_anchor(name, t) for name, t in SECTION_LABEL_ANGLES_DEG.items()},
    }

    meshes = []
    structures = []
    for name, geo in geometries.items():
        # Snap to a fixed grid so that numpy's CPU-specific SIMD kernels (last-bit differences in
        # trig) cannot change the bytes: 0.1 µm for positions, far below the model's accuracy.
        pos = snap(ocf_to_gltf(geo.positions), 4)
        nrm = snap(ocf_to_gltf(geo.normals), 5)
        uvs = snap(geo.uvs, 6)
        meshes.append(Mesh(name, pos, nrm, uvs, geo.indices.astype(np.uint32), STRUCTURE_COLORS[name]))
        structures.append(
            {
                "id": name,
                "meshName": name,
                "anchor": anchors[name],
                "sectionAnchor": section_anchors[name],
                "bounds": {
                    "min": [round(float(v), 4) for v in pos.min(axis=0)],
                    "max": [round(float(v), 4) for v in pos.max(axis=0)],
                },
                "triangles": int(len(geo.indices) // 3),
            }
        )

    # Derived metrics (model outputs, NOT literature values).
    ts = np.linspace(0.0, t_part, 4000)
    lateral = np.array(
        [[float(spiral.lateral_radius(t)) * math.cos(t), float(spiral.lateral_radius(t)) * math.sin(t), float(spiral.center_z(t))] for t in ts]
    )
    bm_mid = np.array(
        [spiral.point(t, 0.5 * (_limbus_u(spiral, t) + float(spiral.half_width(t))), 0.0) for t in ts]
    )
    all_points = np.vstack([g.positions for g in geometries.values()])
    derived = {
        "spiralCoefficientC_mm": round(spiral.c, 4),
        "spiralDecayB_perRad": round(spiral.b, 5),
        "turns": round(p("angular_length") / 360.0, 3),
        "basalTurnDiameterModel_mm": round(float(spiral.lateral_radius(0.0) + spiral.lateral_radius(math.pi)), 3),
        "lateralWallLengthToHelicotrema_mm": round(float(np.linalg.norm(np.diff(lateral, axis=0), axis=1).sum()), 2),
        "basilarMembraneLength_mm": round(float(np.linalg.norm(np.diff(bm_mid, axis=0), axis=1).sum()), 2),
        "modelHeight_mm": round(float(all_points[:, 2].max() - all_points[:, 2].min()), 2),
        "partitionAngularLength_deg": round(math.degrees(t_part), 1),
    }

    glb = write_glb(meshes, asset_extras={"otoverse": {"generatorVersion": GENERATOR_VERSION}})
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    out_glb.write_bytes(glb)

    manifest = {
        "$comment": "GENERATED by tools/assets/generate_cochlea.py. Do not edit by hand.",
        "generator": {"script": "tools/assets/generate_cochlea.py", "version": GENERATOR_VERSION},
        "asset": {"path": "models/cochlea.glb", "sha256": hashlib.sha256(glb).hexdigest(), "bytes": len(glb)},
        "frame": {
            "name": "Otoverse Cochlear Frame (OCF), exported Y-up",
            "units": "mm",
            "upAxis": "+Y = modiolar axis, base to apex",
            "angularZero": "+X = basal end of the canal (round window)",
        },
        "parameters": {k: asdict(v) for k, v in PARAMETERS.items()},
        "derived": derived,
        "section": section_plane(),
        "structures": structures,
    }
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=Path("public/models/cochlea.glb"))
    parser.add_argument("--manifest", type=Path, default=Path("src/content/generated/cochlea-manifest.json"))
    args = parser.parse_args()
    manifest = build(args.out, args.manifest)
    print(f"wrote {args.out} ({manifest['asset']['bytes']} bytes) and {args.manifest}")
    for k, v in manifest["derived"].items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
