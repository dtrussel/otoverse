"""The modiolus (the bony core, shaped by the turns round it) and the neural structures it
houses: the spiral ganglion and the cochlear nerve. They live together because the modiolus's
housing has cavities for the neural structures, which in turn follow the modiolus."""

from __future__ import annotations

import functools
import math

import numpy as np

from .canal import Profile, _arc, bony_canal_outline, section_extent
from .meshing import (
    Geometry,
    _grid_strip,
    _inward,
    _merge,
    _orient,
    _smoothstep,
    _vertex_normals,
    surface_relief,
    sweep,
)
from .params import ARC_SAMPLES, p
from .spiral import Spiral

# --------------------------------------------------------------------------
# Modiolus: the bony core, shaped by the turns round it
# --------------------------------------------------------------------------

MODIOLUS_STEP_DEG = 5.0
MODIOLUS_PROFILE_SAMPLES = 80
MODIOLUS_FLOOR_SAMPLES = 6
# Heights at which the core's radius is evaluated before its outline is resampled (mm).
MODIOLUS_Z_RESOLUTION = 0.004


def _azimuth_key(phi: float) -> float:
    """An azimuth in [0, 2 pi), rounded so equal azimuths share a cache entry."""
    return round(phi % (2 * math.pi), 12)


def _smin(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    """Polynomial smooth minimum: equal to min(a, b) where they differ by more than k, and
    never above it."""
    if k <= 0:
        return np.minimum(a, b)
    with np.errstate(invalid="ignore"):
        h = np.clip(k - np.abs(a - b), 0.0, None) / k
        out = np.minimum(a, b) - h * h * k * 0.25
    return np.where(np.isfinite(a) & np.isfinite(b), out, np.minimum(a, b))


def _rz(spiral: Spiral, t: float, outline: list[tuple[float, float]]) -> np.ndarray:
    """An in-section outline at angle t as (r, z) points in its meridional half-plane."""
    uv = np.array(outline)
    return np.column_stack([float(spiral.center_radius(t)) + uv[:, 0], float(spiral.center_z(t)) + uv[:, 1]])


@functools.lru_cache(maxsize=None)
def _canal_room(spiral: Spiral, t: float) -> np.ndarray:
    """The bony canal at angle t grown by the modiolus's clearance, as an (r, z) polygon."""
    # Finely sampled, so its chords do not cut into the clearance where the walls curve.
    return _rz(spiral, t, bony_canal_outline(spiral, t, p("modiolus_clearance"), samples=36))


def _turn_limit(poly: np.ndarray, zs: np.ndarray, under: float) -> np.ndarray:
    """How far out from the axis the core may reach at heights zs beside one turn.

    Level with the turn, to the turn's medial side (the leftmost point of its outline at that
    height). Below it, widening from the turn's lowest point as ``under`` times the height below
    it to the power ``modiolus_under_curve``; above it, from its highest point at the slope
    ``modiolus_flare``: the core rounds under and over the turn instead of stepping.
    """
    a, b = poly, np.roll(poly, -1, axis=0)
    lo, hi = np.minimum(a[:, 1], b[:, 1]), np.maximum(a[:, 1], b[:, 1])
    with np.errstate(divide="ignore", invalid="ignore"):
        f = (zs[:, None] - a[None, :, 1]) / (b[None, :, 1] - a[None, :, 1])
        r = a[None, :, 0] + f * (b[None, :, 0] - a[None, :, 0])
    inside = (zs[:, None] >= lo[None, :]) & (zs[:, None] <= hi[None, :]) & (hi > lo)[None, :]
    level = np.where(inside, r, np.inf).min(axis=1)
    k_lo, k_hi = int(np.argmin(poly[:, 1])), int(np.argmax(poly[:, 1]))
    (r_lo, z_lo), (r_hi, z_hi) = poly[k_lo], poly[k_hi]
    out = np.where(zs < z_lo, r_lo + under * np.clip(z_lo - zs, 0.0, None) ** p("modiolus_under_curve"), level)
    return np.where(zs > z_hi, r_hi + p("modiolus_flare") * (zs - z_hi), out)


def _medial_at(poly: np.ndarray, z: float) -> float:
    """The leftmost point of an (r, z) outline at height z."""
    return float(_turn_limit(poly, np.array([z]), 0.0)[0])


def _under_slope(spiral: Spiral, t: float) -> float:
    """The slope at which the core widens under the turn at t: enough to reach the medial wall
    of the turn below at the height of its partition, where the lamina leaves the core.

    Where the turn below lies past the canal's basal end, the slope fades to ``modiolus_flare``.
    """
    flare, fade = p("modiolus_flare"), math.radians(p("modiolus_fade"))
    below = t - 2 * math.pi
    w = min(max(-below / fade, 0.0), 1.0)
    if w >= 1.0:
        return flare
    end = max(below, 0.0)
    here, there = _canal_room(spiral, round(min(t, spiral.theta_max), 12)), _canal_room(spiral, round(end, 12))
    k = int(np.argmin(here[:, 1]))
    # Aimed a little above the partition, so the smoothing leaves the core's reach there whole.
    aim = float(spiral.center_z(end)) + 0.5 * p("modiolus_fillet")
    rise = float(here[k, 1]) - aim
    reach = _medial_at(there, aim) - float(here[k, 0])
    need = max(flare, reach / rise ** p("modiolus_under_curve")) if rise > 0 else flare
    w = w * w * (3 - 2 * w)
    return (1 - w) * need + w * flare


def _past_the_turn_below(spiral: Spiral, t: float, zs: np.ndarray) -> np.ndarray:
    """How much the limit under the turn at t relaxes below the turn under it, where that
    turn's own limits take over: it widens further at the slope ``modiolus_flare``, so it never
    reaches past that turn to bind the turns further down.

    Where the turn below lies past the canal's basal end, the release fades out."""
    fade = math.radians(p("modiolus_fade"))
    below = t - 2 * math.pi
    w = min(max(-below / fade, 0.0), 1.0)
    if w >= 1.0:
        return np.zeros(len(zs))
    w = w * w * (3 - 2 * w)
    bottom = float(_canal_room(spiral, round(max(below, 0.0), 12))[:, 1].min())
    return (1 - w) * p("modiolus_flare") * np.clip(bottom - zs, 0.0, None)


def modiolus_floor(spiral: Spiral) -> float:
    """Height of the modiolus's flat base, a little below the basal turn."""
    return float(spiral.center_z(0.0)) - section_extent(spiral, 0.0)[2] - 0.4


class Modiolus:
    """The bony core around which the canal winds.

    In each meridional half-plane, at azimuth phi, it is the region within a radius R(z) of the
    axis, from its flat base up to a point on the axis. The canal meets the half-plane once per
    turn; beside each turn R follows the turn's medial wall (a clearance away), and above and
    below it the core flares out over and under the turn. R is the smooth minimum of these
    limits, so the core is one smooth surface, carved by a spiral groove where the canal winds
    round it, like the real modiolus with the scalae pressed into it. Past the canal's two ends
    the groove fades smoothly, so the surface closes on itself all round. Near the top the core
    narrows to a point under the apical turn.
    """

    def __init__(self, spiral: Spiral):
        self.spiral = spiral
        self.z_bot = modiolus_floor(spiral)
        top = float(spiral.center_z(spiral.theta_max)) + section_extent(spiral, spiral.theta_max)[1]
        self.zs = np.arange(self.z_bot, top + 1.0, MODIOLUS_Z_RESOLUTION)
        # The top: just under where the turns leave the core no room on any side.
        tip = p("modiolus_tip")
        lowest = math.inf
        for phi in np.radians(np.arange(0.0, 360.0, MODIOLUS_STEP_DEG)):
            limit = self._limits(float(phi))
            short = np.nonzero(limit < tip)[0]
            if len(short):
                lowest = min(lowest, float(self.zs[short[0]]))
        self.z_top = lowest

    def base_radius(self, phi: float) -> float:
        """Radius of the core's base at azimuth phi: out to the medial side of the lowest turn.

        Over the last ``modiolus_fade`` degrees before the canal's basal end comes round again, it widens
        smoothly to that of the basal end, so the base is continuous all round.
        """
        s, fade = self.spiral, math.radians(p("modiolus_fade"))
        phi = phi % (2 * math.pi)

        def medial(t: float) -> float:
            return float(_canal_room(s, round(t, 12))[:, 0].min())

        f = (phi - (2 * math.pi - fade)) / fade
        if f <= 0.0:
            return medial(phi)
        w = f * f * (3 - 2 * f)
        return (1 - w) * medial(phi) + w * medial(0.0)

    def _limits(self, phi: float) -> np.ndarray:
        """The smooth minimum of the turns' limits at azimuth phi, at heights self.zs."""
        s, fade = self.spiral, math.radians(p("modiolus_fade"))
        phi = phi % (2 * math.pi)
        out = np.full(len(self.zs), np.inf)
        for k in range(-1, int(s.theta_max // (2 * math.pi)) + 2):
            t = phi + 2 * math.pi * k
            end = min(max(t, 0.0), s.theta_max)
            beyond = abs(t - end) / fade
            if beyond >= 1.0:
                continue
            # Past the canal's ends: its end section, its limit relaxed more and more.
            relax = 0.5 * beyond**2 / (1.0 - beyond**2)
            limit = _turn_limit(_canal_room(s, round(end, 12)), self.zs, _under_slope(s, t))
            limit = limit + _past_the_turn_below(s, t, self.zs)
            out = _smin(out, limit + relax, p("modiolus_fillet"))
        # Under the lowest turn the core follows its floor, then drops straight to the base.
        return _smin(out, np.full(len(out), self.base_radius(phi) + p("modiolus_base_flare")), p("modiolus_fillet"))

    @functools.lru_cache(maxsize=None)
    def radii(self, phi: float) -> np.ndarray:
        """R(z) at azimuth phi, at heights self.zs: 0 above the top."""
        r = np.minimum(self._limits(phi), np.clip(self.z_top - self.zs, 0.0, None) * p("modiolus_flare"))
        return np.clip(r, 0.0, None)

    def radius_at(self, phi: float, z: float) -> float:
        """Outer radius at azimuth phi and height z; 0 above or below the modiolus."""
        if not self.z_bot <= z <= self.z_top:
            return 0.0
        return float(np.interp(z, self.zs, self.radii(_azimuth_key(phi))))

    def outline(self, phi: float) -> np.ndarray:
        """The side of the core in the half-plane at azimuth phi, as (r, z) points from the outer
        edge of its base up to its top on the axis, evenly spaced along the outline."""
        phi = _azimuth_key(phi)
        radii = self.radii(phi)
        keep = (self.zs <= self.z_top) & (radii > 0.01)  # off the axis but for the apex itself
        pts = np.column_stack([radii[keep], self.zs[keep]])
        pts = np.vstack([pts, [0.0, self.z_top]])
        along = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        at = np.linspace(0.0, along[-1], MODIOLUS_PROFILE_SAMPLES)
        return np.column_stack([np.interp(at, along, pts[:, 0]), np.interp(at, along, pts[:, 1])])

    def housing(self) -> Geometry:
        """The bone with its cavities for the spiral ganglion and the cochlear nerve's trunk."""
        gap = p("neural_clearance")
        return _merge(
            [self.geometry(), _inward(ganglion_geometry(self.spiral, grow=gap)), _inward(nerve_geometry(self, grow=gap))]
        )

    def geometry(self) -> Geometry:
        """The closed outer surface: a ring of outlines round the axis, closed by the flat base
        and a point at the top."""
        rings = int(round(360.0 / MODIOLUS_STEP_DEG))
        phis = np.radians(np.arange(rings) * MODIOLUS_STEP_DEG)
        n = MODIOLUS_PROFILE_SAMPLES
        side = np.zeros((rings, n, 3))
        for j, phi in enumerate(phis):
            rz = self.outline(float(phi))
            side[j] = np.column_stack([rz[:, 0] * math.cos(phi), rz[:, 0] * math.sin(phi), rz[:, 1]])
        side[:, -1] = (0.0, 0.0, self.z_top)
        # Relief: outward and horizontal, fading out towards the apex on the axis.
        flat = side.reshape(-1, 3)
        r = np.hypot(flat[:, 0], flat[:, 1])
        grow = p("modiolus_relief") * (0.5 + 0.5 * surface_relief(flat)) * _smoothstep(r / p("modiolus_relief_fade"))
        flat[:, :2] *= (1.0 + grow / np.where(r > 0.0, r, 1.0))[:, None]
        side = flat.reshape(side.shape)
        # Vertices: the side rings (the last point of each is the shared apex), then the base.
        pos = [side[:, :-1].reshape(-1, 3), np.array([[0.0, 0.0, self.z_top]])]
        apex = rings * (n - 1)
        uvs = [
            np.array([[j / rings, i / (n - 1)] for j in range(rings) for i in range(n - 1)]),
            np.array([[0.5, 1.0]]),
        ]

        # Vertex ids round the axis, the first ring repeated to close it; the top is the apex.
        index = np.array([[(j % rings) * (n - 1) + i for i in range(n)] for j in range(rings + 1)])
        index[:, -1] = apex

        def hint(j: int, i: int) -> np.ndarray:
            phi_m = phis[j] + 0.5 * math.radians(MODIOLUS_STEP_DEG)
            er = np.array([math.cos(phi_m), math.sin(phi_m), 0.0])
            p0, p1 = side[j, i], side[j, i + 1]
            dr, dz = float(np.dot(p1 - p0, er)), float(p1[2] - p0[2])
            h = dz * er + np.array([0.0, 0.0, -dr])  # outward normal of an upward outline
            return h if np.any(h) else er

        tris, hints = _grid_strip(index, hint)
        positions = np.vstack(pos)
        strip = _orient(tris, positions, np.asarray(hints))
        normals = _vertex_normals(positions, strip)

        # The flat base: its own vertices (a crisp edge), a fan from the axis.
        base_ring = side[:, 0]
        base_pos = np.vstack([[0.0, 0.0, self.z_bot], base_ring])
        offset = len(positions)
        fan = [(offset, offset + 1 + j, offset + 1 + (j + 1) % rings) for j in range(rings)]
        all_pos = np.vstack([positions, base_pos])
        base_tris = _orient(fan, all_pos, np.tile([0.0, 0.0, -1.0], (rings, 1)))
        all_nrm = np.vstack([normals, np.tile([0.0, 0.0, -1.0], (rings + 1, 1))])
        base_uv = np.full((rings + 1, 2), 0.5)
        indices = np.vstack([strip, base_tris])
        return Geometry(all_pos, all_nrm, np.vstack(uvs + [base_uv]), indices.reshape(-1))


# --------------------------------------------------------------------------
# Spiral ganglion and cochlear nerve
# --------------------------------------------------------------------------

GANGLION_DEG = (p("spiral_ganglion_start"), p("spiral_ganglion_end"))
GANGLION_RAD = tuple(math.radians(d) for d in GANGLION_DEG)


@functools.lru_cache(maxsize=None)
def core(spiral: Spiral) -> Modiolus:
    """The modiolus of a spiral (it depends on nothing else)."""
    return Modiolus(spiral)


def _smooth(values: np.ndarray, width: int) -> np.ndarray:
    """Moving average over ``width`` samples (odd), the ends held."""
    pad = width // 2
    return np.convolve(np.pad(values, pad, mode="edge"), np.ones(width) / width, mode="valid")


@functools.lru_cache(maxsize=None)
def _ganglion_track(spiral: Spiral) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Angles (1 deg apart) and the ganglion's outer edge u, height v and size along them.

    The ganglion lies in Rosenthal's canal at the outer edge of the modiolus, beside the lamina,
    its size tapering from base to apex. It follows the core's curved side: at each angle, level
    with the partition where the core allows, else a little lower or higher, where the side bulges
    out; then as far out as the core allows over its height. Height and edge are smoothed along
    the spiral, the edge never beyond where the core allows.
    """
    t0, t1 = GANGLION_RAD
    ts = np.radians(np.arange(math.degrees(t0) - 5.0, math.degrees(t1) + 5.0, 1.0))
    margin = p("neural_clearance") + p("neural_bone")
    m = core(spiral)
    f = np.clip((ts - t0) / (t1 - t0), 0.0, 1.0)
    size = p("ganglion_basal_half_size") + f * (p("ganglion_apical_half_size") - p("ganglion_basal_half_size"))
    shift = p("ganglion_shift")
    shifts = np.linspace(-shift, 0.5 * shift, 31)

    def outer(t: float, b: float, v: float) -> float:
        near = np.abs(m.zs - (float(spiral.center_z(t)) + v)) <= b + margin
        return float(m.radii(_azimuth_key(t))[near].min()) - margin - float(spiral.center_radius(t))

    vs = np.array([max(shifts, key=lambda x: outer(float(t), float(b), float(x)) - abs(float(x))) for t, b in zip(ts, size)])
    vs = _smooth(_smooth(vs, 21), 21)
    us = np.array([outer(float(t), float(b), float(v)) for t, b, v in zip(ts, size, vs)])
    # The least edge within each window, averaged over the same window: smooth, and nowhere
    # beyond the raw edge.
    window = 9
    least = np.array([us[max(0, i - window // 2) : i + window // 2 + 1].min() for i in range(len(us))])
    return ts, _smooth(least, window), vs, size


def ganglion_section(spiral: Spiral, t: float) -> tuple[float, float, float, float]:
    """Centre (u, v) and half-sizes of the ganglion at angle t, in the canal's section frame."""
    ts, us, vs, size = _ganglion_track(spiral)
    u, v, b = (float(np.interp(t, ts, x)) for x in (us, vs, size))
    a = min(b, p("ganglion_axis_clearance") * (u + float(spiral.center_radius(t))))  # clear of the axis
    return u - a, v, a, b


def profile_ganglion(spiral: Spiral, t: float, grow: float = 0.0) -> Profile:
    uc, vc, a, b = ganglion_section(spiral, t)
    ring = [(uc + u, vc + v) for u, v in _arc(0.0, 2 * math.pi, ARC_SAMPLES, a + grow, b + grow)]
    return [ring]


def ganglion_geometry(spiral: Spiral, grow: float = 0.0) -> Geometry:
    t0, t1 = GANGLION_RAD
    def end_shift(t: float) -> float:
        # Grown, the ends move out by the gap along the spiral (measured at the ganglion's centre).
        return grow / (float(spiral.center_radius(t)) + ganglion_section(spiral, t)[0])

    return sweep(spiral, lambda s, t: profile_ganglion(s, t, grow), t0 - end_shift(t0), t1 + end_shift(t1))


NERVE_SAMPLES = 60
# Rows in each rounded end of the nerve, and the superellipse exponent of its outline there: 2, a
# quarter ellipse (illustrative).
NERVE_END_ROWS = 10
NERVE_END_EXPONENT = 2.0
NERVE_STEP_DEG = 5.0
# Azimuths of the nerve's columns (rad).
NERVE_PHIS = np.radians(np.arange(0.0, 360.0, NERVE_STEP_DEG))


def _tube(zs: np.ndarray, radii: np.ndarray, bottom: float | None = None, top: float | None = None) -> Geometry:
    """A closed tube round the modiolar axis: at height zs[i] and azimuth j * NERVE_STEP_DEG its
    radius is radii[i, j]. Each end is closed by a point on the axis at the height given
    (``bottom``, ``top``), or else flat."""
    nz, n = radii.shape
    phis = np.radians(np.arange(n) * NERVE_STEP_DEG)
    ring = np.stack([np.cos(phis), np.sin(phis)], axis=1)
    pos = np.zeros((nz * n, 3))
    uvs = np.zeros((nz * n, 2))
    for i, z in enumerate(zs):
        pos[i * n : (i + 1) * n, :2] = radii[i][:, None] * ring
        pos[i * n : (i + 1) * n, 2] = z
        uvs[i * n : (i + 1) * n] = np.column_stack([np.full(n, i / (nz - 1)), np.arange(n) / n])
    # Rows are the heights, columns the azimuths, the first repeated to close the ring.
    index = np.arange(nz)[:, None] * n + np.arange(n + 1)[None, :] % n
    tris, hints = _grid_strip(index, lambda i, j: np.append(ring[j] + ring[(j + 1) % n], 0.0))
    parts_pos, parts_uv = [pos], [uvs]
    base = len(pos)
    flat = []
    for row, tip, sign in ((0, bottom, -1.0), (nz - 1, top, 1.0)):
        if tip is None:
            flat.append((row, zs[row], sign))
            continue
        # A point on the axis, joined to the end ring.
        parts_pos.append(np.array([[0.0, 0.0, tip]]))
        parts_uv.append(np.array([[0.0 if sign < 0 else 1.0, 0.5]]))
        for j in range(n):
            tris.append((row * n + j, base, row * n + (j + 1) % n))
            hints.append(np.array([ring[j][0], ring[j][1], sign]))
        base += 1
    side = _orient(tris, np.vstack(parts_pos), np.asarray(hints))
    positions = np.vstack(parts_pos)
    normals = _vertex_normals(positions, side)
    all_pos, all_nrm, all_uv, all_tris = [positions], [normals], [np.vstack(parts_uv)], [side]
    for i, z, sign in flat:
        # A flat end with its own vertices (a crisp edge): a fan from the axis.
        cap = np.vstack([[0.0, 0.0, z], pos[i * n : (i + 1) * n]])
        fan = [(base, base + 1 + j, base + 1 + (j + 1) % n) for j in range(n)]
        local = np.vstack(all_pos + [cap])
        all_tris.append(_orient(fan, local, np.tile([0.0, 0.0, sign], (n, 1))))
        all_pos.append(cap)
        all_nrm.append(np.tile([0.0, 0.0, sign], (n + 1, 1)))
        all_uv.append(np.full((n + 1, 2), 0.5))
        base += n + 1
    return Geometry(np.vstack(all_pos), np.vstack(all_nrm), np.vstack(all_uv), np.vstack(all_tris).reshape(-1))


def _rounded_rows(z0: float, z1: float, bottom: float, top: float, step: float) -> tuple[np.ndarray, np.ndarray]:
    """Heights from z0 to z1 and the share of the full width at each, rounding off both ends.

    Over ``bottom`` above z0 and ``top`` below z1 the share falls to 0 along a superellipse
    quadrant (NERVE_END_EXPONENT), so the outline meets the axis square to it: a rounded end, no
    flat cap, no spike. Rows crowd towards the ends, where the outline turns fastest."""
    th = np.linspace(0.0, 0.5 * math.pi, NERVE_END_ROWS)
    rise = 1.0 - np.cos(th)  # 0 .. 1, dense near 0
    n = NERVE_END_EXPONENT
    share = (1.0 - (1.0 - rise) ** n) ** (1.0 / n)
    lo, hi = z0 + bottom * rise, z1 - top * rise[::-1]
    k = max(int(math.ceil((hi[0] - lo[-1]) / step)), 1)
    mid = np.linspace(lo[-1], hi[0], k + 1)[1:-1]
    zs = np.concatenate([lo, mid, hi])
    return zs, np.concatenate([share, np.ones(len(mid)), share[::-1]])


@functools.lru_cache(maxsize=None)
def nerve_profile(modiolus: Modiolus) -> tuple[np.ndarray, np.ndarray]:
    """Heights and radii (one column per azimuth) of the nerve's trunk in the modiolus.

    From the floor of the modiolus it fans out from the width of the nerve in the internal
    auditory canal towards the ganglion, filling part of the room the core leaves it at each
    azimuth: inside the core's side and inside the ganglion wherever the ganglion lies at that
    height. The room winds with the turns, so the trunk is lobed and twists as it rises; it
    tapers with the core and ends where the room runs out. Both ends are rounded off and close
    on the axis: the first and last rows have radius 0.
    """
    spiral = modiolus.spiral
    margin = 2 * p("neural_clearance") + p("neural_bone")
    t0, t1 = GANGLION_RAD
    phis = NERVE_PHIS
    z_floor = modiolus.z_bot + p("neural_clearance") + p("neural_bone")
    zs = np.linspace(z_floor, modiolus.z_top, NERVE_SAMPLES)
    room = np.zeros((len(zs), len(phis)))
    for j, phi in enumerate(phis):
        core_r = np.interp(zs, modiolus.zs, modiolus.radii(_azimuth_key(float(phi)))) - margin
        t = float(phi)
        while t <= t1:
            if t >= t0:
                uc, vc, a, b = ganglion_section(spiral, t)
                zc = float(spiral.center_z(t)) + vc
                # Inside the ganglion's inner edge level with it, and widening smoothly above and
                # below it, so the trunk curves round the ganglion instead of stepping.
                past = np.clip(np.abs(zs - zc) - (b + margin), 0.0, None)
                inner = float(spiral.center_radius(t)) + uc - a - margin + past**2 / p("cochlear_nerve_trunk_curvature")
                core_r = np.minimum(core_r, inner)
            t += 2 * math.pi
        room[:, j] = core_r
    fan = 0.5 * p("cochlear_nerve_diameter") + p("cochlear_nerve_fan") * (zs - z_floor)
    radius = np.minimum(fan[:, None], p("cochlear_nerve_fill") * room)
    # Smooth along the height and round the axis (never wider than the room).
    smooth = np.apply_along_axis(lambda c: _smooth(_smooth(c, 9), 9), 0, radius)
    ring = np.ones(5) / 5
    smooth = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 2, mode="wrap"), ring, mode="valid"), 1, smooth)
    radius = np.minimum(smooth, radius)
    ok = radius.min(axis=1) >= p("cochlear_nerve_min_radius")
    end = int(np.argmin(ok)) if not ok.all() else len(zs)
    zs, radius = zs[:end], radius[:end]
    # Rounded off at both ends: a dome over the modiolus's floor and a longer one at the top,
    # where the room runs out, instead of flat ends and a spike.
    rows, share = _rounded_rows(
        float(zs[0]), float(zs[-1]), p("cochlear_nerve_end_rounding"), p("cochlear_nerve_tip_rounding"), float(zs[1] - zs[0])
    )
    radius = np.column_stack([np.interp(rows, zs, radius[:, j]) for j in range(radius.shape[1])])
    return rows, radius * share[:, None]


def fascicle_grooves(zs: np.ndarray) -> np.ndarray:
    """Share of the radius cut away at each height and azimuth (columns NERVE_STEP_DEG apart):
    narrow grooves between broad bundles, turning with the nerve's twist and wandering a little
    with the surface relief, so they do not read as machined flutes."""
    phis = NERVE_PHIS
    twist = math.radians(p("cochlear_nerve_twist"))
    z = np.asarray(zs, dtype=float)[:, None]
    r = 0.5 * p("cochlear_nerve_diameter")
    pts = np.stack([r * np.cos(phis)[None].repeat(len(z), 0), r * np.sin(phis)[None].repeat(len(z), 0), z.repeat(len(phis), 1)], axis=2)
    wander = p("cochlear_nerve_groove_wander") * surface_relief(pts.reshape(-1, 3)).reshape(pts.shape[:2])
    lobes = p("cochlear_nerve_fascicles") * (phis[None] - twist * z) + wander
    groove = (0.5 + 0.5 * np.cos(lobes)) ** p("cochlear_nerve_groove_sharpness")
    vary = p("cochlear_nerve_groove_depth_variation")
    field = surface_relief(p("cochlear_nerve_groove_depth_scale") * pts.reshape(-1, 3)).reshape(pts.shape[:2])
    depth = (1.0 - vary) + vary * field
    return p("cochlear_nerve_groove") * groove * depth


def nerve_geometry(modiolus: Modiolus, grow: float = 0.0) -> Geometry:
    zs, radii = nerve_profile(modiolus)
    radii = radii * (1.0 - fascicle_grooves(zs))
    # The end rows are points on the axis; grown, those move out along it.
    return _tube(zs[1:-1], radii[1:-1] + grow, bottom=float(zs[0]) - grow, top=float(zs[-1]) + grow)


def nerve_below(capsule_bottom: float) -> Geometry:
    """The nerve below the capsule, on its way to the internal auditory canal: slightly oval,
    its long axis turning as it goes, as the nerve twists in the canal. Its ends are rounded off,
    the upper one facing the trunk's rounded base across the bony floor."""
    top = capsule_bottom - p("capsule_clearance")
    end = p("cochlear_nerve_end_rounding")
    # Rows enough for the grooves.
    zs, share = _rounded_rows(top - p("cochlear_nerve_shown"), top, end, end, p("cochlear_nerve_shown") / 40)
    phis = NERVE_PHIS
    twist = math.radians(p("cochlear_nerve_twist"))
    r0, oval = 0.5 * p("cochlear_nerve_diameter"), p("cochlear_nerve_ovality")
    radii = np.array([r0 * (1 + oval * np.cos(2 * (phis - twist * (z - top)))) for z in zs])
    radii = radii * share[:, None] * (1.0 - fascicle_grooves(zs))
    return _tube(zs[1:-1], radii[1:-1], bottom=float(zs[0]), top=float(zs[-1]))
