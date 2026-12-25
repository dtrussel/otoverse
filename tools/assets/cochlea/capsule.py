"""The otic capsule: bone around the canal and the modiolus, with cavities for both."""

from __future__ import annotations

import functools
import math

import numpy as np

from .canal import Profile, bony_canal_outline, capsule_cavity_outline, close_at_hook_tip, hook_start
from .core import _rz, _smin, core
from .meshing import (
    Geometry,
    _grid_strip,
    _inward,
    _merge,
    _orient,
    _vertex_normals,
    surface_relief,
    sweep,
)
from .params import p
from .spiral import Spiral, smoothstep


def _ray_hits(hull: np.ndarray, origin: np.ndarray, angles: np.ndarray) -> np.ndarray:
    """Where rays from a point inside a convex polygon leave it."""
    p0, e = hull, np.roll(hull, -1, axis=0) - hull
    d = np.column_stack([np.cos(angles), np.sin(angles)])
    rel = p0 - origin

    def cross(a, b):
        return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

    denom = cross(d[:, None, :], e[None, :, :])
    with np.errstate(divide="ignore", invalid="ignore"):
        s = cross(rel[None, :, :], e[None, :, :]) / denom
        u = cross(rel[None, :, :], d[:, None, :]) / denom
    valid = (np.abs(denom) > 1e-12) & (s > 0) & (u >= -1e-9) & (u <= 1 + 1e-9)
    s = np.where(valid, s, np.inf)
    dist = s.min(axis=1)
    if not (np.all(np.isfinite(dist))):
        raise ValueError("capsule ray origin lies outside the hull")
    return origin + d * dist[:, None]


CAPSULE_RAYS = 160
# The outer surface is finer than the canal's cavity: its relief needs the vertices.
CAPSULE_OUTER_STEP_DEG = 2.5
CAPSULE_STEP_DEG = 5.0
# Near the round window the canal's cavity rises from the scala tympani's floor to the window's
# plane, a kink in its outline that moves along the canal: finer rings there, up to this angle
# (deg), keep the chords between them out of the scala and the membrane.
CAPSULE_WINDOW_UNTIL_DEG, CAPSULE_WINDOW_STEP_DEG = 20.0, 1.0
# Sphere tracing of the capsule's outer surface: where the rays start, outside it (mm), and when
# they have arrived.
CAPSULE_MARCH_REACH = 9.0
CAPSULE_MARCH_TOLERANCE = 1e-6


def _polygon_sdf(poly: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """Signed distance from points to a closed polygon: negative inside."""
    a, e = poly, np.roll(poly, -1, axis=0) - poly
    w = pts[:, None, :] - a[None, :, :]
    k = np.clip((w * e[None]).sum(axis=2) / (e * e).sum(axis=1)[None], 0.0, 1.0)
    d = np.sqrt((((w - e[None] * k[..., None]) ** 2).sum(axis=2)).min(axis=1))
    y, x = pts[:, 1:2], pts[:, 0:1]
    crosses = (a[None, :, 1] > y) != (a[None, :, 1] + e[None, :, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        x_at = a[None, :, 0] + (y - a[None, :, 1]) * e[None, :, 0] / e[None, :, 1]
    inside = (crosses & (x < x_at)).sum(axis=1) % 2 == 1
    return np.where(inside, -d, d)


class Capsule:
    """The otic capsule: bone around the canal and the modiolus, with cavities for both.

    In every meridional half-plane the outer boundary lies ``capsule_wall`` beyond the canal
    sections met there (one per turn, with the apical end's above them all) and beyond the
    modiolus: a smooth union of the grown shapes, rounded by ``capsule_fillet`` where they meet.
    It bulges over each turn, with a groove between turns, like a snail's shell. Each profile is
    the outermost boundary seen along rays from a point inside. Sweeping it once round the axis,
    starting at ``capsule_basal_cut``, gives the solid. Its start and end profiles lie in the
    same half-plane; the end one lacks the basal turn, and a flat face fills the difference: the
    capsule's clean basal cut. The canal, grown by ``capsule_clearance``, is a closed cavity
    inside, so the bone never touches the fluid spaces; the modiolus's cavity is the modiolus's
    own surface, so the two bones meet without a gap and their cut faces read as one.
    """

    def __init__(self, spiral: Spiral, t_part: float):
        self.spiral, self.t_part = spiral, t_part
        wall = p("capsule_wall")
        self.modiolus = core(spiral)
        self.z_bot = self.modiolus.z_bot - wall
        self.origin = np.array([0.5, 0.5 * (self.z_bot + self.modiolus.z_top)])
        # The top pole: the highest point of the outline on the axis, all round.
        above = np.array([[0.0, self.modiolus.z_top + CAPSULE_MARCH_REACH]])
        self.z_top = max(float(self._trace(float(phi), above, np.array([[0.0, -1.0]]))[0, 1]) for phi in self.phis())
        down = math.atan2(self.z_bot - self.origin[1], -self.origin[0])
        up = math.atan2(self.z_top - self.origin[1], -self.origin[0])
        self.angles = np.linspace(down, up, CAPSULE_RAYS)

    def phis(self) -> np.ndarray:
        """Azimuths of the swept profiles, from the basal cut once round."""
        rings = int(round(360.0 / CAPSULE_OUTER_STEP_DEG))
        return math.radians(p("capsule_basal_cut")) + np.linspace(0.0, 2 * math.pi, rings + 1)

    @functools.lru_cache(maxsize=None)
    def _shapes(self, phi: float) -> list[np.ndarray]:
        """The (r, z) polygons the bone surrounds at azimuth phi: the modiolus, then the bony
        canal of each turn met, the apical end last."""
        s = self.spiral
        mod = self.modiolus.outline(phi)[::3]  # every third point: the wall hides the detail
        shapes = [np.vstack([[0.0, self.modiolus.z_bot], mod, [0.0, self.modiolus.z_top]])]
        t = phi
        while True:
            shapes.append(_rz(s, min(t, s.theta_max), bony_canal_outline(s, min(t, s.theta_max), 0.0)))
            if t >= s.theta_max:
                break
            t += 2 * math.pi
        return shapes

    def _field(self, phi: float, pts: np.ndarray) -> np.ndarray:
        """Negative inside the outer boundary: the smooth union of the shapes, grown by the wall."""
        out = None
        for poly in self._shapes(phi):
            d = _polygon_sdf(poly, pts) - p("capsule_wall")
            out = d if out is None else _smin(out, d, p("capsule_fillet"))
        return out

    def _trace(self, phi: float, starts: np.ndarray, d: np.ndarray) -> np.ndarray:
        """Where rays from points outside the boundary, along directions d, first meet it. The
        field is never more than the distance to the boundary, so a step of its value never
        passes through it."""
        pts = starts.copy()
        for _ in range(400):
            f = self._field(phi, pts)
            if not (np.all(f > -1e-9)):
                raise ValueError("capsule ray starts inside the bone")
            if f.max() < CAPSULE_MARCH_TOLERANCE:
                break
            pts = pts + d * f[:, None]
        return pts

    def profile(self, phi: float) -> np.ndarray:
        """(r, z) of the outer boundary in the half-plane at azimuth phi, pole to pole: traced
        inward along rays towards a point inside, so each ray finds the outermost crossing."""
        d = np.column_stack([np.cos(self.angles), np.sin(self.angles)])
        hits = self._trace(phi, self.origin + CAPSULE_MARCH_REACH * d, -d)
        # Flat underneath: where the rounding would bulge below the base, it is cut off.
        hits[:, 1] = np.maximum(hits[:, 1], self.z_bot)
        hits[0], hits[-1] = (0.0, self.z_bot), (0.0, self.z_top)
        return hits

    def _relieve(self, pts: np.ndarray) -> np.ndarray:
        """The outer surface's points moved by the surface relief, along the ray in their own
        half-plane from the point the profiles are traced towards: a point on the basal cut stays
        in its plane, and the flat base stays where it is (the relief fades out above it)."""
        r = np.hypot(pts[:, 0], pts[:, 1])
        safe = np.where(r > 0.0, r, 1.0)
        cos, sin = np.where(r > 0.0, pts[:, 0] / safe, 0.0), np.where(r > 0.0, pts[:, 1] / safe, 0.0)
        dr, dz = r - self.origin[0], pts[:, 2] - self.origin[1]
        length = np.hypot(dr, dz)
        d = np.column_stack([dr * cos, dr * sin, dz]) / length[:, None]
        fade = smoothstep((pts[:, 2] - self.z_bot) / p("capsule_relief_fade"))
        return pts + d * (p("capsule_relief") * fade * surface_relief(pts))[:, None]

    def outer(self) -> Geometry:
        phi0 = math.radians(p("capsule_basal_cut"))
        rings = int(round(360.0 / CAPSULE_OUTER_STEP_DEG))
        phis = self.phis()
        profiles = [self.profile(phi) for phi in phis]
        n = CAPSULE_RAYS

        def to3d(phi: float, rz: np.ndarray) -> np.ndarray:
            return np.column_stack([rz[:, 0] * math.cos(phi), rz[:, 0] * math.sin(phi), rz[:, 1]])

        # Vertex 0 and 1 are the poles; ring j holds the n - 2 points between them.
        pos = [np.array([[0.0, 0.0, self.z_bot], [0.0, 0.0, self.z_top]])]
        uvs = [np.array([[0.0, 0.0], [0.0, 1.0]])]
        index = np.zeros((rings + 1, n), dtype=np.int64)
        index[:, 0], index[:, -1] = 0, 1
        count = 2
        first = profiles[0]
        for j, (phi, prof) in enumerate(zip(phis, profiles)):
            for i in range(1, n - 1):
                # The last ring meets the first where the profiles coincide (all but the basal turn).
                if j == rings and np.allclose(prof[i], first[i], atol=1e-9):
                    index[j, i] = index[0, i]
                    continue
                index[j, i] = count
                count += 1
                pos.append(to3d(phi, prof[i : i + 1]))
                uvs.append(np.array([[j / rings, i / (n - 1)]]))
        positions = self._relieve(np.vstack(pos))

        def towards(phi: float, rz: np.ndarray) -> np.ndarray:
            dr, dz = rz - self.origin
            return np.array([dr * math.cos(phi), dr * math.sin(phi), dz])

        def hint(j: int, i: int) -> np.ndarray:
            return towards(phis[j], profiles[j][i]) + towards(phis[j], profiles[j][i + 1])

        tris, hints = _grid_strip(index, hint)
        surface = _orient(tris, positions, np.asarray(hints))

        # The basal cut: flat-shaded copies of the first and last profiles, joined ray by ray.
        a_pts, b_pts = self._relieve(to3d(phis[0], first)), self._relieve(to3d(phis[0], profiles[-1]))
        base = len(positions)
        face_pos = np.vstack([a_pts, b_pts])
        face_tris = []
        normal = np.array([math.sin(phi0), -math.cos(phi0), 0.0])  # towards smaller angles
        for i in range(n - 1):
            quad = [i, i + 1, n + i + 1, n + i]  # A_i, A_i+1, B_i+1, B_i
            # Drop the corners where the two profiles coincide (degenerate quads vanish).
            corners = [q for q in quad if q < n or not np.allclose(face_pos[q], face_pos[q - n], atol=1e-9)]
            if len(corners) == 3:
                face_tris.append(tuple(corners))
            elif len(corners) == 4:
                face_tris += [(quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])]
        all_pos = np.vstack([positions, face_pos])
        face = _orient([(base + x, base + y, base + z) for x, y, z in face_tris], all_pos, np.tile(normal, (len(face_tris), 1)))

        indices = np.vstack([surface, face])
        normals = _vertex_normals(all_pos, indices)
        normals[base:] = normal  # flat, and defined for corners the face does not use
        face_uv = np.column_stack([np.zeros(2 * n), np.tile(np.linspace(0, 1, n), 2)])
        return Geometry(all_pos, normals, np.vstack(uvs + [face_uv]), indices.reshape(-1))

    def cavities(self) -> list[Geometry]:
        """The canal grown by the clearance, and the modiolus as it is, wound inward."""
        s, gap = self.spiral, p("capsule_clearance")

        def grown_canal(spiral: Spiral, t: float) -> Profile:
            # The bony canal: the fluid spaces and the spiral ligament on their lateral side; bone
            # under the hook's partition, where the scala tympani has ended.
            # Finely sampled, so its chords clear the round window by the hook's floor.
            outline = capsule_cavity_outline(spiral, t, gap, samples=24)
            return [[*outline, outline[0]]]

        # Past both ends of the canal far enough to clear its end caps (the basal one at the
        # hook's tip), but short of the basal cut, which must stay solid bone for the surface to
        # be closed.
        lead = math.radians(1.0)
        start = hook_start(s) - lead
        if not (start > math.radians(p("capsule_basal_cut"))):
            raise ValueError("the canal cavity reaches the basal cut")
        end = s.theta_max + 2 * gap / float(s.center_radius(s.theta_max))
        canal = sweep(
            s,
            close_at_hook_tip(grown_canal, lead),  # with the canal, starting as far out as it does
            start,
            end,
            step_deg=CAPSULE_STEP_DEG,
            fine_until=math.radians(CAPSULE_WINDOW_UNTIL_DEG),
            fine_step_deg=CAPSULE_WINDOW_STEP_DEG,
        )
        return [_inward(canal), _inward(self.modiolus.geometry())]

    def geometry(self) -> Geometry:
        return _merge([self.outer(), *self.cavities()])
