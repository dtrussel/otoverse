"""Cross-sections of the canal and its walls (scalae, partition, lateral wall, limbus) in the
meridional section frame."""

from __future__ import annotations

import functools
import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from .params import ARC_SAMPLES, kf, p
from .spiral import Spiral, smoothstep

# --------------------------------------------------------------------------
# Cross-sections, in the section frame at angle t: u radial (outward) from the canal's centre
# line, v axial (up) from the middle of the cochlear partition. A profile is a list of segments;
# each segment is a polyline. Vertices are not shared between segments, giving crisp edges
# where segments meet.
#
# The canal is the lamina's thickness tall at its lateral and modiolar walls. Above it the upper
# scalae (vestibuli and media) are a superellipse dome; below it the scala tympani is a
# superellipse floor. Each is as tall as its measured sectional area requires for the canal's
# width, and its depth may tilt so it is shallower laterally (a wedge).
# --------------------------------------------------------------------------

Profile = list[list[tuple[float, float]]]


def profile_points(profile: Profile) -> list[tuple[float, float]]:
    """A profile's points, segment after segment: one ring of a sweep."""
    return [pt for seg in profile for pt in seg]


def closed_band(side: list[tuple[float, float]], back: list[tuple[float, float]]) -> Profile:
    """A closed band: one side, a joint to the other side, that side running back, and a joint
    closing it."""
    return [side, [side[-1], back[0]], back, [back[-1], side[0]]]


def _arc(a0: float, a1: float, n: int, w: float, h: float) -> list[tuple[float, float]]:
    return [(w * math.cos(a), h * math.sin(a)) for a in np.linspace(a0, a1, n)]


def _fill(n: float) -> float:
    """Area of the superellipse |x|^n + |y|^n <= 1 over that of its bounding box."""
    return math.gamma(1 + 1 / n) ** 2 / math.gamma(1 + 2 / n)


def _tilt(lateral_ratio: float, w: float) -> float:
    """Slope b of the depth factor 1 + b*x (x = u / half width): it makes the depth 0.2 mm from
    the lateral wall ``lateral_ratio`` times that 0.2 mm from the modiolar wall, the stations of
    Avci et al. 2014. Being odd in x, it leaves the area unchanged."""
    x0 = max(1.0 - 0.2 / w, 0.3)
    return (lateral_ratio - 1.0) / ((lateral_ratio + 1.0) * x0)


def _thick(value: float) -> float:
    return max(value, p("min_drawn_thickness"))


@dataclass(frozen=True)
class Section:
    """The canal's cross-section at one angle."""

    w: float  # half the radial width
    lamina: float  # half the thickness of the osseous spiral lamina
    membrane: float  # half the drawn thickness of the basilar membrane
    st_depth: float  # central depth of the scala tympani below the lamina
    st_n: float
    st_tilt: float
    sv_height: float  # central height of the upper scalae above the lamina
    sv_n: float
    sv_tilt: float
    bm_width: float
    bridge: float
    crest: float  # width of the spiral ligament's basilar crest, from the membrane to the wall
    reissner: float  # angle of Reissner's membrane to the partition, radians

    @property
    def bm_lateral(self) -> float:
        """Where the basilar membrane ends laterally, on the spiral ligament's basilar crest."""
        return self.w - self.crest

    @property
    def bm_edge(self) -> float:
        """Where the basilar membrane begins: the lamina's lateral end."""
        return self.bm_lateral - self.bm_width

    @property
    def bm_centre(self) -> float:
        """The middle of the basilar membrane."""
        return self.bm_lateral - 0.5 * self.bm_width

    @property
    def lip(self) -> float:
        """The lateral end of the spiral limbus, medial to the bridge."""
        return self.bm_edge - self.bridge

    @property
    def taper_start(self) -> float:
        """Where the lamina starts to thin towards the basilar membrane."""
        return self.bm_edge - p("lamina_taper") * self.bridge

    def half_thickness(self, u: float) -> float:
        """Half the partition's thickness at u: the lamina's medially, thinning smoothly over the
        bridge to the basilar membrane's, which it keeps to its lateral end; over the basilar
        crest it thickens smoothly again to the lamina's at the lateral wall."""
        if u <= self.taper_start:
            return self.lamina
        if u >= self.bm_lateral:
            return self.membrane + (self.lamina - self.membrane) * smoothstep((u - self.bm_lateral) / self.crest)
        if u >= self.bm_edge:
            return self.membrane
        return self.lamina + (self.membrane - self.lamina) * smoothstep((u - self.taper_start) / (self.bm_edge - self.taper_start))

    def taper(self, u0: float, u1: float, side: float = 1.0, n: int = 0) -> list[tuple[float, float]]:
        """The partition's upper surface (side 1) or lower one (side -1) from u0 to u1, in n
        points (by default TAPER_SAMPLES + 1): the same count at every angle, as sweep needs."""
        n = n or TAPER_SAMPLES + 1
        return [(float(u), side * self.half_thickness(float(u))) for u in np.linspace(u0, u1, n)]

    def crest_surface(self, u0: float, u1: float, side: float = 1.0) -> list[tuple[float, float]]:
        """The partition's surface over the basilar crest, from u0 to u1, in CREST_SAMPLES + 1
        points: every structure that meets the crest samples it alike."""
        return self.taper(u0, u1, side, CREST_SAMPLES + 1)


TAPER_SAMPLES = 8  # points along the lamina's thinning edge
CREST_SAMPLES = 6  # points along the basilar crest's thickening


@functools.lru_cache(maxsize=None)
def section(spiral: Spiral, t: float) -> Section:
    w = float(spiral.half_width(t))
    st_n, sv_n = kf("scala_tympani_exponent", t), kf("scala_vestibuli_exponent", t)
    # The basilar membrane and the bridge to the lamina have similar widths (Raufer et al. 2020).
    bm = min(kf("basilar_membrane_width", t), (1.0 - p("lamina_min_share")) * w)
    # The basilar crest puts the membrane's middle at the measured distance from the lateral wall.
    # The lamina keeps its least share of the canal; where the canal is too narrow for both, the
    # bridge narrows first (to bridge_min_share of the membrane's width), then the crest.
    room = 2 * (1.0 - p("lamina_min_share")) * w - bm
    crest = min(kf("lateral_wall_to_basilar_membrane", t) - 0.5 * bm, room - p("bridge_min_share") * bm)
    crest = max(crest, p("min_drawn_thickness"))
    bridge = min(bm, room - crest)
    return Section(
        w=w,
        lamina=p("lamina_thickness") / 2,
        membrane=_thick(p("basilar_membrane_thickness")) / 2,
        st_depth=kf("scala_tympani_area", t) / (2 * w * _fill(st_n)),
        st_n=st_n,
        st_tilt=_tilt(kf("scala_tympani_lateral_ratio", t), w),
        sv_height=kf("scala_vestibuli_media_area", t) / (2 * w * _fill(sv_n)),
        sv_n=sv_n,
        sv_tilt=_tilt(kf("scala_vestibuli_lateral_ratio", t), w),
        bm_width=bm,
        bridge=bridge,
        crest=crest,
        reissner=math.radians(kf("reissner_angle", t)),
    )


def basilar_membrane_midline(spiral: Spiral, ts: np.ndarray) -> np.ndarray:
    """OCF points along the middle of the basilar membrane at the angles ts."""
    out = []
    for t in ts:
        sec = section(spiral, float(t))
        out.append(spiral.point(float(t), sec.bm_centre, 0.0))
    return np.array(out)


def polyline_length(points: np.ndarray) -> float:
    """The length of a polyline through the given points."""
    return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())


def bisect(below: Callable[[float], bool], lo: float, hi: float, iterations: int) -> tuple[float, float]:
    """Narrows [lo, hi] by halving it ``iterations`` times about where ``below`` turns from true
    (at lo) to false (at hi)."""
    for _ in range(iterations):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if below(mid) else (lo, mid)
    return lo, hi


@functools.lru_cache(maxsize=None)
def hook_start(spiral: Spiral) -> float:
    """The angle (negative, radians) of the hook's basal tip: where the basilar membrane, measured
    along its middle, lies hook_length basal to 0 deg."""

    def length(t0: float) -> float:
        return polyline_length(basilar_membrane_midline(spiral, np.linspace(t0, 0.0, 200)))

    lo = -math.pi / 2
    if not (length(lo) > p("hook_length")):
        raise ValueError("the hook is longer than a quarter turn")
    lo, hi = bisect(lambda t: not (length(t) < p("hook_length")), lo, 0.0, 50)
    return 0.5 * (lo + hi)


def hook_tip_scale(spiral: Spiral, t: float) -> float:
    """The size of the canal's cross-section at angle t as a fraction of its full size: 1, but
    closing towards the hook's tip over hook_tip_taper."""
    x = (t - hook_start(spiral)) / math.radians(p("hook_tip_taper"))
    if x >= 1.0:
        return 1.0
    return p("hook_tip_size") + (1.0 - p("hook_tip_size")) * math.sin(0.5 * math.pi * max(x, 0.0))


def close_at_hook_tip(profile_fn: Callable[[Spiral, float], Profile], lead: float = 0.0) -> Callable[[Spiral, float], Profile]:
    """The profile, shrunk towards the middle of the basilar membrane by hook_tip_scale. Every
    structure shrinks about that one point, so they close together without crossing, and the
    membrane's middle, along which its length is measured, stays where it is. With ``lead`` (an
    angle) it closes that much further out: for the cavity round the canal."""

    def closing(spiral: Spiral, t: float) -> Profile:
        profile, scale = profile_fn(spiral, t), hook_tip_scale(spiral, t + lead)
        if scale == 1.0:
            return profile
        u0 = section(spiral, t).bm_centre
        return [[(u0 + scale * (u - u0), scale * v) for u, v in seg] for seg in profile]

    return closing


def _wall(sec: Section, upper: bool, a: float, grow: float) -> tuple[float, float]:
    """A point of the canal's wall, grown by ``grow`` (negative: inset), at parameter a in
    [0, pi]: 0 at the lateral wall, pi/2 at the top (or bottom), pi at the modiolar wall."""
    n = sec.sv_n if upper else sec.st_n
    c, s = math.cos(a), abs(math.sin(a))
    x = math.copysign(abs(c) ** (2 / n), c)
    y = s ** (2 / n)
    if upper:
        return (sec.w + grow) * x, sec.lamina + (sec.sv_height + grow) * y * (1 + sec.sv_tilt * x)
    return (sec.w + grow) * x, -sec.lamina - (sec.st_depth + grow) * y * (1 + sec.st_tilt * x)


def _dome(sec: Section, a0: float, a1: float, n: int, grow: float = 0.0) -> list[tuple[float, float]]:
    return [_wall(sec, True, float(a), grow) for a in np.linspace(a0, a1, n)]


def _floor(sec: Section, a0: float, a1: float, n: int, grow: float = 0.0) -> list[tuple[float, float]]:
    return [_wall(sec, False, float(a), grow) for a in np.linspace(a0, a1, n)]


def canal_outline(spiral: Spiral, t: float, grow: float = 0.0, samples: int = ARC_SAMPLES) -> list[tuple[float, float]]:
    """The whole canal, closed (its first point repeated), counter-clockwise from the lateral
    wall at the top of the lamina."""
    sec = section(spiral, t)
    ring = [*_dome(sec, 0.0, math.pi, samples, grow), *_floor(sec, math.pi, 0.0, samples, grow)]
    return [*ring, ring[0]]


def section_extent(spiral: Spiral, t: float) -> tuple[float, float, float]:
    """Half width, height above the partition and depth below it, at the canal's middle."""
    sec = section(spiral, t)
    return sec.w, sec.lamina + sec.sv_height, sec.lamina + sec.st_depth


def _limbus(spiral: Spiral, t: float) -> list[tuple[float, float]]:
    """Spiral limbus outline on the lamina, medial to the bridge: foot, crest, lip, heel.

    Reissner's membrane attaches at the lip, its upper lateral corner.
    """
    sec = section(spiral, t)
    c = p("contact_gap")
    lu = sec.lip
    width = p("limbus_width") * (lu + sec.w)
    # Never taller than half its width, so it stays a mound where the lamina narrows near the apex.
    height = _thick(min(p("limbus_height"), 0.5 * width))
    base = sec.lamina + c
    # Illustrative shape: the crest 45 % of the way in from the lateral side, the lip at 75 % height.
    return [(lu - width, base), (lu - 0.45 * width, base + height), (lu - c, base + 0.75 * height), (lu - c, base)]


def _reissner_meets(spiral: Spiral, t: float, inset: float, shift: float) -> tuple[float, tuple[float, float]]:
    """Where Reissner's membrane, moved down by ``shift`` (perpendicular to it), meets the dome
    inset by ``inset``: the parameter and the point. The membrane runs straight from the
    limbus's lip up to the lateral wall at its angle to the partition."""
    sec = section(spiral, t)
    lip = _limbus(spiral, t)[2]
    ca, sa = math.cos(sec.reissner), math.sin(sec.reissner)
    lu, lv = lip[0] + shift * sa, lip[1] - shift * ca

    def above(a: float) -> float:
        u, v = _wall(sec, True, a, -inset)
        return (v - lv) * ca - (u - lu) * sa

    # Over the lip the dome lies above the membrane; at the lateral wall, below it.
    r = min(max(lu / (sec.w - inset), -1.0), 1.0)
    lo, hi = 0.0, math.acos(math.copysign(abs(r) ** (sec.sv_n / 2), r))
    if not (above(lo) < 0 < above(hi)):
        raise ValueError("Reissner's membrane misses the lateral wall")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if above(mid) < 0 else (lo, mid)
    a = 0.5 * (lo + hi)
    return a, _wall(sec, True, a, -inset)


def _stria_inset(spiral: Spiral, t: float) -> float:
    """How far the scala media's lateral wall lies inside the canal: room for the stria."""
    return _thick(p("stria_thickness")) + 2 * p("contact_gap")


def profile_scala_tympani(spiral: Spiral, t: float) -> Profile:
    """The floor from the modiolar to the lateral wall; the roof is the partition: the basilar
    crest, the basilar membrane, then the lamina, which thins towards the membrane."""
    sec = section(spiral, t)
    floor = _floor(sec, math.pi, 0.0, ARC_SAMPLES)
    crest = sec.crest_surface(sec.w, sec.bm_lateral, -1.0)[1:]
    return [floor, [floor[-1], *crest, *sec.taper(sec.bm_edge, sec.taper_start, -1.0), floor[0]]]


def profile_scala_vestibuli(spiral: Spiral, t: float) -> Profile:
    sec = section(spiral, t)
    c = p("contact_gap")
    a_r, attach = _reissner_meets(spiral, t, 0.0, 0.0)
    arc = _dome(sec, a_r, math.pi, ARC_SAMPLES)
    arc[0] = attach
    foot, crest, lip, _ = _limbus(spiral, t)
    # Over the limbus, a contact gap above it, to Reissner's attachment on its lip.
    over = _offset_polyline([foot, crest, lip], c)
    over = [(over[0][0], sec.lamina), *over]
    return [arc, [arc[-1], over[0]], over, [over[-1], attach]]


def _offset_polyline(pts: list[tuple[float, float]], d: float) -> list[tuple[float, float]]:
    """The polyline moved by d to its left (above, for one running towards +u), mitred at corners."""
    q = np.array(pts, dtype=float)
    e = np.diff(q, axis=0)
    n = np.column_stack([-e[:, 1], e[:, 0]]) / np.linalg.norm(e, axis=1, keepdims=True)
    out = [q[0] + d * n[0]]
    for k in range(1, len(q) - 1):
        m = n[k - 1] + n[k]
        if not (np.dot(m, n[k]) > 0.5):
            raise ValueError("corner too sharp for a mitred offset")
        out.append(q[k] + d * m / np.dot(m, n[k]))
    out.append(q[-1] + d * n[-1])
    return [(float(u), float(v)) for u, v in out]


STRIA_SAMPLES = 10


def profile_stria(spiral: Spiral, t: float) -> Profile:
    """A band on the lateral wall of the scala media, from above the spiral prominence to Reissner's
    membrane."""
    sec = section(spiral, t)
    c = p("contact_gap")
    d = _stria_inset(spiral, t)
    a_in, _ = _reissner_meets(spiral, t, d - c, c)
    a_out, _ = _reissner_meets(spiral, t, c, c)
    # The lower end, a fraction of the way from the basilar membrane up to Reissner's attachment.
    top = _reissner_meets(spiral, t, 0.0, 0.0)[1][1]
    target = sec.membrane + p("stria_lower_end") * (top - sec.membrane)
    lo, hi = 0.0, a_out
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if _wall(sec, True, mid, -c)[1] < target else (lo, mid)
    a0 = 0.5 * (lo + hi)
    inner = _dome(sec, a0, a_in, STRIA_SAMPLES, -(d - c))
    outer = _dome(sec, a0, a_out, STRIA_SAMPLES, -c)[::-1]
    return closed_band(inner, outer)


def band_midpoint(profile: Profile, k: int) -> tuple[float, float]:
    """For a band profile (closed_band: inner side, joint, outer side reversed, joint): the point midway between
    the k-th inner point and the outer point facing it. It lies inside the band."""
    inner, _, outer, _ = profile
    (u0, v0), (u1, v1) = inner[k], outer[len(outer) - 1 - k]
    return (u0 + u1) / 2, (v0 + v1) / 2


def _ligament_thickness(spiral: Spiral, t: float) -> float:
    s = float(spiral.fraction(t))
    return _thick(
        p("spiral_ligament_thickness_base")
        + (p("spiral_ligament_thickness_apex") - p("spiral_ligament_thickness_base")) * s
    )


LIGAMENT_SAMPLES = 32


def _ligament_sides(spiral: Spiral, t: float, grow: float = 0.0):
    """Inner and outer side of the spiral ligament, bottom to top, the outer one grown by ``grow``.

    The inner side lines the canal's lateral wall, a contact gap away; the outer side lies the
    ligament's thickness further out along the wall's normal, thickest at the partition and
    thinning towards both ends.
    """
    sec = section(spiral, t)
    c = p("contact_gap")
    above, below = math.radians(p("spiral_ligament_extent")), math.radians(p("spiral_ligament_extent_below"))
    thickness, taper = _ligament_thickness(spiral, t), p("spiral_ligament_taper")
    half = LIGAMENT_SAMPLES // 2
    # Below the partition it ends at the round window's plane, or at the partition in the hook;
    # its thinning keeps the full extent, so there it ends cut, not tapered.
    params = [(False, float(a)) for a in np.linspace(_ligament_below(spiral, t), 0.0, half)] + [
        (True, float(a)) for a in np.linspace(0.0, above, half)
    ]
    eps = 1e-4
    inner, outer, tangents = [], [], []
    for upper, a in params:
        u, v = _wall(sec, upper, a, c)
        # Tangent along the outline's counter-clockwise direction: up the lateral wall.
        a_lo, a_hi = max(a - eps, 0.0), a + eps
        (u0, v0), (u1, v1) = _wall(sec, upper, a_lo, c), _wall(sec, upper, a_hi, c)
        du, dv = (u1 - u0, v1 - v0) if upper else (u0 - u1, v0 - v1)
        norm = math.hypot(du, dv)
        nu, nv = dv / norm, -du / norm
        k = thickness * (taper + (1 - taper) * math.cos(0.5 * math.pi * a / (above if upper else below))) + grow
        inner.append((u, v))
        outer.append((u + k * nu, v + k * nv))
        tangents.append((du / norm, dv / norm))
    # Grown, the ends also move out along the wall, so the grown outline clears the end faces.
    (u0, v0), (t0u, t0v) = outer[0], tangents[0]
    (u1, v1), (t1u, t1v) = outer[-1], tangents[-1]
    outer[0], outer[-1] = (u0 - grow * t0u, v0 - grow * t0v), (u1 + grow * t1u, v1 + grow * t1v)
    return inner, outer


def _ligament_below(spiral: Spiral, t: float) -> float:
    """How far the spiral ligament reaches below the partition at angle t: its full extent where
    the scala tympani is, down to where the scala's lateral wall meets the round window's plane
    near the window, and only spiral_ligament_extent_hook in the hook basal to it."""
    full, least = math.radians(p("spiral_ligament_extent_below")), math.radians(p("spiral_ligament_extent_hook"))
    sec, c = section(spiral, t), p("contact_gap")

    def lines_the_scala(a: float) -> bool:
        u, v = _wall(sec, False, a, c)
        floor = window_floor(spiral, t, u, -WINDOW_LIGAMENT_MARGIN)
        return floor is None or v >= floor

    if lines_the_scala(full):
        return full
    if not lines_the_scala(least):
        return least
    return bisect(lines_the_scala, least, full, 30)[0]


def _beyond(sec: Section, upper: bool, a: float, grow: float, distance: float) -> float:
    """The wall parameter about ``distance`` further along the wall (grown by ``grow``) than a."""
    eps = 1e-4
    (u0, v0), (u1, v1) = _wall(sec, upper, a - eps, grow), _wall(sec, upper, a + eps, grow)
    speed = math.hypot(u1 - u0, v1 - v0) / (2 * eps)
    return min(a + distance / speed, 0.5 * (a + math.pi))


def profile_spiral_ligament(spiral: Spiral, t: float) -> Profile:
    """A crescent between the canal's lateral wall and the bone."""
    inner, outer = _ligament_sides(spiral, t)
    return closed_band(inner, outer[::-1])


Outline = list[tuple[float, float]]


def _bony_canal_parts(spiral: Spiral, t: float, grow: float, samples: int) -> tuple[Outline, Outline, Outline]:
    """The bony canal's outline in three runs: the ligament's outer side, the dome above it and
    the floor below it, from the modiolar wall to the ligament's lower end."""
    sec = section(spiral, t)
    c = p("contact_gap")
    _, outer = _ligament_sides(spiral, t, grow)
    above, below = math.radians(p("spiral_ligament_extent")), _ligament_below(spiral, t)
    # The rest of the wall starts past the ligament's ends, by more than the growth.
    above, below = (_beyond(sec, up, a, c + grow, 1.5 * grow) for up, a in ((True, above), (False, below)))
    return outer, _dome(sec, above, math.pi, samples, c + grow), _floor(sec, math.pi, below, samples, c + grow)


def bony_canal_outline(spiral: Spiral, t: float, grow: float, samples: int = 12) -> Outline:
    """The canal and the spiral ligament together, grown by ``grow``: the outline of the bone's
    cavity. It hugs the canal except where the ligament lies on its lateral side."""
    outer, dome, floor = _bony_canal_parts(spiral, t, grow, samples)
    return [*outer, *dome, *floor]


def capsule_cavity_outline(spiral: Spiral, t: float, grow: float, samples: int = 24) -> Outline:
    """The bony canal's outline (bony_canal_outline), its floor risen where the scala tympani has
    ended: the otic capsule's cavity."""
    sec, c = section(spiral, t), p("contact_gap")
    outer, dome, floor = _bony_canal_parts(spiral, t, grow, samples)
    # Where there is no scala tympani (beyond the round window's plane, past the membrane), the
    # floor rises to the plane, and no higher than just under the partition: bone fills the hook
    # under its partition. Its last point, by the ligament's end, stays on the wall to clear it,
    # and the risen floor stays below it, so the outline does not zigzag there.
    window = round_window(spiral)
    beyond = window.gap + window.thickness + grow
    ceiling = min(-(sec.lamina + c + grow), floor[-1][1])
    for k, (u, v) in enumerate(floor[:-1]):
        plane = window_floor(spiral, t, u, beyond)
        if plane is not None and v < ceiling:
            floor[k] = (u, min(ceiling, max(v, plane)))
    return [*outer, *dome, *floor]


def profile_limbus(spiral: Spiral, t: float) -> Profile:
    pts = _limbus(spiral, t)
    return [[pts[i], pts[(i + 1) % 4]] for i in range(4)]


def _plate(u0: float, u1: float, thickness: float) -> Profile:
    g = thickness / 2
    a, b, c, d = (u0, -g), (u1, -g), (u1, g), (u0, g)
    return [[a, b], [b, c], [c, d], [d, a]]


def profile_osl(spiral: Spiral, t: float) -> Profile:
    """A plate from the modiolar wall, thinning over the bridge to the basilar membrane's edge."""
    sec = section(spiral, t)
    u0, e, g, m = -sec.w * 0.995, sec.bm_edge, sec.lamina, sec.membrane
    lower = [(u0, -g), *sec.taper(sec.taper_start, e, -1.0)]
    upper = [*sec.taper(e, sec.taper_start), (u0, g)]
    return [lower, [lower[-1], (e, m)], upper, [upper[-1], lower[0]]]


def profile_basilar_membrane(spiral: Spiral, t: float) -> Profile:
    sec = section(spiral, t)
    return _plate(sec.bm_edge, sec.bm_lateral, 2 * sec.membrane)


def profile_basilar_crest(spiral: Spiral, t: float) -> Profile:
    """The spiral ligament's basilar crest: from a contact gap lateral to the basilar membrane to
    the canal's lateral wall, a contact gap inside the partition's surfaces, which thicken from
    the membrane's thickness to the lamina's at the wall."""
    sec = section(spiral, t)
    c = p("contact_gap")
    upper = [(u, v - c) for u, v in sec.crest_surface(sec.bm_lateral + c, sec.w)]
    lower = [(u, -v) for u, v in upper[::-1]]
    return closed_band(lower, upper)


def profile_full(spiral: Spiral, t: float) -> Profile:
    return [canal_outline(spiral, t)]


# --------------------------------------------------------------------------
# Round window (research: docs/science/research/basal-hook-and-round-window.md)
#
# The scala tympani ends at the round window: an oblique plane through it at round_window_tilt to
# its centre line. Each point of its section meets the plane at an angle of its own; the scala is
# swept from there, so its basal end is the plane's cut through it. The membrane is an ellipse on
# that cut, of the measured shape, as large as fits inside it, centred at 0 deg; around it the
# cut stands for the bone that closes the rest (crista fenestrae, the hook's wall). The partition
# and the scala vestibuli run on into the hook.
# --------------------------------------------------------------------------

MEMBRANE_SAMPLES = 64
# The spiral ligament stops this far short of the round window's plane, inside the scala tympani,
# so the oblique end of the scala, swept between rings, stays clear of it (rendering only).
WINDOW_LIGAMENT_MARGIN = 0.1
# How far either side of 0 deg the round window's plane is looked for, and stands for the end of
# the scala tympani: it would meet the canal again in other turns.
WINDOW_REACH = math.radians(45.0)


@dataclass(frozen=True)
class RoundWindow:
    normal: np.ndarray  # unit, out of the scala tympani: down and towards the hook
    angles: tuple[float, ...]  # where each point of the scala tympani's section meets the plane
    centre: np.ndarray  # the membrane's centre, on the plane (OCF)
    long: np.ndarray  # unit, in the plane: the membrane's long axis, along the canal
    short: np.ndarray  # unit, in the plane, across the canal
    half_long: float
    half_short: float

    @property
    def gap(self) -> float:
        """How far outside the cut the membrane is drawn: a contact gap."""
        return p("contact_gap")

    @property
    def thickness(self) -> float:
        """The drawn membrane's thickness."""
        return p("min_drawn_thickness")

    @property
    def drawn_centre(self) -> np.ndarray:
        """The middle of the drawn membrane: on its centre line, halfway through its thickness."""
        return self.centre + self.normal * (self.gap + 0.5 * self.thickness)

    def membrane(self) -> np.ndarray:
        """The membrane's edge: a ring of OCF points on the plane."""
        a = np.linspace(0.0, 2 * math.pi, MEMBRANE_SAMPLES, endpoint=False)
        return (
            self.centre[None, :]
            + np.outer(self.half_long * np.cos(a), self.long)
            + np.outer(self.half_short * np.sin(a), self.short)
        )


def window_floor(spiral: Spiral, t: float, u: float, offset: float) -> float | None:
    """The height v at which the round window's plane, moved ``offset`` out of the scala tympani,
    lies at (t, u): below it is beyond the window, where the scala tympani has ended. None away
    from the window, where the plane would meet other parts of the canal."""
    if not (-WINDOW_REACH < t < WINDOW_REACH):
        return None
    w = round_window(spiral)
    return float((w.normal @ w.centre + offset - w.normal @ spiral.point(t, u, 0.0)) / w.normal[2])


def _flat_scala_tympani(spiral: Spiral, t: float) -> list[tuple[float, float]]:
    return profile_points(profile_scala_tympani(spiral, t))


def scala_tympani_floor(sec: Section, u: float) -> float:
    """The height v of the scala tympani's floor at u."""
    x = min(max(u / sec.w, -1.0), 1.0)
    return _wall(sec, False, math.acos(math.copysign(abs(x) ** (sec.st_n / 2), x)), 0.0)[1]


def scala_tympani_centre(spiral: Spiral, t: float) -> np.ndarray:
    """The middle of the scala tympani at angle t: halfway down its depth at the canal's middle."""
    sec = section(spiral, t)
    return spiral.point(t, 0.0, -(sec.lamina + 0.5 * sec.st_depth))


def _plane_crossings(spiral: Spiral, point: np.ndarray, normal: np.ndarray) -> tuple[float, ...]:
    """For each point of the scala tympani's section, the angle at which it meets the plane."""
    out = []
    for j in range(len(_flat_scala_tympani(spiral, 0.0))):

        def side(t: float) -> float:
            return float(normal @ (spiral.point(t, *_flat_scala_tympani(spiral, t)[j]) - point))

        if not (side(-WINDOW_REACH) > 0 > side(WINDOW_REACH)):
            raise ValueError("the round window's plane misses the scala tympani")
        lo, hi = bisect(lambda t: side(t) > 0, -WINDOW_REACH, WINDOW_REACH, 40)
        out.append(0.5 * (lo + hi))
    return tuple(out)


def _cut_outline(spiral: Spiral, angles: tuple[float, ...]) -> np.ndarray:
    """The scala tympani's points at their crossing angles: its cut by the plane (OCF)."""
    return np.array([spiral.point(a, *_flat_scala_tympani(spiral, a)[j]) for j, a in enumerate(angles)])


def _clearance(poly: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """Signed distance from 2D points to a closed polygon's outline: positive inside."""
    a, e = poly, np.roll(poly, -1, axis=0) - poly
    w = pts[:, None, :] - a[None, :, :]
    k = np.clip((w * e[None]).sum(axis=2) / np.maximum((e * e).sum(axis=1), 1e-18)[None], 0.0, 1.0)
    d = np.sqrt(((w - e[None] * k[..., None]) ** 2).sum(axis=2)).min(axis=1)
    y, x = pts[:, 1:2], pts[:, 0:1]
    crosses = (a[None, :, 1] > y) != (a[None, :, 1] + e[None, :, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        x_at = a[None, :, 0] + (y - a[None, :, 1]) * e[None, :, 0] / e[None, :, 1]
    inside = (crosses & (x < x_at)).sum(axis=1) % 2 == 1
    return np.where(inside, d, -d)


def _inscribed_ellipse(poly: np.ndarray, aspect: float, margin: float) -> tuple[float, float, float]:
    """The largest ellipse of the given aspect (long along y over short along x) that keeps
    ``margin`` from a polygon's outline: its centre (x, y) and half long axis. A grid search over
    centres, refined twice, with the size found by bisection at each."""
    a = np.linspace(0.0, 2 * math.pi, MEMBRANE_SAMPLES, endpoint=False)

    def size(cx: float, cy: float) -> float:
        def fits(r: float) -> bool:
            pts = np.column_stack([cx + r / aspect * np.cos(a), cy + r * np.sin(a)])
            return bool(_clearance(poly, pts).min() >= margin)

        return bisect(fits, 0.0, float(np.ptp(poly[:, 1])), 20)[0]

    (x0, x1), (y0, y1) = (float(poly[:, 0].min()), float(poly[:, 0].max())), (float(poly[:, 1].min()), float(poly[:, 1].max()))
    best = (0.0, 0.5 * (x0 + x1), 0.5 * (y0 + y1))
    span_x, span_y = 0.25 * (x1 - x0), 0.5 * (y1 - y0)
    for _ in range(3):
        _, bx, by = best
        for cx in np.linspace(bx - span_x, bx + span_x, 5):
            for cy in np.linspace(by - span_y, by + span_y, 9):
                r = size(float(cx), float(cy))
                if r > best[0]:
                    best = (r, float(cx), float(cy))
        span_x, span_y = span_x / 2, span_y / 4
    r, cx, cy = best
    return cx, cy, r


@functools.lru_cache(maxsize=None)
def round_window(spiral: Spiral) -> RoundWindow:
    """The round window: its plane, tilted round_window_tilt to the scala tympani's centre line,
    placed along the canal so the membrane's centre lies at 0 deg (Verbist et al. 2010)."""
    d = math.radians(0.5)
    origin = scala_tympani_centre(spiral, 0.0)
    tangent = scala_tympani_centre(spiral, d) - scala_tympani_centre(spiral, -d)
    tangent = tangent / np.linalg.norm(tangent)
    up = np.array([0.0, 0.0, 1.0])
    up = up - (up @ tangent) * tangent
    up = up / np.linalg.norm(up)
    tilt = math.radians(p("round_window_tilt"))
    normal = -math.sin(tilt) * tangent - math.cos(tilt) * up
    # In-plane axes: across the canal (the radial direction at 0 deg) and along it.
    radial = np.array([1.0, 0.0, 0.0])
    short = radial - (radial @ normal) * normal
    short = short / np.linalg.norm(short)
    long = np.cross(normal, short)
    aspect = p("round_window_aspect")

    def window(shift: float) -> tuple[RoundWindow, float]:
        point = origin + shift * tangent
        angles = _plane_crossings(spiral, point, normal)
        cut = _cut_outline(spiral, angles)
        cx, cy, r = _inscribed_ellipse(np.column_stack([cut @ short, cut @ long]), aspect, p("contact_gap"))
        centre = cx * short + cy * long + float(point @ normal) * normal
        w = RoundWindow(normal, angles, centre, long, short, r, r / aspect)
        return w, math.atan2(centre[1], centre[0])

    # The centre's angle changes with the shift by about one over the radius: a few secant steps.
    slope = float(np.hypot(origin[0], origin[1]))
    shift, (w, az) = 0.0, window(0.0)
    for _ in range(8):
        if abs(az) < 1e-6:
            break
        prev = shift
        shift -= az * slope
        w, az_new = window(shift)
        if az_new != az:
            slope = (shift - prev) / (az_new - az)
        az = az_new
    return w
