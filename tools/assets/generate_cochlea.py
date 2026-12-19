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
import functools
import hashlib
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Mesh, write_glb  # noqa: E402

GENERATOR_VERSION = "0.5.0"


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
    "centerline_rise": Param(
        3.0,
        "mm",
        "illustrative",
        "Axial rise of the canal centre from base to apex. With the scalae's heights it makes the "
        "canal about 4.5 mm tall, within the bony height of 100 human cochleae (4.12 +/- 0.26 mm, "
        "range 3.52-4.62; Agrawal et al. 2026).",
    ),
    "rise_exponent": Param(
        1.05,
        "-",
        "illustrative",
        "Near 1, the turns rise about evenly: the basal turn rises enough for the modiolus to "
        "carry its lamina under the second turn, and the middle turn leaves room for the apical "
        "turn stacked above it. >1 keeps the basal turn flatter.",
    ),
    "helicotrema_extent": Param(
        25.0,
        "deg",
        "illustrative",
        "Apical angular segment beyond the end of the cochlear partition where "
        "scala vestibuli and scala tympani communicate.",
    ),
    "lamina_thickness": Param(
        0.1,
        "mm",
        "sourced",
        "Thickness of the osseous spiral lamina: about 0.1 mm throughout, micro-CT of n = 3 human "
        "bones (Bom Braga et al. 2023). Drawn as one plate; its two porous bony plates are not.",
    ),
    "basilar_membrane_thickness": Param(
        0.03,
        "mm",
        "illustrative",
        "Drawn thickness of the basilar membrane plate. The real membrane is about 1 um thick "
        "(Liu et al. 2015): drawn thicker so it stays visible.",
    ),
    "lamina_min_share": Param(
        0.3,
        "ratio",
        "illustrative",
        "Least share of the canal width left to the osseous spiral lamina where the canal is narrow "
        "near the apex: the basilar membrane and the bridge give way to it there.",
    ),
    "spiral_ligament_thickness_base": Param(
        0.25,
        "mm",
        "illustrative",
        "Radial thickness of the spiral ligament at the base. No measured human value; chosen for "
        "legibility, clearly thicker than the stria.",
    ),
    "spiral_ligament_thickness_apex": Param(
        0.12,
        "mm",
        "illustrative",
        "Radial thickness of the spiral ligament at the apex. No measured human value; thinner than "
        "at the base for legibility (a base-to-apex trend in thickness is not verified).",
    ),
    "spiral_ligament_extent": Param(
        70.0,
        "deg",
        "illustrative",
        "How far the spiral ligament reaches round the canal, above and below the partition, as an "
        "angle of the section's parametrisation (0 at the partition, 90 at the top or bottom).",
    ),
    "spiral_ligament_extent_below": Param(
        45.0,
        "deg",
        "illustrative",
        "As spiral_ligament_extent, below the partition: shorter, so the ligament lines the scala "
        "tympani's lateral wall but not its floor, which is shallow and nearly flat laterally in "
        "the upper turns.",
    ),
    "spiral_ligament_taper": Param(
        0.3,
        "ratio",
        "illustrative",
        "Thickness of the spiral ligament at its upper and lower ends, as a fraction of its "
        "thickness at the partition: the crescent thins towards its ends.",
    ),
    "stria_thickness": Param(
        0.03,
        "mm",
        "qualitative",
        "Thickness of the stria vascularis: roughly true. Human strial cross-sectional areas of "
        "6535-9105 um2 (Kurata et al. 2016, controls aged 67-94) divided by the drawn strial height "
        "give about 0.026 mm at the base and 0.04 mm at the apex.",
    ),
    "stria_lower_end": Param(
        0.25,
        "ratio",
        "illustrative",
        "Where the stria starts above the basilar membrane, as a fraction of the height of Reissner's "
        "attachment; the spiral prominence lies below it.",
    ),
    "limbus_width": Param(
        0.35,
        "ratio",
        "illustrative",
        "Width of the spiral limbus as a fraction of the lamina's width medial to Reissner's "
        "attachment. No measured human value.",
    ),
    "limbus_height": Param(
        0.08, "mm", "illustrative", "Height of the spiral limbus above the lamina. No measured human value."
    ),
    "min_drawn_thickness": Param(
        0.03,
        "mm",
        "illustrative",
        "Thinnest a soft-tissue layer is drawn, so it stays visible at the model's scale.",
    ),
    "contact_gap": Param(
        0.005,
        "mm",
        "illustrative",
        "Gap between neighbouring soft tissues and the fluid spaces they border, so their surfaces do "
        "not coincide (rendering only).",
    ),
    "modiolus_clearance": Param(
        0.1,
        "mm",
        "illustrative",
        "Least distance between the modiolus and the canal, leaving room for the otic capsule's "
        "cavities (each grown by capsule_clearance) in between.",
    ),
    "capsule_wall": Param(
        0.5,
        "mm",
        "illustrative",
        "Bone drawn beyond the outermost canal wall. The real otic capsule has no outer surface "
        "of its own: it merges into the petrous part of the temporal bone.",
    ),
    "capsule_clearance": Param(
        0.03,
        "mm",
        "illustrative",
        "Gap between the bone and the structures it houses, so their surfaces do not coincide "
        "(rendering only; in reality the endosteum lines the canal directly).",
    ),
    "spiral_ganglion_start": Param(
        10.0,
        "deg",
        "illustrative",
        "Where the drawn spiral ganglion begins. Measurements start at the round window; the first "
        "few degrees are left out so the ganglion's end does not meet the modiolus's basal face.",
    ),
    "spiral_ganglion_end": Param(
        700.0,
        "deg",
        "sourced",
        "Angular extent of the human spiral ganglion from the round window: 720 deg (range "
        "662-799) in 10 cochleae (Li et al. 2021) and 695 deg (684-704) in 15 ears (Danielian et "
        "al. 2020): about 1.75-2 turns, short of the organ of Corti's 2.5. 700 deg rounds "
        "between the two.",
    ),
    "ganglion_basal_half_size": Param(
        0.2,
        "mm",
        "illustrative",
        "Half the width and height of the ganglion in Rosenthal's canal at the base. No human "
        "cross-section was found (the research note suggests about 0.3 mm across; this is drawn "
        "a little larger to read at the model's scale). With the clearances it puts the "
        "ganglion's centre about 0.3 mm medial to the canal's inner wall, close to a rough "
        "estimate derived from Li et al. 2025 and Danielian et al. 2020 (about 0.35 mm).",
    ),
    "ganglion_apical_half_size": Param(
        0.1,
        "mm",
        "illustrative",
        "Half the diameter of the ganglion at its apical end, after a coil about 0.2 mm across in "
        "the core of the modiolus seen in one specimen (Li et al. 2025). The size tapers linearly "
        "in between.",
    ),
    "cochlear_nerve_diameter": Param(
        1.2,
        "mm",
        "sourced",
        "Diameter of the cochlear nerve in the internal auditory canal: about 1.0-1.4 mm on MRI in "
        "normal-hearing adults (Jaryszak et al. 2009; Kang et al. 2012; Nakamichi et al. 2013). "
        "Drawn round; on MRI the nerve's section is slightly oval.",
    ),
    "cochlear_nerve_shown": Param(
        2.0,
        "mm",
        "illustrative",
        "Length of the cochlear nerve drawn below the capsule, towards the internal auditory canal.",
    ),
    "neural_clearance": Param(
        0.02,
        "mm",
        "illustrative",
        "Gap between the neural tissue and the bony canals that house it, so their surfaces do not "
        "coincide (rendering only).",
    ),
    "neural_bone": Param(
        0.03,
        "mm",
        "illustrative",
        "Bone kept between the cavities of the neural tissue and the modiolus's surface or floor, "
        "so the core still reads as bone around them.",
    ),
    "capsule_basal_cut": Param(
        -5.0,
        "deg",
        "illustrative",
        "Angle of the flat face that ends the capsule just beyond the canal's basal end. The hook "
        "region, round window niche and vestibule that continue from here are not modelled.",
    ),
}


@dataclass(frozen=True)
class Keyframes:
    """A quantity that varies along the spiral: values at KEYFRAME_DEG, interpolated smoothly."""

    values: tuple[float, ...]
    unit: str
    status: str  # "sourced" | "qualitative" | "illustrative"
    note: str


# Angles from the round window of the keyframes below: those of the per-angle measurements of
# Agrawal et al. 2026, the basal end and the apex (the angular length).
KEYFRAME_DEG = (0.0, 180.0, 360.0, 540.0, 720.0, 929.0)

KEYFRAMES: dict[str, Keyframes] = {
    "scala_tympani_area": Keyframes(
        (1.3, 1.35, 1.01, 0.73, 0.68, 0.3),
        "mm2",
        "sourced",
        "Sectional area of the scala tympani. 180-720 deg: means of 100 human bones (SD 0.13-0.23 "
        "mm2), Agrawal et al. 2026. 0 deg and apex are illustrative: the area peaks at 2.3 mm2 "
        "within the first 20 deg (Avci et al. 2014), in the hook region, which is not modelled; "
        "at both ends the canal's height is kept down so the model stays as tall as measured.",
    ),
    "scala_vestibuli_media_area": Keyframes(
        (1.2, 1.19, 1.24, 1.07, 0.88, 0.35),
        "mm2",
        "sourced",
        "Sectional area of the scala vestibuli and scala media together (above the partition). "
        "180-720 deg: means of 100 human bones (SD 0.17-0.25 mm2), Agrawal et al. 2026. 0 deg and "
        "apex are illustrative extrapolations (no data below 180 deg or beyond 720 deg).",
    ),
    "canal_width": Keyframes(
        (1.75, 1.7, 1.6, 1.45, 1.45, 1.2),
        "mm",
        "qualitative",
        "Radial width of the canal: the larger of the two scalae's long-axis widths (Agrawal et al. "
        "2026), rounded and read as a radial width. Near the apex the spiral's narrowing room caps "
        "it (at most 80 % of the lateral-wall radius, leaving room for the modiolus).",
    ),
    "scala_tympani_exponent": Keyframes(
        (2.3, 2.3, 2.0, 1.8, 1.7, 1.7),
        "-",
        "illustrative",
        "Superellipse exponent of the scala tympani's floor: above 2 a fuller, rounded-box section "
        "at the base, below 2 a narrower wedge apically. With the width it sets the fill "
        "(area / (width x central depth)), 0.82 -> 0.73, near the derived values of the research "
        "note; the central depth follows from the area.",
    ),
    "scala_tympani_lateral_ratio": Keyframes(
        (1.0, 1.0, 1.0, 0.8, 0.5, 0.4),
        "ratio",
        "qualitative",
        "Depth of the scala tympani 0.2 mm from the lateral wall over that 0.2 mm from the "
        "modiolar wall: about 1 at the round window (0.86 / 0.82 mm) and about 0.5 by the end of "
        "the second turn (0.35 / 0.72 mm), after it flattens laterally from 450 deg (Avci et al. "
        "2014). The apical scala tympani is a wedge, deepest next to the modiolus. The apex value "
        "(0.4) is illustrative.",
    ),
    "scala_vestibuli_exponent": Keyframes(
        (2.0, 2.0, 2.0, 2.0, 2.0, 2.0),
        "-",
        "illustrative",
        "Superellipse exponent of the roof of the scala vestibuli: an elliptical dome. Its shape "
        "was not found in a source; only 'ovoid or triangular in the apex' (Agrawal et al. 2026).",
    ),
    "scala_vestibuli_lateral_ratio": Keyframes(
        (1.0, 1.0, 1.4, 1.8, 1.8, 1.0),
        "ratio",
        "illustrative",
        "Height of the dome of the scala vestibuli 0.2 mm from the lateral wall over that 0.2 mm "
        "from the modiolar wall. No human value found. Above 1 from the second turn on, so the "
        "dome is lowest beside the modiolus, under the shallow lateral edge of the scala tympani "
        "of the turn above: the turns nest without colliding. Back to 1 at the apex, where no turn "
        "lies above. The scalae's long axes are tilted in real sections (Agrawal et al. 2026, "
        "reported as a plot only).",
    ),
    "basilar_membrane_width": Keyframes(
        (0.13, 0.15, 0.23, 0.28, 0.35, 0.42),
        "mm",
        "qualitative",
        "Width of the basilar membrane, tympanic lip to basilar crest: 0.13-0.14 mm at the base to "
        "0.42 mm at the apex in one human specimen (Liu et al. 2015), mapped by its turn labels. "
        "The widening is confirmed by Raufer et al. 2020.",
    ),
    "reissner_angle": Keyframes(
        (40.0, 38.0, 36.0, 34.0, 32.0, 30.0),
        "deg",
        "illustrative",
        "Angle of Reissner's membrane to the basilar membrane, from the limbus up to the lateral "
        "wall. No human value found; chosen so the scala media reads as a triangle and the scala "
        "vestibuli as rounded-triangular.",
    ),
}

ANGULAR_STEP_DEG = 2.5
ARC_SAMPLES = 24


def p(name: str) -> float:
    return PARAMETERS[name].value


def _pchip(xs: tuple[float, ...], ys: tuple[float, ...], x: float) -> float:
    """Monotone piecewise-cubic interpolation (Fritsch-Carlson): smooth, without overshoot."""
    x = min(max(x, xs[0]), xs[-1])
    h = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(len(h))]
    m = [d[0]]
    for i in range(1, len(d)):
        m.append(0.0 if d[i - 1] * d[i] <= 0 else (h[i - 1] + 2 * h[i] + 2 * h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]))
    m.append(d[-1])
    k = next(i for i in range(len(h)) if x <= xs[i + 1])
    s = (x - xs[k]) / h[k]
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * ys[k] + h10 * h[k] * m[k] + h01 * ys[k + 1] + h11 * h[k] * m[k + 1]


def kf(name: str, t: float) -> float:
    """A keyframed quantity at angle t (radians)."""
    return _pchip(KEYFRAME_DEG, KEYFRAMES[name].values, math.degrees(float(t)))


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
        """Half the canal's radial width: from its keyframes, capped by the room near the apex."""
        ts = np.asarray(t, dtype=float)
        w = np.vectorize(lambda x: 0.5 * kf("canal_width", x), otypes=[float])(ts)
        return np.minimum(w, 0.4 * self.lateral_radius(ts))

    def center_radius(self, t: np.ndarray | float) -> np.ndarray:
        return self.lateral_radius(t) - self.half_width(t)

    def center_z(self, t: np.ndarray | float) -> np.ndarray:
        s = self.fraction(t)
        return p("centerline_rise") * s ** p("rise_exponent")

    def point(self, t: float, u: float, v: float) -> np.ndarray:
        """OCF point at angle t with in-section offsets (u radial, v axial)."""
        r = float(self.center_radius(t)) + u
        return np.array([r * math.cos(t), r * math.sin(t), float(self.center_z(t)) + v])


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
    reissner: float  # angle of Reissner's membrane to the partition, radians

    @property
    def bm_edge(self) -> float:
        """Where the basilar membrane begins: the lamina's lateral end."""
        return self.w - self.bm_width

    @property
    def lip(self) -> float:
        """The lateral end of the spiral limbus, medial to the bridge."""
        return self.bm_edge - self.bridge


@functools.lru_cache(maxsize=None)
def section(spiral: Spiral, t: float) -> Section:
    w = float(spiral.half_width(t))
    st_n, sv_n = kf("scala_tympani_exponent", t), kf("scala_vestibuli_exponent", t)
    # The basilar membrane and the bridge to the lamina have similar widths (Raufer et al. 2020).
    bm = min(kf("basilar_membrane_width", t), (1.0 - p("lamina_min_share")) * w)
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
        bridge=bm,
        reissner=math.radians(kf("reissner_angle", t)),
    )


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
    assert above(lo) < 0 < above(hi), "Reissner's membrane misses the lateral wall"
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if above(mid) < 0 else (lo, mid)
    a = 0.5 * (lo + hi)
    return a, _wall(sec, True, a, -inset)


def _stria_inset(spiral: Spiral, t: float) -> float:
    """How far the scala media's lateral wall lies inside the canal: room for the stria."""
    return _thick(p("stria_thickness")) + 2 * p("contact_gap")


def profile_scala_tympani(spiral: Spiral, t: float) -> Profile:
    """The floor from the modiolar to the lateral wall; the roof is the partition, a step
    thinner under the basilar membrane than under the lamina."""
    sec = section(spiral, t)
    g, m, e, w = sec.lamina, sec.membrane, sec.bm_edge, sec.w
    floor = _floor(sec, math.pi, 0.0, ARC_SAMPLES)
    return [floor, [floor[-1], (w, -m), (e, -m), (e, -g), floor[0]]]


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
        assert np.dot(m, n[k]) > 0.5, "corner too sharp for a mitred offset"
        out.append(q[k] + d * m / np.dot(m, n[k]))
    out.append(q[-1] + d * n[-1])
    return [(float(u), float(v)) for u, v in out]


def profile_scala_media(spiral: Spiral, t: float) -> Profile:
    """Bounded by the partition (lamina, then basilar membrane), the stria on the lateral wall,
    Reissner's membrane (a contact gap below the scala vestibuli's) and the limbus."""
    sec = section(spiral, t)
    c = p("contact_gap")
    d = _stria_inset(spiral, t)
    a_top, _ = _reissner_meets(spiral, t, d, c)
    floor = [(sec.lip + c, sec.lamina), (sec.bm_edge, sec.lamina), (sec.bm_edge, sec.membrane), (sec.w - d, sec.membrane)]
    lateral = [floor[-1], *_dome(sec, 0.0, a_top, 10, -d)]
    lip = (sec.lip + c, _limbus(spiral, t)[2][1])
    return [floor, lateral, [lateral[-1], lip], [lip, floor[0]]]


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
    return [inner, [inner[-1], outer[0]], outer, [outer[-1], inner[0]]]


def band_midpoint(profile: Profile, k: int) -> tuple[float, float]:
    """For a band profile (inner side, joint, outer side reversed, joint): the point midway between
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


LIGAMENT_SAMPLES = 16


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
    params = [(False, float(a)) for a in np.linspace(below, 0.0, half)] + [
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


def _beyond(sec: Section, upper: bool, a: float, grow: float, distance: float) -> float:
    """The wall parameter about ``distance`` further along the wall (grown by ``grow``) than a."""
    eps = 1e-4
    (u0, v0), (u1, v1) = _wall(sec, upper, a - eps, grow), _wall(sec, upper, a + eps, grow)
    speed = math.hypot(u1 - u0, v1 - v0) / (2 * eps)
    return min(a + distance / speed, 0.5 * (a + math.pi))


def profile_spiral_ligament(spiral: Spiral, t: float) -> Profile:
    """A crescent between the canal's lateral wall and the bone."""
    inner, outer = _ligament_sides(spiral, t)
    outer = outer[::-1]
    return [inner, [inner[-1], outer[0]], outer, [outer[-1], inner[0]]]


def bony_canal_outline(spiral: Spiral, t: float, grow: float) -> list[tuple[float, float]]:
    """The canal and the spiral ligament together, grown by ``grow``: the outline of the bone's
    cavity. It hugs the canal except where the ligament lies on its lateral side."""
    sec = section(spiral, t)
    c = p("contact_gap")
    _, outer = _ligament_sides(spiral, t, grow)
    above, below = math.radians(p("spiral_ligament_extent")), math.radians(p("spiral_ligament_extent_below"))
    # The rest of the wall starts past the ligament's ends, by more than the growth.
    above, below = (_beyond(sec, up, a, c + grow, 1.5 * grow) for up, a in ((True, above), (False, below)))
    rest = [*_dome(sec, above, math.pi, 12, c + grow), *_floor(sec, math.pi, below, 12, c + grow)]
    return [*outer, *rest]


def profile_limbus(spiral: Spiral, t: float) -> Profile:
    pts = _limbus(spiral, t)
    return [[pts[i], pts[(i + 1) % 4]] for i in range(4)]


def _plate(u0: float, u1: float, thickness: float) -> Profile:
    g = thickness / 2
    a, b, c, d = (u0, -g), (u1, -g), (u1, g), (u0, g)
    return [[a, b], [b, c], [c, d], [d, a]]


def profile_osl(spiral: Spiral, t: float) -> Profile:
    sec = section(spiral, t)
    return _plate(-sec.w * 0.995, sec.bm_edge, 2 * sec.lamina)


def profile_basilar_membrane(spiral: Spiral, t: float) -> Profile:
    sec = section(spiral, t)
    return _plate(sec.bm_edge, sec.w * 0.995, 2 * sec.membrane)


def profile_full(spiral: Spiral, t: float) -> Profile:
    return [canal_outline(spiral, t)]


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


def sweep(
    spiral: Spiral, profile_fn, t0: float, t1: float, caps: bool = True, step_deg: float = ANGULAR_STEP_DEG
) -> Geometry:
    """Sweep a (possibly angle-dependent) profile along the spiral from t0 to t1."""
    steps = max(2, int(math.ceil(math.degrees(t1 - t0) / step_deg)) + 1)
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

    # Outward normals of each profile edge, from the winding of the closed outline: unlike the
    # direction from the centroid, this holds for non-convex outlines too.
    tris: list[tuple[int, int, int]] = []
    hints: list[np.ndarray] = []
    for i in range(steps - 1):
        flat = np.array([pt for seg in profiles[i] for pt in seg])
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


@functools.lru_cache(maxsize=None)
def modiolus_reach(spiral: Spiral, t: float) -> float:
    """Outer radius of the modiolus beside turn t: just short of the canal's inner wall."""
    outline = np.array(bony_canal_outline(spiral, t, 0.0))
    return float(spiral.center_radius(t)) + float(outline[:, 0].min()) - p("modiolus_clearance")


@functools.lru_cache(maxsize=None)
def modiolus_level(spiral: Spiral, t: float) -> float:
    """Top of the modiolus beside turn t: the canal's own top, or just under the next turn up."""
    own = float(spiral.center_z(t)) + float(np.array(bony_canal_outline(spiral, t, 0.0))[:, 1].max())
    above, end = t + 2 * math.pi, spiral.theta_max
    # Just past the canal's apical end the step stays under it: the capsule's cavity reaches
    # beyond the end, and the meshes interpolate between rings.
    margin = (p("modiolus_clearance") + 2 * p("capsule_clearance")) / float(spiral.center_radius(end))
    if above > end + margin + math.radians(ANGULAR_STEP_DEG):
        return own
    above = min(above, end)
    under = float(spiral.center_z(above)) + float(np.array(bony_canal_outline(spiral, above, 0.0))[:, 1].min())
    return min(own, under - p("modiolus_clearance"))


def modiolus_step_floor(spiral: Spiral, t: float) -> float:
    """Bottom of the modiolus's step beside turn t: the step of the turn below, or its base."""
    below = t - 2 * math.pi
    return modiolus_level(spiral, below) if below >= 0.0 else modiolus_floor(spiral)


def modiolus_floor(spiral: Spiral) -> float:
    """Height of the modiolus's flat base, a little below the basal turn."""
    return float(spiral.center_z(0.0)) - section_extent(spiral, 0.0)[2] - 0.4


class Modiolus:
    """The bony core around which the canal winds.

    A meridional half-plane at azimuth phi meets the canal once per turn, at the angles
    phi + 2*pi*k. There the modiolus is a staircase with one step per turn met: out to just
    short of that turn's inner wall, and up to just under the next turn. The steps follow the
    canal round, so the core is not a solid of revolution, and it carries the lamina and
    Rosenthal's canal as the real modiolus does. A flat face in the half-plane closes the
    difference between the staircases where a turn appears (the canal's basal end, at 0 deg)
    and where the top step ends (above the end of the partition).
    """

    def __init__(self, spiral: Spiral, t_part: float):
        self.spiral, self.t_part = spiral, t_part
        self.z_bot = modiolus_floor(spiral)
        self.turns = int(t_part // (2 * math.pi))
        self.top_seam = t_part - 2 * math.pi * self.turns

    def steps_at(self, phi: float) -> list[float]:
        """The turns met at azimuth phi, from the base up."""
        phi = phi % (2 * math.pi)
        count = self.turns + 1 if phi <= self.top_seam else self.turns
        return [phi + 2 * math.pi * k for k in range(count)]

    def radius_at(self, phi: float, z: float) -> float:
        """Outer radius at azimuth phi and height z; 0 above or below the modiolus."""
        lo = self.z_bot
        for t in self.steps_at(phi):
            hi = modiolus_level(self.spiral, t)
            if lo <= z <= hi:
                return modiolus_reach(self.spiral, t)
            lo = hi
        return 0.0

    def top(self) -> float:
        return modiolus_level(self.spiral, self.t_part)

    def housing(self) -> Geometry:
        """The bone with its cavities for the spiral ganglion and the cochlear nerve's trunk."""
        gap = p("neural_clearance")
        return _merge(
            [self.geometry(), _inward(ganglion_geometry(self.spiral, grow=gap)), _inward(nerve_geometry(self, grow=gap))]
        )

    def geometry(self, grow: float = 0.0) -> Geometry:
        """The closed surface, optionally grown by ``grow`` mm all round (the capsule's cavity)."""
        s, g, two_pi, K = self.spiral, grow, 2 * math.pi, self.turns

        def reach(t: float) -> float:
            return modiolus_reach(s, t) + g

        def level(t: float) -> float:
            return modiolus_level(s, t) + g

        zb = self.z_bot - g
        # Grown, the seams turn back by the gap (at the inner edge of the basal face), so the
        # faces keep their distance as well.
        delta = g / modiolus_reach(s, two_pi)
        lo, mid = -delta, self.top_seam + delta
        # Extra profile points, so that the two staircases share every edge at the seams.
        r_lower, z_side, r_upper = reach(lo + two_pi), level(lo), reach(mid + two_pi * K)
        z_apex = level(mid + two_pi * K)

        def staircase(phi: float, count: int) -> list[tuple[float, float]]:
            # The bottom step carries the basal face's corners, so that both staircases share
            # their edges with it (in each, one of these edges shrinks to nothing at the face).
            r0 = reach(phi)
            pts = [(0.0, zb), (r_lower, zb), (r0, zb), (r0, z_side)]
            prev = zb
            for k in range(count):
                t = phi + two_pi * k
                r, top = reach(t), level(t)
                if k:
                    pts.append((r, prev))
                pts.append((r, top))
                prev = top
            pts.append((r_upper, prev))  # the top face's corner, likewise
            # Within that narrow radius the top rises to one point on the axis, the highest top,
            # so that grown, the cavity keeps its distance there too (a helical top would make
            # the axis an edge of both surfaces).
            pts.append((0.0, z_apex))
            return pts

        def ring_angles(a0: float, a1: float) -> np.ndarray:
            return np.linspace(a0, a1, max(2, int(math.ceil(math.degrees(a1 - a0) / ANGULAR_STEP_DEG)) + 1))

        parts = [
            (ring_angles(lo, mid), K + 1),
            (ring_angles(mid, lo + two_pi), K),
        ]
        pos: list[np.ndarray] = []
        uvs: list[tuple[float, float]] = []
        tris: list[tuple[int, int, int]] = []
        hints: list[np.ndarray] = []
        vertex_hints: list[np.ndarray] = []
        for phis, count in parts:
            profiles = [staircase(float(phi), count) for phi in phis]
            n_edges = len(profiles[0]) - 1
            middle = profiles[len(profiles) // 2]  # where no edge has shrunk to nothing
            for e in range(n_edges):
                base = len(pos)
                (ra, za), (rb, zb_) = middle[e], middle[e + 1]
                for j, phi in enumerate(phis):
                    er = np.array([math.cos(phi), math.sin(phi), 0.0])
                    for k in (e, e + 1):
                        r, z = profiles[j][k]
                        pos.append(r * er + np.array([0.0, 0.0, z]))
                        uvs.append((j / (len(phis) - 1), k / n_edges))
                        vertex_hints.append((zb_ - za) * er + np.array([0.0, 0.0, ra - rb]))
                for j in range(len(phis) - 1):
                    a, b, c, d = base + 2 * j, base + 2 * j + 1, base + 2 * j + 2, base + 2 * j + 3
                    (r0, z0), (r1, z1) = profiles[j][e], profiles[j][e + 1]
                    phi_m = 0.5 * (phis[j] + phis[j + 1])
                    # Outward normal of an edge of a counter-clockwise (r, z) outline.
                    hint = (z1 - z0) * np.array([math.cos(phi_m), math.sin(phi_m), 0.0]) + np.array([0.0, 0.0, r0 - r1])
                    for tri in ((a, c, b), (b, c, d)):
                        tris.append(tri)
                        hints.append(hint)
        positions = np.array(pos)
        keep = [
            i
            for i, (x, y, z) in enumerate(tris)
            if not (
                np.allclose(positions[x], positions[y])
                or np.allclose(positions[y], positions[z])
                or np.allclose(positions[x], positions[z])
            )
        ]
        strip = _orient([tris[i] for i in keep], positions, np.asarray([hints[i] for i in keep]))
        normals = _vertex_normals(positions, strip)
        # Vertices on the axis that only collapsed triangles used: point them like their edge.
        unused = np.linalg.norm(normals, axis=1) == 0
        fallback = np.array(vertex_hints)[unused]
        normals[unused] = fallback / np.maximum(np.linalg.norm(fallback, axis=1, keepdims=True), 1e-12)

        def to3d(phi: float, rz: list[tuple[float, float]]) -> np.ndarray:
            return np.array([[r * math.cos(phi), r * math.sin(phi), z] for r, z in rz])

        # The basal face: the bottom step of the turn that appears at the canal's basal end.
        r0, t0 = reach(lo), level(lo)
        basal = to3d(lo, [(r_lower, zb), (r0, zb), (r0, t0), (r_lower, t0)])
        basal_normal = np.array([math.sin(lo), -math.cos(lo), 0.0])  # towards smaller angles
        # The top face, where the top step ends: from its lower edge up to its top.
        upper = to3d(mid, [(r_upper, level(mid + two_pi * (K - 1))), (r_upper, z_apex), (0.0, z_apex)])
        upper_normal = np.array([-math.sin(mid), math.cos(mid), 0.0])  # towards larger angles

        faces_pos, faces_tris, faces_nrm = [], [], []
        offset = len(positions)
        for pts, normal, fan in (
            (basal, basal_normal, [(0, 1, 2), (0, 2, 3)]),
            (upper, upper_normal, [(0, 1, 2)]),
        ):
            local = np.vstack([positions, *faces_pos, pts])
            tri = [(offset + a, offset + b, offset + c) for a, b, c in fan]
            faces_tris.append(_orient(tri, local, np.tile(normal, (len(tri), 1))))
            faces_pos.append(pts)
            faces_nrm.append(np.tile(normal, (len(pts), 1)))
            offset += len(pts)
        all_pos = np.vstack([positions, *faces_pos])
        indices = np.vstack([strip, *faces_tris])
        all_nrm = np.vstack([normals, *faces_nrm])
        face_uv = np.full((len(all_pos) - len(positions), 2), 0.5)
        return Geometry(all_pos, all_nrm, np.vstack([np.array(uvs), face_uv]), indices.reshape(-1))


def lathe(zs: np.ndarray, radii: np.ndarray, seg: int = 48) -> Geometry:
    """A closed solid of revolution about the modiolar axis, capped at both ends."""
    z_bottom, z_top = float(zs[0]), float(zs[-1])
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
    # Bottom and top caps close the surface (section caps and picking need it watertight).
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
# Spiral ganglion and cochlear nerve
# --------------------------------------------------------------------------

GANGLION_DEG = (p("spiral_ganglion_start"), p("spiral_ganglion_end"))
GANGLION_RAD = tuple(math.radians(d) for d in GANGLION_DEG)


def ganglion_section(spiral: Spiral, t: float) -> tuple[float, float, float, float]:
    """Centre (u, v) and half-sizes of the ganglion at angle t, in the canal's section frame.

    It lies in Rosenthal's canal at the outer edge of the modiolus, beside the lamina, its size
    tapering from base to apex; where the next turn up leaves little room it moves down.
    """
    t0, t1 = GANGLION_RAD
    f = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
    size = p("ganglion_basal_half_size") + f * (p("ganglion_apical_half_size") - p("ganglion_basal_half_size"))
    margin = p("neural_clearance") + p("neural_bone")
    cr, cz = float(spiral.center_radius(t)), float(spiral.center_z(t))
    outer = modiolus_reach(spiral, t) - margin - cr
    a = min(size, 0.4 * (outer + cr))  # clear of the axis, where the apical coil turns
    top = modiolus_level(spiral, t) - margin - cz
    bottom = modiolus_step_floor(spiral, t) + margin - cz
    b = min(size, 0.5 * (top - bottom))
    return outer - a, min(0.0, top - b), a, b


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


NERVE_SAMPLES = 80


def nerve_profile(modiolus: Modiolus) -> tuple[np.ndarray, np.ndarray]:
    """Heights and radii of the nerve's trunk in the core of the modiolus.

    From the floor of the modiolus up, as wide as the nerve in the internal auditory canal where
    there is room, narrowing upwards to stay clear of the ganglion and the modiolus's surface;
    it ends where the room runs out.
    """
    spiral = modiolus.spiral
    margin = 2 * p("neural_clearance") + p("neural_bone")
    t0, t1 = GANGLION_RAD
    g_ts = np.linspace(t0, t1, 400)
    g_inner, g_lo, g_hi = [], [], []
    for t in g_ts:
        uc, vc, a, b = ganglion_section(spiral, float(t))
        g_inner.append(float(spiral.center_radius(t)) + uc - a)
        g_lo.append(float(spiral.center_z(t)) + vc - b)
        g_hi.append(float(spiral.center_z(t)) + vc + b)
    g_inner, g_lo, g_hi = map(np.array, (g_inner, g_lo, g_hi))
    phis = np.radians(np.arange(0.0, 360.0, 5.0))

    z_floor = modiolus.z_bot + p("neural_clearance") + p("neural_bone")
    zs = np.linspace(z_floor, modiolus.top(), NERVE_SAMPLES)
    room = []
    for z in zs:
        core = min(modiolus.radius_at(float(phi), float(z)) for phi in phis) - margin
        beside = (g_lo - margin <= z) & (z <= g_hi + margin)
        if beside.any():
            core = min(core, float(g_inner[beside].min()) - margin)
        room.append(core)
    room = np.array(room)
    radius = np.minimum(0.5 * p("cochlear_nerve_diameter"), room)
    ok = radius >= 0.06  # thinner than this, the trunk would not read (illustrative)
    end = int(np.argmin(ok)) if not ok.all() else len(zs)
    zs, radius = zs[:end], radius[:end]
    radius = np.minimum(np.convolve(np.pad(radius, 2, mode="edge"), np.ones(5) / 5, mode="valid"), radius)
    radius[-1] = 0.5 * radius[-2]  # rounded tip
    return zs, radius


def nerve_geometry(modiolus: Modiolus, grow: float = 0.0) -> Geometry:
    zs, radii = nerve_profile(modiolus)
    zs = zs.copy()
    zs[0] -= grow
    zs[-1] += grow
    return lathe(zs, radii + grow)


def nerve_below(capsule_bottom: float) -> Geometry:
    """The nerve below the capsule, on its way to the internal auditory canal."""
    top = capsule_bottom - p("capsule_clearance")
    zs = np.linspace(top - p("cochlear_nerve_shown"), top, 6)
    return lathe(zs, np.full(len(zs), 0.5 * p("cochlear_nerve_diameter")))


def _convex_hull(points: np.ndarray) -> np.ndarray:
    """Counter-clockwise convex hull of 2D points (Andrew's monotone chain)."""
    pts = sorted(set(map(tuple, points.tolist())))

    def half(seq):
        chain: list[tuple[float, float]] = []
        for q in seq:
            while len(chain) >= 2:
                (ax, ay), (bx, by) = chain[-2], chain[-1]
                if (bx - ax) * (q[1] - ay) - (by - ay) * (q[0] - ax) > 0:
                    break
                chain.pop()
            chain.append(q)
        return chain

    lower, upper = half(pts), half(reversed(pts))
    return np.array(lower[:-1] + upper[:-1])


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
    assert np.all(np.isfinite(dist)), "capsule ray origin lies outside the hull"
    return origin + d * dist[:, None]


# Structures around the canal rather than in it, left out of the canal's derived metrics. The
# modiolus's base reaches below the basal turn, so the model height is the canal's own.
OUTSIDE_CANAL = ("otic-capsule", "spiral-ligament", "cochlear-nerve", "modiolus")

# Angular extent of the round window membrane, just before the canal's basal end at 0°.
ROUND_WINDOW_DEG = (-2.0, -0.6)

CAPSULE_RAYS = 64
CAPSULE_STEP_DEG = 5.0


class Capsule:
    """The otic capsule: bone around the canal and the modiolus, with cavities for both.

    In every meridional half-plane the outer boundary is the convex hull of the canal sections
    met there (one per turn) and the outer corner of the modiolus's base, grown by
    ``capsule_wall``. Sweeping it once round
    the axis, starting at ``capsule_basal_cut``, gives a cone-like solid. Its start and end
    profiles lie in the same half-plane; the end one lacks the basal turn, and a flat face fills
    the difference: the capsule's clean basal cut. The canal and the modiolus, grown by
    ``capsule_clearance``, are closed cavities inside, so the bone never touches the fluid
    spaces and the surface stays watertight.
    """

    def __init__(self, spiral: Spiral, t_part: float):
        self.spiral, self.t_part = spiral, t_part
        wall = p("capsule_wall")
        self.modiolus = Modiolus(spiral, t_part)
        self.z_bot = self.modiolus.z_bot - wall
        top = float(spiral.center_z(spiral.theta_max)) + section_extent(spiral, spiral.theta_max)[1]
        self.z_top = max(top, self.modiolus.top()) + wall
        self.origin = np.array([0.5, 0.5 * (self.z_bot + self.z_top)])
        down = math.atan2(self.z_bot - self.origin[1], -self.origin[0])
        up = math.atan2(self.z_top - self.origin[1], -self.origin[0])
        self.angles = np.linspace(down, up, CAPSULE_RAYS)

    def _section(self, t: float) -> np.ndarray:
        s = self.spiral
        uv = np.array(bony_canal_outline(s, t, p("capsule_wall")))
        r = float(s.center_radius(t)) + uv[:, 0]
        z = float(s.center_z(t)) + uv[:, 1]
        return np.column_stack([np.maximum(r, 0.0), z])

    def profile(self, phi: float) -> np.ndarray:
        """(r, z) of the outer boundary in the half-plane at azimuth phi, pole to pole."""
        theta_max = self.spiral.theta_max
        # The modiolus's widest point at this azimuth: the outer corner of its bottom step. Taken
        # from the turn met here even before the canal begins, so the outline changes smoothly.
        corner = [modiolus_reach(self.spiral, phi) + p("capsule_wall"), self.z_bot]
        parts = [np.array([corner, [0.0, self.z_bot], [0.0, self.z_top]])]
        t = phi
        while True:
            parts.append(self._section(min(t, theta_max)))
            if t >= theta_max:
                break
            t += 2 * math.pi
        hits = _ray_hits(_convex_hull(np.vstack(parts)), self.origin, self.angles)
        hits[0], hits[-1] = (0.0, self.z_bot), (0.0, self.z_top)
        return hits

    def outer(self) -> Geometry:
        phi0 = math.radians(p("capsule_basal_cut"))
        rings = int(round(360.0 / CAPSULE_STEP_DEG))
        phis = phi0 + np.linspace(0.0, 2 * math.pi, rings + 1)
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
        positions = np.vstack(pos)

        tris, hints = [], []

        def hint(phi: float, rz: np.ndarray) -> np.ndarray:
            dr, dz = rz - self.origin
            return np.array([dr * math.cos(phi), dr * math.sin(phi), dz])

        for j in range(rings):
            for i in range(n - 1):
                a, b, c, d = index[j, i], index[j, i + 1], index[j + 1, i], index[j + 1, i + 1]
                h = hint(phis[j], profiles[j][i]) + hint(phis[j], profiles[j][i + 1])
                for tri in ((a, c, b), (b, c, d)):
                    if len(set(tri)) == 3:
                        tris.append(tri)
                        hints.append(h)
        surface = _orient(tris, positions, np.asarray(hints))

        # The basal cut: flat-shaded copies of the first and last profiles, joined ray by ray.
        a_pts, b_pts = to3d(phis[0], first), to3d(phis[0], profiles[-1])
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
        """The canal and the modiolus grown by the clearance, wound inward."""
        s, gap = self.spiral, p("capsule_clearance")

        def grown_canal(spiral: Spiral, t: float) -> Profile:
            # The bony canal: the fluid spaces and the spiral ligament on their lateral side.
            outline = bony_canal_outline(spiral, t, gap)
            return [[*outline, outline[0]]]

        # Past both ends of the canal far enough to clear its end caps and the round window, but
        # short of the basal cut, which must stay solid bone for the surface to be closed.
        start = math.radians(ROUND_WINDOW_DEG[0] - 1.0)
        assert start > math.radians(p("capsule_basal_cut")), "the canal cavity reaches the basal cut"
        end = s.theta_max + 2 * gap / float(s.center_radius(s.theta_max))
        canal = sweep(s, grown_canal, start, end, step_deg=CAPSULE_STEP_DEG)
        return [_inward(canal), _inward(self.modiolus.geometry(grow=gap))]

    def geometry(self) -> Geometry:
        return _merge([self.outer(), *self.cavities()])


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
    "otic-capsule": (0.85, 0.78, 0.64, 1.0),
    "spiral-ligament": (0.80, 0.60, 0.50, 1.0),
    "stria-vascularis": (0.78, 0.25, 0.45, 1.0),
    "spiral-limbus": (0.95, 0.80, 0.55, 1.0),
    "spiral-ganglion": (0.91, 0.76, 0.27, 1.0),
    "cochlear-nerve": (0.95, 0.86, 0.50, 1.0),
}


# Labels of the canal structures: in-section offsets (u, v as fractions of the half width and of
# the height above or depth below the partition) and the angle of the ordinary label. The scala
# media and the basilar membrane, narrow at the base, are placed on their own sections instead.
# Illustrative: chosen for legibility.
CANAL_LABEL_OFFSETS = {
    "scala-tympani": (0.0, -1.0),
    "scala-vestibuli": (-0.2, 1.0),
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
    "scala-media": 545.0,
    "basilar-membrane": 185.0,
    "osseous-spiral-lamina": 365.0,
}
# The otic capsule is labelled in the bone above and lateral to the middle turn, on the cut face
# (545° = 185° + one turn): clear of the canal labels, which sit inside or beside the canal.
CAPSULE_SECTION_LABEL_DEG = 545.0
SECTIONED = (*SECTION_LABEL_ANGLES_DEG, "otic-capsule", "spiral-ligament", "stria-vascularis", "spiral-limbus")


def section_plane() -> dict:
    """glTF plane {normal, constant}: points with normal · p + constant < 0 are clipped."""
    phi = math.radians(SECTION_AZIMUTH_DEG)
    # OCF normal (sin φ, -cos φ, 0): perpendicular to the azimuth, pointing to the kept half.
    normal = ocf_to_gltf(np.array([math.sin(phi), -math.cos(phi), 0.0]))[0]
    return {"normal": [float(x) for x in snap(normal, 6)], "constant": 0.0}


def _scala_media_label(spiral: Spiral, t: float) -> tuple[float, float]:
    """A point in the lateral, taller part of the scala media, halfway up: a click a little
    medial to it and below it still lands in the duct."""
    sec = section(spiral, t)
    c = p("contact_gap")
    lip = (sec.lip + c, _limbus(spiral, t)[2][1])
    u = lip[0] + 0.75 * (sec.w - _stria_inset(spiral, t) - lip[0])
    top = lip[1] + (u - lip[0]) * math.tan(sec.reissner) - c / math.cos(sec.reissner)
    floor = sec.membrane if u > sec.bm_edge else sec.lamina
    return u, floor + 0.5 * (top - floor)


def _in_the_wall(spiral: Spiral, t: float, angle_deg: float) -> tuple[float, float]:
    """A point in the bone beyond the canal and its ligament, 0.8 of the capsule wall out along
    the direction ``angle_deg`` from the canal's centre (0 lateral, 90 up)."""
    a = math.radians(angle_deg)
    # The outline is star-shaped about the centre, so the ray leaves it once.
    hit = _ray_hits(np.array(bony_canal_outline(spiral, t, 0.0)), np.zeros(2), np.array([a]))[0]
    out = float(np.linalg.norm(hit)) + 0.8 * p("capsule_wall")
    return out * math.cos(a), out * math.sin(a)


def snap(values: np.ndarray, decimals: int) -> np.ndarray:
    """Rounds to a fixed grid; `+ 0.0` turns -0.0 into 0.0, which differ in their bytes."""
    return np.round(values, decimals) + 0.0


def build(out_glb: Path, out_manifest: Path) -> dict:
    theta_max = math.radians(p("angular_length"))
    spiral = Spiral.fit(p("basal_turn_diameter"), theta_max, p("apex_lateral_radius"))
    t_part = theta_max - math.radians(p("helicotrema_extent"))
    deg = math.radians
    capsule = Capsule(spiral, t_part)
    modiolus = capsule.modiolus

    geometries: dict[str, Geometry] = {
        "scala-tympani": sweep(spiral, profile_scala_tympani, 0.0, t_part),
        "scala-vestibuli": sweep(spiral, profile_scala_vestibuli, 0.0, t_part),
        "scala-media": sweep(spiral, profile_scala_media, deg(3.0), t_part - deg(4.0)),
        "basilar-membrane": sweep(spiral, profile_basilar_membrane, 0.0, t_part),
        "osseous-spiral-lamina": sweep(spiral, profile_osl, 0.0, t_part),
        "helicotrema": sweep(spiral, profile_full, t_part, theta_max),
        "round-window": sweep(spiral, profile_round_window, *map(deg, ROUND_WINDOW_DEG)),
        "modiolus": modiolus.housing(),
        "otic-capsule": capsule.geometry(),
        "spiral-ligament": sweep(spiral, profile_spiral_ligament, 0.0, theta_max),
        "stria-vascularis": sweep(spiral, profile_stria, deg(3.0), t_part - deg(4.0)),
        "spiral-limbus": sweep(spiral, profile_limbus, 0.0, t_part),
        "spiral-ganglion": ganglion_geometry(spiral),
        "cochlear-nerve": _merge([nerve_geometry(modiolus), nerve_below(capsule.z_bot)]),
    }

    def anchor(t_deg: float, u: float, v: float) -> list[float]:
        pt = spiral.point(deg(t_deg), u, v)
        return [float(x) for x in snap(ocf_to_gltf(pt)[0], 4)]

    def wh(t_deg: float) -> tuple[float, float, float]:
        """Half width, height above and depth below the partition."""
        return section_extent(spiral, deg(t_deg))

    def canal_anchor(name: str, t_deg: float) -> list[float]:
        """The label point of a canal structure at angle t, from its in-section offsets."""
        if name == "scala-media":
            return anchor(t_deg, *_scala_media_label(spiral, deg(t_deg)))
        if name == "basilar-membrane":
            # On the membrane, which is narrow at the base.
            sec = section(spiral, deg(t_deg))
            return anchor(t_deg, sec.w - 0.5 * sec.bm_width, 0.0)
        u_frac, v_frac = CANAL_LABEL_OFFSETS[name]
        w, up, down = wh(t_deg)
        return anchor(t_deg, u_frac * w, v_frac * (up if v_frac > 0 else down))

    def ligament_anchor(t_deg: float, k: int) -> list[float]:
        # Across the band at its k-th point from the bottom.
        return anchor(t_deg, *band_midpoint(profile_spiral_ligament(spiral, deg(t_deg)), k))

    def stria_anchor(t_deg: float) -> list[float]:
        return anchor(t_deg, *band_midpoint(profile_stria(spiral, deg(t_deg)), STRIA_SAMPLES // 2))

    def limbus_anchor(t_deg: float) -> list[float]:
        # The middle of the limbus: between its foot and its lip.
        foot, _, lip, _ = _limbus(spiral, deg(t_deg))
        return anchor(t_deg, (foot[0] + lip[0]) / 2, (foot[1] + lip[1]) / 2)

    def ganglion_anchor(t_deg: float) -> list[float]:
        uc, vc, _, _ = ganglion_section(spiral, deg(t_deg))
        return anchor(t_deg, uc, vc)

    def axial(r: float, phi_deg: float, z: float) -> list[float]:
        """A point given by its radius, azimuth and height (OCF), in glTF."""
        phi = deg(phi_deg)
        pt = np.array([r * math.cos(phi), r * math.sin(phi), z])
        return [float(x) for x in snap(ocf_to_gltf(pt)[0], 4)]

    nerve_zs, nerve_radii = nerve_profile(modiolus)
    basal_ganglion = ganglion_section(spiral, deg(185.0))
    below_mid = capsule.z_bot - p("capsule_clearance") - 0.5 * p("cochlear_nerve_shown")
    # Facing the default camera, which looks from glTF (+x, +y, +z): OCF azimuth about -49 deg.
    facing = math.degrees(math.atan2(-15.0, 13.0))

    t_hel = math.degrees((t_part + theta_max) / 2)
    _, h_hel, _ = wh(t_hel)
    anchors = {
        **{name: canal_anchor(name, t) for name, t in CANAL_LABEL_ANGLES_DEG.items()},
        "helicotrema": anchor(t_hel, 0.0, h_hel),
        "round-window": anchor(-1.3, 0.0, -0.5 * wh(0)[2]),
        # On the flank of its base, below the basal turn and facing the default camera (its core
        # holds the cochlear nerve).
        "modiolus": axial(modiolus_reach(spiral, deg(facing % 360.0)), facing, 0.5 * modiolus.z_bot),
        # On the outer surface, lateral to the basal turn and facing the default camera.
        "otic-capsule": anchor(45.0, wh(45.0)[0] + p("capsule_wall"), 0.0),
        "spiral-ligament": ligament_anchor(330.0, LIGAMENT_SAMPLES // 2),
        "stria-vascularis": stria_anchor(80.0),
        "spiral-limbus": limbus_anchor(110.0),
        "spiral-ganglion": ganglion_anchor(100.0),
        "cochlear-nerve": axial(0.5 * p("cochlear_nerve_diameter"), facing, below_mid),
    }
    # Same in-section offsets, moved to where the canal crosses the section plane.
    section_anchors = {
        **anchors,
        **{name: canal_anchor(name, t) for name, t in SECTION_LABEL_ANGLES_DEG.items()},
        # Lateral wall labels on the left cut (365°), one below the other; the limbus higher up.
        "spiral-ligament": ligament_anchor(365.0, 4),
        "stria-vascularis": stria_anchor(365.0),
        "spiral-limbus": limbus_anchor(725.0),
        # Neural labels in the core: the ganglion beside the basal turn's cut (the middle turn's
        # carries the scala media's label), the nerve low in its trunk on the other cut, and the
        # bone below the basal ganglion, between the trunk and the basal turn.
        "spiral-ganglion": ganglion_anchor(185.0),
        "cochlear-nerve": axial(0.5 * float(nerve_radii[len(nerve_radii) // 4]), SECTION_AZIMUTH_DEG, float(nerve_zs[len(nerve_zs) // 4])),
        "modiolus": axial(
            # Midway between the nerve's trunk and the inner edge of the basal ganglion, and
            # between the bottom of the basal turn and the modiolus's floor.
            0.5 * (float(nerve_radii[0]) + float(spiral.center_radius(deg(185.0))) + basal_ganglion[0] - basal_ganglion[2]),
            185.0,
            0.5 * (float(spiral.center_z(deg(185.0))) - wh(185.0)[2] + modiolus.z_bot),
        ),
        # In the bone, diagonally above and lateral to the canal.
        "otic-capsule": anchor(CAPSULE_SECTION_LABEL_DEG, *_in_the_wall(spiral, deg(CAPSULE_SECTION_LABEL_DEG), 60.0)),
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
        [spiral.point(t, section(spiral, t).w - 0.5 * section(spiral, t).bm_width, 0.0) for t in ts]
    )
    # The bone and the ligament lining it are not part of the canal: they would inflate its height.
    all_points = snap(np.vstack([g.positions for name, g in geometries.items() if name not in OUTSIDE_CANAL]), 4)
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
        # Quantities that vary along the spiral: values at the listed angles, interpolated
        # smoothly (monotone cubic) in between.
        "keyframes": {
            "angles_deg": list(KEYFRAME_DEG),
            "parameters": {k: {**asdict(v), "values": list(v.values)} for k, v in KEYFRAMES.items()},
        },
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
