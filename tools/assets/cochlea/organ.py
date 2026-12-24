"""The organ of Corti and the tectorial membrane on the basilar membrane, and the scala media,
which wraps round them."""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass

import numpy as np

from .canal import Profile, _dome, _limbus, _offset_polyline, _reissner_meets, _stria_inset, hook_start, section
from .meshing import Geometry, _inward, _merge, sweep_from_hook
from .params import kf, p
from .spiral import Spiral

# --------------------------------------------------------------------------
# Organ of Corti and tectorial membrane (research: docs/science/research/organ-of-corti.md)
#
# The organ is one solid on the basilar membrane, from the inner hair cell over the tympanic lip to
# the Claudius cells, with the tunnel of Corti as a cavity: a triangle between the inner and outer
# pillar cells, sized from the measured pillar geometry (Giese et al. 2024). Its top follows the
# reticular lamina over the hair cells and rises to the Hensen's cells. The tectorial membrane hangs
# from the spiral limbus over the inner sulcus and the organ, a subtectorial gap above it.
# --------------------------------------------------------------------------

ORGAN_SMOOTHING = 2  # rounds of corner cutting on the organ's top
TECTORIAL_SAMPLES = 12  # points along the tectorial membrane's underside over the organ


def _chaikin(pts: list[tuple[float, float]], rounds: int) -> list[tuple[float, float]]:
    """Corner cutting with fixed ends: a smooth curve inside the control polygon's hull."""
    q = np.array(pts, dtype=float)
    for _ in range(rounds):
        a, b = q[:-1], q[1:]
        cut = np.empty((2 * len(a), 2))
        cut[0::2], cut[1::2] = 0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b
        q = np.vstack([q[:1], cut[1:-1], q[-1:]])
    return [(float(u), float(v)) for u, v in q]


@dataclass(frozen=True)
class Organ:
    """The organ of Corti at one angle, in the section frame."""

    floor: list[tuple[float, float]]  # medial to lateral, on the lamina then the basilar membrane
    top: list[tuple[float, float]]  # medial to lateral, from the floor's first point to its last
    tunnel: list[tuple[float, float]]  # the tunnel of Corti: inner foot, outer foot, apex
    tunnel_floor: float  # width of the pillar cells' base
    pillar_head: tuple[float, float]  # where the pillars meet, on the reticular lamina
    pillar_foot_out: tuple[float, float]  # the outer pillar's foot, on the basilar membrane
    hensen: tuple[float, float]  # the top of the Hensen's cells
    shoulder: float  # where its top, rising from the medial end, reaches the inner hair cell
    height: float

    @property
    def outline(self) -> list[tuple[float, float]]:
        """Closed, counter-clockwise, its first point not repeated."""
        return [*self.floor, *self.top[::-1][1:-1]]


@functools.lru_cache(maxsize=None)
def organ_of_corti(spiral: Spiral, t: float) -> Organ:
    sec = section(spiral, t)
    c = p("contact_gap")
    e, bm = sec.bm_edge, sec.bm_width
    on_bm = sec.membrane + c

    def on_partition(u: float) -> float:
        return sec.half_thickness(u) + c

    # The tunnel: base, apex angle and the ratio of its sides give the triangle.
    base = kf("pillar_share", t) * bm
    apex_angle, ratio = math.radians(kf("pillar_angle", t)), kf("pillar_ratio", t)
    at_inner = math.atan2(ratio * math.sin(apex_angle), 1.0 - ratio * math.cos(apex_angle))
    inner_len = base * math.sin(math.pi - apex_angle - at_inner) / math.sin(apex_angle)
    foot_in, foot_out = np.array([e + c, on_bm]), np.array([e + c + base, on_bm])
    apex = foot_in + inner_len * np.array([math.cos(at_inner), math.sin(at_inner)])
    tunnel_height = float(apex[1] - on_bm)
    wall = max(p("tunnel_wall") * tunnel_height, p("min_tunnel_wall"))
    tri = np.array([foot_in, foot_out, apex])
    opposite = np.linalg.norm(np.roll(tri, -1, axis=0) - np.roll(tri, 1, axis=0), axis=1)
    incentre = (opposite[:, None] * tri).sum(axis=0) / opposite.sum()
    inradius = base * tunnel_height / opposite.sum()
    if not (inradius > 1.5 * wall):
        raise ValueError("tunnel of Corti too small for its walls")
    cavity = incentre + (tri - incentre) * (inradius - wall) / inradius
    head = (float(apex[0]), float(apex[1]) + wall)

    # Its extent and height: the measured width-to-height ratio of the whole organ.
    # Near the apex, where the bridge is narrow, no further than just past the limbus's lip.
    u_med = max(e - p("organ_medial_reach") * base, sec.lip + 3 * c)
    u_lat = min(e + p("organ_lateral_reach") * bm, sec.w - _stria_inset(spiral, t) - 3 * c)
    height = (u_lat - u_med) / kf("organ_of_corti_aspect", t)
    slope = math.tan(math.radians(kf("reticular_lamina_slope", t)))

    def lamina(u: float) -> float:
        return head[1] + (u - head[0]) * slope

    # Illustrative proportions: the inner hair cell 0.3 tunnel widths medial to the lip, the outer
    # hair cells over 45 % of the way from the pillars to the organ's end, the Hensen's cells' top
    # at 62 %, the Claudius cells low beyond them.
    u_ihc = e - 0.3 * base
    u_ohc = head[0] + 0.45 * (u_lat - head[0])
    u_hensen = head[0] + 0.62 * (u_lat - head[0])
    v_ihc = max(lamina(u_ihc), on_partition(u_ihc) + 0.25 * height)
    v_hensen = max(on_bm + height, lamina(u_ohc) + 0.1 * height)
    floor = [(u, v + c) for u, v in sec.taper(u_med, e, n=4)] + [(u_lat, on_bm)]
    # From the floor's medial end round to its lateral end: its corners rounded off too, so the
    # organ rises from the partition as a mound rather than a slab with upright ends.
    control = [
        floor[0],
        (u_med + 0.15 * (u_ihc - u_med), on_partition(u_med) + 0.6 * (v_ihc - on_partition(u_med))),
        (u_med + 0.4 * (u_ihc - u_med), v_ihc),
        (u_ihc, v_ihc),
        head,
        (u_ohc, lamina(u_ohc)),
        (u_hensen, v_hensen),
        (u_hensen + 0.55 * (u_lat - u_hensen), on_bm + 0.45 * height),
        (u_lat - 0.02 * (u_lat - u_hensen), on_bm + 0.15 * height),
        floor[-1],
    ]
    top = _chaikin(control, ORGAN_SMOOTHING)
    return Organ(
        floor=floor,
        top=top,
        tunnel=[(float(u), float(v)) for u, v in cavity],
        tunnel_floor=base,
        pillar_head=head,
        pillar_foot_out=(float(foot_out[0]), float(foot_out[1])),
        hensen=(u_hensen, v_hensen),
        shoulder=control[2][0],
        height=v_hensen - on_bm,
    )


def _top_at(poly: list[tuple[float, float]], u: float) -> float:
    """The highest point of a polyline or outline at u (-inf where it does not reach)."""
    best = -math.inf
    for (u0, v0), (u1, v1) in zip(poly, poly[1:] + poly[:1]):
        lo, hi = min(u0, u1), max(u0, u1)
        if lo <= u <= hi and hi > lo:
            best = max(best, v0 + (u - u0) / (u1 - u0) * (v1 - v0))
    return best


@functools.lru_cache(maxsize=None)
def tectorial_outline(spiral: Spiral, t: float) -> list[tuple[float, float]]:
    """Closed outline of the tectorial membrane (first point not repeated): its underside from the
    limbus to its lateral edge over the Hensen's cells, then its upper side back.

    Its medial end lies on the limbus's lateral face a contact gap away, below Reissner's
    attachment; over the organ its underside keeps the subtectorial gap, and its upper side keeps
    clear of Reissner's membrane.
    """
    sec = section(spiral, t)
    c, gap = p("contact_gap"), p("subtectorial_gap")
    o = organ_of_corti(spiral, t)
    foot, _, lip, _ = _limbus(spiral, t)
    thick = p("tectorial_thickness") * o.height
    u0 = lip[0] + c
    # Upper bound: Reissner's membrane (the scala media's top runs a contact gap below it).
    ca, ta = math.cos(sec.reissner), math.tan(sec.reissner)

    def ceiling(u: float) -> float:
        return lip[1] + (u - lip[0]) * ta - 2.5 * c / ca

    top0 = min(lip[1] - 3 * c, ceiling(u0))
    # Where the limbus is low (near the apex) the attachment takes what room there is.
    limbal = min(max(0.4 * thick, p("min_drawn_thickness")), top0 - foot[1] - 2 * c)
    under0 = top0 - limbal

    # Over the organ: a coarser run than the organ's top (a contact-gap offset of it must not fold),
    # raised where the organ bulges between its points.
    tip_u = o.hensen[0]
    organ = [pt for pt in o.top[1:-1] if pt[0] > o.shoulder]
    over = [(float(u), _top_at(o.top, float(u)) + gap) for u in np.linspace(o.shoulder, tip_u, TECTORIAL_SAMPLES)]
    for i in range(len(over) - 1):
        (u0_, v0_), (u1_, v1_) = over[i], over[i + 1]
        lift = max(
            [v + gap - (v0_ + (u - u0_) / (u1_ - u0_) * (v1_ - v0_)) for u, v in organ if u0_ < u < u1_],
            default=0.0,
        )
        if lift > 0:
            over[i], over[i + 1] = (u0_, v0_ + lift), (u1_, v1_ + lift)
    # Over the inner sulcus, a run from the limbus down to the inner hair cell's region, arching
    # up a little (never three points in a line, which the end caps cannot triangulate).
    u_a = 0.5 * (u0 + over[0][0])
    under = [(u0, under0), (u_a, 0.5 * (under0 + over[0][1]) + 0.2 * limbal), *over]

    def thickness(u: float) -> float:
        # Thinnest at the limbus, full over the hair cells, thinning to its lateral edge.
        knots = [limbal, thick, thick, max(0.35 * thick, 0.6 * p("min_drawn_thickness"))]
        return max(float(np.interp(u, [u0, over[0][0], o.pillar_head[0], tip_u], knots)), knots[-1])

    upper = []
    for u, v in under:
        top = min(v + thickness(u), ceiling(u))
        if not (top - v >= 2 * c):
            raise ValueError("tectorial membrane squeezed under Reissner's membrane")
        upper.append((u, top))
    upper[0] = (u0, top0)
    end = upper[-1][1] - under[-1][1]
    tip = [(tip_u + 0.3 * end, under[-1][1] + 0.5 * end)]
    return [*under, *tip, *upper[::-1]]


def profile_organ_of_corti(spiral: Spiral, t: float) -> Profile:
    o = organ_of_corti(spiral, t)
    return [o.floor, o.top[::-1]]


def profile_tunnel(spiral: Spiral, t: float) -> Profile:
    a, b, apex = organ_of_corti(spiral, t).tunnel
    return [[a, b], [b, apex], [apex, a]]


def profile_tectorial(spiral: Spiral, t: float) -> Profile:
    ring = tectorial_outline(spiral, t)
    return [[*ring, ring[0]]]


def duct_span(spiral: Spiral, t_part: float) -> tuple[float, float]:
    """Angles (rad) between which the scala media and what it holds are swept: from just past
    the hook's tip to just short of the end of the partition."""
    return hook_start(spiral) + math.radians(p("duct_start")), t_part - math.radians(p("duct_end_trim"))


def organ_geometry(spiral: Spiral, t_part: float) -> Geometry:
    """The organ of Corti, with the tunnel of Corti as a cavity inside it, over the duct's span.
    It carries the tonotopic map too, so its uv.x is that of the basilar membrane under it (swept
    from the hook's tip to t_part)."""
    t0, t1 = duct_span(spiral, t_part)
    span = (hook_start(spiral), t_part)
    organ = sweep_from_hook(spiral, profile_organ_of_corti, t0, t1, uv_span=span)
    return _merge([organ, _inward(sweep_from_hook(spiral, profile_tunnel, t0, t1, uv_span=span))])


def _slide_to(u: float, end: tuple[float, float], other: tuple[float, float]) -> tuple[float, float]:
    """The point at u on the line through an edge's end and its other point."""
    return u, end[1] + (u - end[0]) * (other[1] - end[1]) / (other[0] - end[0])


def profile_scala_media(spiral: Spiral, t: float) -> Profile:
    """Bounded by the partition (lamina, then basilar membrane), the stria on the lateral wall,
    Reissner's membrane (a contact gap below the scala vestibuli's) and the limbus. It wraps round
    the organ of Corti and the tectorial membrane a contact gap away, and fills the inner sulcus
    and the subtectorial space between them."""
    sec = section(spiral, t)
    c = p("contact_gap")
    d = _stria_inset(spiral, t)
    a_top, _ = _reissner_meets(spiral, t, d, c)
    o = organ_of_corti(spiral, t)
    u_med = o.floor[0][0]
    around = _offset_polyline([(u_med, sec.half_thickness(u_med)), *o.top[1:-1], (o.floor[-1][0], sec.membrane)], c)
    # On the lamina, which rises medially: no lower than its surface.
    around[0] = (around[0][0], max(around[0][1], sec.half_thickness(around[0][0])))
    floor = [*sec.taper(sec.lip + c, around[0][0])[:-1], around[0]]
    # Along the basilar membrane, then up the basilar crest to the stria.
    crest = [(u, v + c) for u, v in sec.crest_surface(sec.bm_lateral, sec.w - d)]
    outer = [around[-1], *crest]
    # Up the lateral wall from the crest, which there stands above the wall's foot.
    lateral = [outer[-1], *_dome(sec, 0.0, a_top, 11, -d)[1:]]
    lip = (sec.lip + c, _limbus(spiral, t)[2][1])
    # Round the tectorial membrane: over it, round its edge and back under it to the limbus.
    tm_path = _offset_polyline(tectorial_outline(spiral, t)[::-1], c)
    # Its ends on the scala media's medial wall, which runs straight down from the lip: moved along
    # their own edges, so they keep the gap where the membrane's sides are steep.
    tm_path[0], tm_path[-1] = _slide_to(lip[0], tm_path[0], tm_path[1]), _slide_to(lip[0], tm_path[-1], tm_path[-2])
    return [floor, around, outer, lateral, [lateral[-1], lip], [lip, *tm_path], [tm_path[-1], floor[0]]]
