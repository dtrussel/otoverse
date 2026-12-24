"""Mesh construction: sweeping profiles along the spiral, triangulation, normals, merging,
and the deterministic surface relief for outer surfaces."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from .canal import close_at_hook_tip, hook_start, profile_points
from .params import ANGULAR_STEP_DEG, p
from .spiral import Spiral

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


def _cross2(o: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
    return float((a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]))


def _star_shaped(poly: np.ndarray, centre: np.ndarray) -> bool:
    """Whether every edge of the polygon faces the centre the same way (a fan from it is valid)."""
    signs = [_cross2(centre, poly[j], poly[(j + 1) % len(poly)]) for j in range(len(poly))]
    return all(x > 0 for x in signs) or all(x < 0 for x in signs)


def _ear_clip(poly: np.ndarray) -> list[tuple[int, int, int]]:
    """Triangulates a simple polygon (any winding) by ear clipping."""
    idx = list(range(len(poly)))
    area = sum(_cross2(np.zeros(2), poly[j], poly[(j + 1) % len(poly)]) for j in idx)
    wind = 1.0 if area > 0 else -1.0
    tris: list[tuple[int, int, int]] = []
    while len(idx) > 3:
        for k in range(len(idx)):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if wind * _cross2(poly[a], poly[b], poly[c]) <= 1e-12:
                continue  # reflex or degenerate corner
            inside = any(
                wind * _cross2(poly[a], poly[b], poly[q]) >= 0
                and wind * _cross2(poly[b], poly[c], poly[q]) >= 0
                and wind * _cross2(poly[c], poly[a], poly[q]) >= 0
                for q in idx
                if q not in (a, b, c)
            )
            if not inside:
                tris.append((a, b, c))
                idx.pop(k)
                break
        else:
            raise ValueError("polygon is not simple")
    tris.append((idx[0], idx[1], idx[2]))
    return tris


def _grid_strip(
    index: np.ndarray, hint: Callable[[int, int], np.ndarray] | None = None
) -> tuple[list[tuple[int, int, int]], list[np.ndarray]]:
    """Two triangles per cell of a grid of vertex ids (``index[j, i]``; rows are the outer steps,
    columns the inner ones), without the degenerate ones where vertices are shared, and the
    outward hint ``hint(j, i)`` of each triangle's cell, to wind them with ``_orient``. Without
    ``hint`` there are no hints: the triangles keep the grid's own order."""
    tris, hints = [], []
    for j in range(index.shape[0] - 1):
        for i in range(index.shape[1] - 1):
            a, b, c, d = index[j, i], index[j, i + 1], index[j + 1, i], index[j + 1, i + 1]
            h = hint(j, i) if hint else None
            for tri in ((a, c, b), (b, c, d)):
                if len(set(tri)) == 3:
                    tris.append(tri)
                    if h is not None:
                        hints.append(h)
    return tris, hints


# Where _centre_length measures from (deg): basal to the hook's tip.
CENTRE_LENGTH_ORIGIN_DEG = -90.0


def _centre_length(spiral: Spiral, ts: np.ndarray) -> np.ndarray:
    """Length of the canal's centre line from a fixed point basal to the hook's tip to each angle
    in ts (mm): only differences between two such lengths mean anything."""
    fine = np.radians(np.arange(CENTRE_LENGTH_ORIGIN_DEG, math.degrees(float(np.max(ts))) + 0.25, 0.25))
    centers = np.array([spiral.point(t, 0.0, 0.0) for t in fine])
    length = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(centers, axis=0), axis=1))])
    return np.interp(ts, fine, length)


def sweep(
    spiral: Spiral,
    profile_fn,
    t0: float,
    t1: float,
    caps: bool = True,
    step_deg: float = ANGULAR_STEP_DEG,
    uv_span: tuple[float, float] | None = None,
    start_angles: tuple[float, ...] | None = None,
    fine_until: float | None = None,
    fine_step_deg: float | None = None,
    first_rings: np.ndarray | None = None,
) -> Geometry:
    """Sweep a (possibly angle-dependent) profile along the spiral from t0 to t1.

    uv.x is the fraction of the way along the sweep, by the length of the canal's centre line;
    with ``uv_span`` (angles), the fraction of the way through that span instead, so a structure
    swept over part of another's stretch shares its uv.x at each angle.

    With ``start_angles`` (one per point of the profile, none past t0), each point starts at its
    own angle and the points come together at t0 over the first rings: an oblique start, its cap
    a ring of points at different angles.

    With ``fine_until`` (an angle in radians, like t0 and t1) and ``fine_step_deg`` (degrees, like
    ``step_deg``), the rings from t0 to that angle are that step apart: for a stretch where the
    profile changes fast.

    With ``first_rings`` (angles, from t0 on), those rings stand in for the regular ones up to the
    last of them; the regular ones beyond it stay where they are."""

    def rings(a: float, b: float, step: float) -> np.ndarray:
        return np.linspace(a, b, max(2, int(math.ceil(math.degrees(b - a) / step)) + 1))

    if fine_until is None:
        ts = rings(t0, t1, step_deg)
    else:
        if fine_step_deg is None:
            raise ValueError("a fine stretch needs its step")
        if not (t0 < fine_until < t1):
            raise ValueError("the fine stretch must end inside the sweep")
        ts = np.concatenate([rings(t0, fine_until, fine_step_deg), rings(fine_until, t1, step_deg)[1:]])
    if first_rings is not None:
        ts = np.concatenate([first_rings, ts[ts > first_rings[-1] + 1e-9]])
    steps = len(ts)
    profiles = [profile_fn(spiral, t) for t in ts]
    seg_sizes = [len(seg) for seg in profiles[0]]
    ring = sum(seg_sizes)
    angles = np.repeat(ts[:, None], ring, axis=1)
    if start_angles is not None:
        a0 = np.asarray(start_angles, dtype=float)
        if not (len(a0) == ring and a0.max() <= t0):
            raise ValueError("one start angle per profile point, none past t0")
        k = max(1, int(math.ceil(math.degrees(t0 - a0.min()) / step_deg)))
        skew = a0[None, :] + (np.arange(k) / k)[:, None] * (t0 - a0[None, :])

        def skewed(row: np.ndarray):
            flat = [profile_points(profile_fn(spiral, float(a)))[j] for j, a in enumerate(row)]
            cut = np.cumsum([0, *seg_sizes])
            return [flat[cut[q] : cut[q + 1]] for q in range(len(seg_sizes))]

        profiles = [skewed(row) for row in skew] + profiles
        angles = np.vstack([skew, angles])
        ts = np.concatenate([skew.mean(axis=1), ts])
        steps = len(ts)

    centers = np.array([spiral.point(t, 0.0, 0.0) for t in ts])
    if uv_span is None:
        seglen = np.linalg.norm(np.diff(centers, axis=0), axis=1)
        arclen = np.concatenate([[0.0], np.cumsum(seglen)])
        along = arclen / arclen[-1]
    else:
        lo, hi = _centre_length(spiral, np.array(uv_span))
        along = np.clip((_centre_length(spiral, ts) - lo) / (hi - lo), 0.0, 1.0)

    pos = np.zeros((steps * ring, 3))
    uvs = np.zeros((steps * ring, 2))
    out_hint_v = np.zeros((steps * ring, 3))
    for i, (t, prof) in enumerate(zip(ts, profiles)):
        cu = np.mean([u for seg in prof for u, _ in seg])
        cv = np.mean([v for seg in prof for _, v in seg])
        er = np.array([math.cos(t), math.sin(t), 0.0])
        ez = np.array([0.0, 0.0, 1.0])
        k = i * ring
        flat = profile_points(prof)
        perim = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(np.array(flat), axis=0), axis=1))])
        perim = perim / (perim[-1] or 1.0)
        for j, (u, v) in enumerate(flat):
            pos[k + j] = spiral.point(float(angles[i, j]), u, v)
            uvs[k + j] = (along[i], perim[j])
            out_hint_v[k + j] = (u - cu) * er + (v - cv) * ez

    # Outward normals of each profile edge, from the winding of the closed outline: unlike the
    # direction from the centroid, this holds for non-convex outlines too.
    tris: list[tuple[int, int, int]] = []
    hints: list[np.ndarray] = []
    for i in range(steps - 1):
        flat = np.array(profile_points(profiles[i]))
        area = np.sum(flat[:, 0] * np.roll(flat[:, 1], -1) - np.roll(flat[:, 0], -1) * flat[:, 1])
        er = np.array([math.cos(ts[i]), math.sin(ts[i]), 0.0])
        ez = np.array([0.0, 0.0, 1.0])
        offset = 0
        for size in seg_sizes:
            for j in range(size - 1):
                a = i * ring + offset + j
                b, c, d = a + 1, a + ring, a + ring + 1
                tris += [(a, c, b), (b, c, d)]
                du, dv = flat[offset + j + 1] - flat[offset + j]
                nu, nv = (dv, -du) if area > 0 else (-dv, du)
                hint = nu * er + nv * ez
                if not np.any(hint):  # a zero-length edge: fall back to the centroid direction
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
            for pt in pos[i * ring : (i + 1) * ring]:
                if not any(np.allclose(pt, s) for s in seen[-1:]):
                    ring_pts.append(pt)
                    seen.append(pt)
            if np.allclose(ring_pts[0], ring_pts[-1]):
                ring_pts.pop()
            ring_arr = np.array(ring_pts)
            center = ring_arr.mean(axis=0)
            tangent = centers[min(i + 1, steps - 1)] - centers[max(i - 1, 0)]
            tangent = sign * tangent / np.linalg.norm(tangent)
            n = len(ring_arr)
            er = np.array([math.cos(ts[i]), math.sin(ts[i]), 0.0])
            flat = np.column_stack([ring_arr @ er, ring_arr[:, 2]])
            if _star_shaped(flat, flat.mean(axis=0)):
                # A fan from the centre, on a vertex of its own.
                cap_pos = np.vstack([center, ring_arr])
                cap_tris = [(base, base + 1 + j, base + 1 + (j + 1) % n) for j in range(n)]
            else:
                cap_pos = ring_arr
                cap_tris = [(base + a, base + b, base + c) for a, b, c in _ear_clip(flat)]
            local = np.vstack(all_pos + [cap_pos])
            oriented = _orient(cap_tris, local, np.tile(tangent, (len(cap_tris), 1)))
            all_pos.append(cap_pos)
            all_uv.append(np.tile([along[i], 0.5], (len(cap_pos), 1)))
            all_tris.append(oriented)
            base += len(cap_pos)

    positions = np.vstack(all_pos)
    indices = np.vstack(all_tris)
    # Caps get flat normals (their own vertices); strips get smooth normals.
    normals = _vertex_normals(positions, indices)
    return Geometry(positions, normals, np.vstack(all_uv), indices.reshape(-1))


# Rings this far apart where the canal closes at the hook's tip (deg).
HOOK_TIP_STEP_DEG = 1.0


def sweep_from_hook(spiral: Spiral, profile_fn, t0: float, t1: float, **options) -> Geometry:
    """A sweep that starts at the hook's tip, or in its taper, and closes with the canal there
    (close_at_hook_tip). In the taper every structure has its rings at the same angles, so
    neighbours a contact gap apart are faceted alike and stay apart."""
    tip = hook_start(spiral)
    grid = tip + np.radians(np.arange(0.0, p("hook_tip_taper") + 1e-9, HOOK_TIP_STEP_DEG))
    grid = grid[grid > t0 + 1e-9]
    return sweep(spiral, close_at_hook_tip(profile_fn), t0, t1, first_rings=np.concatenate([[t0], grid]), **options)


def slab(ring: np.ndarray, normal: np.ndarray, offset: float, thickness: float) -> Geometry:
    """A thin plate over a planar ring of OCF points, from ``offset`` to ``offset + thickness``
    along the plane's normal: two flat faces and a rim, each on vertices of its own (crisp edges)."""
    n = len(ring)
    centre = ring.mean(axis=0)
    e1 = (ring[0] - centre) / np.linalg.norm(ring[0] - centre)
    e2 = np.cross(normal, e1)
    flat = np.column_stack([(ring - centre) @ e1, (ring - centre) @ e2])
    if _star_shaped(flat, flat.mean(axis=0)):
        face = np.vstack([centre, ring])
        face_tris = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
        face_flat = np.vstack([[0.0, 0.0], flat])
    else:
        face, face_tris, face_flat = ring, _ear_clip(flat), flat
    span = np.abs(face_flat).max()
    face_uv = 0.5 + 0.5 * face_flat / span
    lo, hi = face + offset * normal, face + (offset + thickness) * normal
    m = len(face)
    pos = [lo, hi]
    tris = [(a, b, c) for a, b, c in face_tris] + [(m + a, m + b, m + c) for a, b, c in face_tris]
    hints = [-normal] * len(face_tris) + [normal] * len(face_tris)
    # The rim: the ring at both faces, joined edge by edge.
    rim_lo, rim_hi = ring + offset * normal, ring + (offset + thickness) * normal
    base = 2 * m
    pos += [rim_lo, rim_hi]
    for j in range(n):
        k = (j + 1) % n
        a, b, c, d = base + j, base + k, base + n + j, base + n + k
        out = 0.5 * (ring[j] + ring[k]) - centre
        tris += [(a, b, d), (a, d, c)]
        hints += [out, out]
    positions = np.vstack(pos)
    indices = _orient(tris, positions, np.asarray(hints))
    normals = _vertex_normals(positions, indices)
    normals[:m], normals[m : 2 * m] = -normal, normal
    rim_uv = np.column_stack([np.tile(np.linspace(0.0, 1.0, n), 2), np.repeat([0.0, 1.0], n)])
    uvs = np.vstack([face_uv, face_uv, rim_uv])
    return Geometry(positions, normals, uvs, indices.reshape(-1))


# --------------------------------------------------------------------------
# Surface relief: a gentle, deterministic irregularity for outer surfaces
# --------------------------------------------------------------------------

RELIEF_WAVES = 12


def _relief_waves() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Wave vectors, phases and weights: directions spread evenly over the sphere (a golden
    spiral), wavelengths falling geometrically to a fifth of the longest, weights with them."""
    k = np.arange(RELIEF_WAVES)
    golden = math.pi * (3.0 - math.sqrt(5.0))
    y = 1.0 - 2.0 * (k + 0.5) / RELIEF_WAVES
    ring = np.sqrt(1.0 - y * y)
    dirs = np.column_stack([ring * np.cos(golden * k), ring * np.sin(golden * k), y])
    wavelengths = p("surface_relief_wavelength") * (1.0 / 5.0) ** (k / (RELIEF_WAVES - 1))
    weights = wavelengths / wavelengths.sum()
    phases = np.mod(k * 2.399963 + 0.7, 2 * math.pi)
    return dirs * (2 * math.pi / wavelengths)[:, None], phases, weights


def surface_relief(points: np.ndarray) -> np.ndarray:
    """A smooth irregular field in [-1, 1] at each point (mm, OCF): the same everywhere for the
    same point, so duplicated vertices move together and the surfaces stay closed."""
    waves, phases, weights = _relief_waves()
    # The plain sum mostly stays near zero; a soft saturation spreads it over the range without
    # creasing it.
    return np.tanh(p("surface_relief_gain") * (np.sin(np.asarray(points, dtype=float) @ waves.T + phases) @ weights))


def _inward(g: Geometry) -> Geometry:
    """The same surface with its winding and normals reversed (the wall of a cavity)."""
    tris = g.indices.reshape(-1, 3)[:, [0, 2, 1]]
    return Geometry(g.positions, -g.normals, g.uvs, tris.reshape(-1))


def _merge(parts: list[Geometry]) -> Geometry:
    offsets = np.cumsum([0] + [len(g.positions) for g in parts[:-1]])
    return Geometry(
        np.vstack([g.positions for g in parts]),
        np.vstack([g.normals for g in parts]),
        np.vstack([g.uvs for g in parts]),
        np.concatenate([g.indices + o for g, o in zip(parts, offsets)]),
    )
