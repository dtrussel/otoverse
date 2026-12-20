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

GENERATOR_VERSION = "0.10.0"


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
    "lamina_taper": Param(
        1.0,
        "ratio",
        "illustrative",
        "Share of the bridge (from the spiral limbus's lip to the basilar membrane) over which the "
        "osseous spiral lamina thins from its full thickness to the basilar membrane's, smoothly, "
        "so the partition under the organ of Corti is continuous. The lamina thins towards its "
        "tympanic lip and the habenula perforata (standard anatomy, not verified in a source), "
        "and the bridge beyond the bone is soft tissue (Raufer et al. 2020); the shape and "
        "extent of the taper are a drawing choice.",
    ),
    "basilar_membrane_thickness": Param(
        0.03,
        "mm",
        "illustrative",
        "Drawn thickness of the basilar membrane plate. The real membrane is about 1 um thick "
        "(Liu et al. 2015, basilar membrane): drawn thicker so it stays visible.",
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
        "canal cavity (grown by capsule_clearance) and some bone in between.",
    ),
    "modiolus_flare": Param(
        2.0,
        "mm/mm",
        "illustrative",
        "How fast the modiolus widens away from a turn above or below it (radius gained per mm of "
        "height), so it rounds over and under the turns instead of stepping. Also the slope of its "
        "tip under the apical turn. No measured value: chosen for a smooth, cone-like core.",
    ),
    "modiolus_fillet": Param(
        0.3,
        "mm",
        "illustrative",
        "Smoothing where the limits set by neighbouring turns meet (radius of a smooth minimum), "
        "so the modiolus's side has no creases. Rendering choice.",
    ),
    "modiolus_base_flare": Param(
        0.4,
        "mm",
        "illustrative",
        "How far the modiolus's base reaches beyond the medial wall of the lowest turn, following "
        "the turn's floor round underneath before it drops to its flat base.",
    ),
    "modiolus_tip": Param(
        0.12,
        "mm",
        "illustrative",
        "The modiolus ends where the turns leave it less than this radius on some side: its top, "
        "under the apical turn.",
    ),
    "capsule_wall": Param(
        0.5,
        "mm",
        "illustrative",
        "Bone drawn beyond the outermost canal wall. The real otic capsule has no outer surface "
        "of its own: it merges into the petrous part of the temporal bone.",
    ),
    "capsule_fillet": Param(
        1.2,
        "mm",
        "illustrative",
        "Rounding of the otic capsule's outer surface where the bone round neighbouring turns meets "
        "(radius of a smooth union): the grooves between the turns of the shell. Rendering choice.",
    ),
    "capsule_clearance": Param(
        0.03,
        "mm",
        "illustrative",
        "Gap between the capsule and the canal it houses, so their surfaces do not coincide "
        "(rendering only; in reality the endosteum lines the canal directly). The modiolus has "
        "none: the capsule's cavity for it is its own surface, so the two bones meet seamlessly.",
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
        "The mean width of its section: drawn slightly oval below the capsule "
        "(cochlear_nerve_ovality), grooved (cochlear_nerve_groove) and, in the modiolus, lobed by "
        "the room the turns leave it.",
    ),
    "cochlear_nerve_fan": Param(
        0.5,
        "mm/mm",
        "illustrative",
        "How fast the nerve's trunk widens from its width in the internal auditory canal as it "
        "rises into the modiolus (radius gained per mm), fanning out towards the spiral ganglion. "
        "The real fibres spread through the bony base (tractus spiralis foraminosus) to Rosenthal's "
        "canal; this rate is a drawing choice.",
    ),
    "cochlear_nerve_fill": Param(
        0.45,
        "ratio",
        "illustrative",
        "Share of the room in the modiolus (out to its side, or to the ganglion where it lies at "
        "that height) that the trunk takes at most, leaving bone visible around it.",
    ),
    "cochlear_nerve_twist": Param(
        40.0,
        "deg/mm",
        "illustrative",
        "How fast the long axis of the slightly oval nerve turns below the capsule, suggesting the "
        "twisted course of its fibres (a 'rotated drape' in one specimen, Li et al. 2025). "
        "Direction and rate are not from a measurement.",
    ),
    "cochlear_nerve_end_rounding": Param(
        0.25,
        "mm",
        "illustrative",
        "Height over which the nerve's ends round off: the base of its trunk on the modiolus's "
        "floor and both ends of the stretch drawn below the capsule. The fibres really pass on "
        "through the perforated bone between them (tractus spiralis foraminosus); the rounding "
        "keeps the drawn bundle from ending in flat caps.",
    ),
    "cochlear_nerve_tip_rounding": Param(
        0.5,
        "mm",
        "illustrative",
        "Height of the dome in which the trunk ends at the top of the modiolus, where its fibres "
        "have left for the apical turn. A drawing choice.",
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
    "surface_relief_wavelength": Param(
        2.4,
        "mm",
        "illustrative",
        "Longest wavelength of the gentle, irregular relief on the outer surfaces (a sum of a few "
        "plane waves in fixed directions, shorter ones weaker), so the shells do not look "
        "machine-smooth. A drawing choice, not a measured surface texture.",
    ),
    "capsule_relief": Param(
        0.08,
        "mm",
        "illustrative",
        "Largest departure of the capsule's outer surface from its smooth shell, outward or inward "
        "(a sixth of the wall): enough to catch the light, far too little to thin the bone. The "
        "flat base keeps none.",
    ),
    "modiolus_relief": Param(
        0.025,
        "mm",
        "illustrative",
        "Largest outward departure of the modiolus's surface from its smooth shape, horizontal so "
        "its flat base stays flat; outward only, so the cavities for the neural tissue keep their "
        "bone. Under half the bone left between the modiolus and the canal's cavity.",
    ),
    "cochlear_nerve_fascicles": Param(
        7.0,
        "count",
        "illustrative",
        "Number of shallow grooves round the nerve, suggesting bundles of fibres twisting with it. "
        "The cochlear nerve is made of many such bundles; this number is a drawing choice.",
    ),
    "cochlear_nerve_groove": Param(
        0.12,
        "ratio",
        "illustrative",
        "Depth of the grooves between the nerve's bundles, as a share of its radius; cut inward only, "
        "so the nerve never grows into the bone around it.",
    ),
    "capsule_basal_cut": Param(
        -5.0,
        "deg",
        "illustrative",
        "Angle of the flat face that ends the capsule just beyond the canal's basal end. The hook "
        "region, round window niche and vestibule that continue from here are not modelled.",
    ),
    "organ_medial_reach": Param(
        0.6,
        "ratio",
        "illustrative",
        "How far the organ of Corti reaches medially from the tympanic lip (the inner hair cell and "
        "its supporting cells over the lip), in tunnel-floor widths. No human value found.",
    ),
    "organ_lateral_reach": Param(
        0.85,
        "ratio",
        "illustrative",
        "How far the organ of Corti (to the end of its Hensen's and Claudius cells) reaches across "
        "the basilar membrane, as a fraction of the membrane's width; capped by the stria where the "
        "canal is narrow. No human value found: with the measured width-to-height ratio "
        "(organ_of_corti_aspect) it sets the organ's absolute size.",
    ),
    "tunnel_wall": Param(
        0.12,
        "ratio",
        "illustrative",
        "Thickness of the pillar cells and of the tunnel's floor round the tunnel of Corti, as a "
        "fraction of the tunnel's height (at least min_tunnel_wall). Chosen for legibility.",
    ),
    "min_tunnel_wall": Param(
        0.005,
        "mm",
        "illustrative",
        "Thinnest the pillars round the tunnel of Corti are drawn.",
    ),
    "tectorial_thickness": Param(
        0.5,
        "ratio",
        "illustrative",
        "Greatest thickness of the tectorial membrane, over the hair cells, as a fraction of the "
        "organ of Corti's height. No human value found; it thins towards the limbus and its "
        "lateral edge.",
    ),
    "subtectorial_gap": Param(
        0.015,
        "mm",
        "illustrative",
        "Gap between the tectorial membrane and the top of the organ of Corti. In life the outer "
        "hair cells' stereocilia are embedded in the membrane; the gap keeps the two solids and the "
        "endolymph between them apart, and makes the subtectorial space visible.",
    ),
    # Shape constants of the drawing: no anatomical value, each chosen so a form reads.
    "duct_start": Param(
        3.0,
        "deg",
        "illustrative",
        "Where the scala media and what it holds (stria, organ of Corti, tectorial membrane) begin "
        "along the spiral: just past the canal's basal end cap, so their own end caps stay inside "
        "the canal.",
    ),
    "duct_end_trim": Param(
        4.0,
        "deg",
        "illustrative",
        "How far short of the end of the partition the scala media and what it holds end: the "
        "duct ends blindly before the helicotrema.",
    ),
    "round_window_start": Param(
        -2.0,
        "deg",
        "illustrative",
        "Angular start of the round window membrane, just before the canal's basal end at 0 deg.",
    ),
    "round_window_end": Param(
        -0.6,
        "deg",
        "illustrative",
        "Angular end of the round window membrane, short of the canal's basal end cap.",
    ),
    "surface_relief_gain": Param(
        2.5,
        "-",
        "illustrative",
        "Soft saturation (tanh gain) of the summed relief waves: the plain sum mostly stays near "
        "zero, the gain spreads it over -1..1 without creasing it.",
    ),
    "capsule_relief_fade": Param(
        0.4,
        "mm",
        "illustrative",
        "Height over which the capsule's relief fades in above its flat base.",
    ),
    "modiolus_relief_fade": Param(
        0.3,
        "mm",
        "illustrative",
        "Distance from the axis over which the modiolus's relief fades out towards its apex, so the "
        "tip on the axis stays put.",
    ),
    "modiolus_fade": Param(
        40.0,
        "deg",
        "illustrative",
        "Beyond the canal's ends its impression in the core fades over this angle (rendering only: "
        "the core stays smooth all round, where the canal begins and where it ends).",
    ),
    "modiolus_under_curve": Param(
        0.5,
        "-",
        "illustrative",
        "Under a turn the core widens as the height below the turn to this power: at first along "
        "the turn's floor, then curving down to the turn below.",
    ),
    "ganglion_shift": Param(
        0.4,
        "mm",
        "illustrative",
        "How far the ganglion may move down (or half as far up) from the partition's level, to "
        "where the side of the core bulges out most.",
    ),
    "ganglion_axis_clearance": Param(
        0.4,
        "ratio",
        "illustrative",
        "The ganglion's radial half-size is at most this share of its centre's distance from the "
        "axis, so it stays clear of the axis where the coil turns tightly.",
    ),
    "cochlear_nerve_trunk_curvature": Param(
        0.4,
        "mm",
        "illustrative",
        "Above and below the ganglion the trunk's room widens as the square of the height past it "
        "divided by this length, so the trunk curves round the ganglion instead of stepping.",
    ),
    "cochlear_nerve_min_radius": Param(
        0.06,
        "mm",
        "illustrative",
        "The trunk ends where the room in the core leaves it less than this radius anywhere round "
        "the axis: thinner, it would not read.",
    ),
    "cochlear_nerve_ovality": Param(
        0.08,
        "ratio",
        "illustrative",
        "Ovality of the nerve's section below the capsule: radius +/- this share, enough for its "
        "twist to read.",
    ),
    "cochlear_nerve_groove_wander": Param(
        0.6,
        "rad",
        "illustrative",
        "How far the grooves between the nerve's bundles wander round it with the surface relief, "
        "so they do not read as machined flutes.",
    ),
    "cochlear_nerve_groove_sharpness": Param(
        6.0,
        "-",
        "illustrative",
        "Power of the raised cosine that shapes each groove: higher, narrower grooves between "
        "broader bundles.",
    ),
    "cochlear_nerve_groove_depth_variation": Param(
        0.25,
        "ratio",
        "illustrative",
        "Share of the groove depth that varies along the nerve with the surface relief.",
    ),
    "cochlear_nerve_groove_depth_scale": Param(
        1.7,
        "-",
        "illustrative",
        "Scale of the relief field that varies the groove depth, relative to the field that makes "
        "the grooves wander: the two do not move in step.",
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
        "0.42 mm at the apex in one human specimen (Liu et al. 2015, basilar membrane), mapped by its turn labels. "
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
    # Organ of Corti. Giese et al. 2024 (one human cochlea, mid-modiolar section) give values in five
    # frequency regions, placed at the model's Greenwood positions (8-16 kHz 51 deg, 500-1000 Hz
    # 378 deg, 250-500 Hz 491 deg, 125-250 Hz 615 deg, 20-125 Hz 820 deg) and read off at the
    # keyframes, holding the end values.
    "pillar_share": Keyframes(
        (0.30, 0.323, 0.354, 0.364, 0.358, 0.373),
        "ratio",
        "sourced",
        "Width of the pillar cells' base, the floor of the tunnel of Corti, over the basilar "
        "membrane's width: 30-37 % (Giese et al. 2024, Table 3; 38.9 -> 110.6 um).",
    ),
    "pillar_angle": Keyframes(
        (57.8, 68.3, 79.2, 76.6, 83.2, 85.9),
        "deg",
        "sourced",
        "Angle between the inner and outer pillar cells at the apex of the tunnel of Corti: 57.8 deg "
        "at 8-16 kHz to 85.9 deg at 20-125 Hz (Giese et al. 2024, Table 4).",
    ),
    "pillar_ratio": Keyframes(
        (1.07, 1.17, 1.28, 1.38, 1.49, 1.60),
        "ratio",
        "qualitative",
        "Length of the outer over the inner pillar cell: 46/43 um at the base to 99/62 um at the "
        "apex (Giese et al. 2024, text); only the ends are given, so linear in between.",
    ),
    "reticular_lamina_slope": Keyframes(
        (10.0, 13.7, 19.3, 27.4, 28.4, 27.1),
        "deg",
        "sourced",
        "Slope of the reticular lamina (the organ's top over the hair cells) to the basilar "
        "membrane: 10 deg at 8-16 kHz to 27-29 deg at low frequencies (Giese et al. 2024, Table 4).",
    ),
    "organ_of_corti_aspect": Keyframes(
        (2.1, 2.4, 2.5, 2.6, 2.6, 2.6),
        "ratio",
        "sourced",
        "Width (inner hair cells to Hensen's cells) over height of the organ of Corti: 2.1 at the "
        "base to 2.6 at the apex by X-ray microscopy, one human specimen (Jang et al. 2026, "
        "Table 2), at the model's Greenwood positions of its five regions.",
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

    @property
    def taper_start(self) -> float:
        """Where the lamina starts to thin towards the basilar membrane."""
        return self.bm_edge - p("lamina_taper") * self.bridge

    def half_thickness(self, u: float) -> float:
        """Half the partition's thickness at u: the lamina's medially, thinning smoothly over the
        bridge to the basilar membrane's, which it keeps laterally."""
        if u <= self.taper_start:
            return self.lamina
        if u >= self.bm_edge:
            return self.membrane
        f = (u - self.taper_start) / (self.bm_edge - self.taper_start)
        return self.lamina + (self.membrane - self.lamina) * f * f * (3 - 2 * f)

    def taper(self, u0: float, u1: float, side: float = 1.0, n: int = 0) -> list[tuple[float, float]]:
        """The partition's upper surface (side 1) or lower one (side -1) from u0 to u1, in n
        points (by default TAPER_SAMPLES + 1): the same count at every angle, as sweep needs."""
        n = n or TAPER_SAMPLES + 1
        return [(float(u), side * self.half_thickness(float(u))) for u in np.linspace(u0, u1, n)]


TAPER_SAMPLES = 8  # points along the lamina's thinning edge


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
    """The floor from the modiolar to the lateral wall; the roof is the partition, thinner under
    the basilar membrane than under the lamina, which thins towards it."""
    sec = section(spiral, t)
    m, e, w = sec.membrane, sec.bm_edge, sec.w
    floor = _floor(sec, math.pi, 0.0, ARC_SAMPLES)
    return [floor, [floor[-1], (w, -m), *sec.taper(e, sec.taper_start, -1.0), floor[0]]]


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
    outer = [around[-1], (sec.w - d, sec.membrane)]
    lateral = [outer[-1], *_dome(sec, 0.0, a_top, 10, -d)]
    lip = (sec.lip + c, _limbus(spiral, t)[2][1])
    # Round the tectorial membrane: over it, round its edge and back under it to the limbus.
    tm_path = _offset_polyline(tectorial_outline(spiral, t)[::-1], c)
    # Its ends on the scala media's medial wall, which runs straight down from the lip.
    tm_path[0], tm_path[-1] = (lip[0], tm_path[0][1]), (lip[0], tm_path[-1][1])
    return [floor, around, outer, lateral, [lateral[-1], lip], [lip, *tm_path], [tm_path[-1], floor[0]]]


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
    """A plate from the modiolar wall, thinning over the bridge to the basilar membrane's edge."""
    sec = section(spiral, t)
    u0, e, g, m = -sec.w * 0.995, sec.bm_edge, sec.lamina, sec.membrane
    lower = [(u0, -g), *sec.taper(sec.taper_start, e, -1.0)]
    upper = [*sec.taper(e, sec.taper_start), (u0, g)]
    return [lower, [lower[-1], (e, m)], upper, [upper[-1], lower[0]]]


def profile_basilar_membrane(spiral: Spiral, t: float) -> Profile:
    sec = section(spiral, t)
    return _plate(sec.bm_edge, sec.w * 0.995, 2 * sec.membrane)


def profile_full(spiral: Spiral, t: float) -> Profile:
    return [canal_outline(spiral, t)]


def profile_round_window(spiral: Spiral, t: float) -> Profile:
    # A slightly smaller copy of the scala tympani section.
    return [[(0.88 * u, 0.88 * v) for u, v in seg] for seg in profile_scala_tympani(spiral, 0.0)]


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
    u_med = e - p("organ_medial_reach") * base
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


def duct_span(t_part: float) -> tuple[float, float]:
    """Angles (rad) between which the scala media and what it holds are swept."""
    return math.radians(p("duct_start")), t_part - math.radians(p("duct_end_trim"))


def organ_geometry(spiral: Spiral, t_part: float) -> Geometry:
    """The organ of Corti, with the tunnel of Corti as a cavity inside it, over the duct's span.
    It carries the tonotopic map too, so its uv.x is that of the basilar membrane under it (swept
    from 0 to t_part)."""
    t0, t1 = duct_span(t_part)
    span = (0.0, t_part)
    organ = sweep(spiral, profile_organ_of_corti, t0, t1, uv_span=span)
    return _merge([organ, _inward(sweep(spiral, profile_tunnel, t0, t1, uv_span=span))])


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


def _grid_strip(index: np.ndarray, hint) -> tuple[list[tuple[int, int, int]], list[np.ndarray]]:
    """Two triangles per cell of a grid of vertex ids (``index[j, i]``; rows are the outer steps,
    columns the inner ones), without the degenerate ones where vertices are shared, and the
    outward hint ``hint(j, i)`` of each triangle's cell. Wind them with ``_orient``."""
    tris, hints = [], []
    for j in range(index.shape[0] - 1):
        for i in range(index.shape[1] - 1):
            a, b, c, d = index[j, i], index[j, i + 1], index[j + 1, i], index[j + 1, i + 1]
            h = hint(j, i)
            for tri in ((a, c, b), (b, c, d)):
                if len(set(tri)) == 3:
                    tris.append(tri)
                    hints.append(h)
    return tris, hints


def _centre_length(spiral: Spiral, ts: np.ndarray) -> np.ndarray:
    """Length of the canal's centre line from the basal end (0) to each angle in ts (mm)."""
    fine = np.radians(np.arange(0.0, math.degrees(float(np.max(ts))) + 0.25, 0.25))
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
) -> Geometry:
    """Sweep a (possibly angle-dependent) profile along the spiral from t0 to t1.

    uv.x is the fraction of the way along the sweep, by the length of the canal's centre line;
    with ``uv_span`` (angles), the fraction of the way through that span instead, so a structure
    swept over part of another's stretch shares its uv.x at each angle."""
    steps = max(2, int(math.ceil(math.degrees(t1 - t0) / step_deg)) + 1)
    ts = np.linspace(t0, t1, steps)

    centers = np.array([spiral.point(t, 0.0, 0.0) for t in ts])
    if uv_span is None:
        seglen = np.linalg.norm(np.diff(centers, axis=0), axis=1)
        arclen = np.concatenate([[0.0], np.cumsum(seglen)])
        along = arclen / arclen[-1]
    else:
        lo, hi = _centre_length(spiral, np.array(uv_span))
        along = np.clip((_centre_length(spiral, ts) - lo) / (hi - lo), 0.0, 1.0)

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


def _smoothstep(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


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
    return _rz(spiral, t, bony_canal_outline(spiral, t, p("modiolus_clearance")))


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


# Structures around the canal rather than in it, left out of the canal's derived metrics. The
# modiolus's base reaches below the basal turn, so the model height is the canal's own.
OUTSIDE_CANAL = ("otic-capsule", "spiral-ligament", "cochlear-nerve", "modiolus")


CAPSULE_RAYS = 160
# The outer surface is finer than the canal's cavity: its relief needs the vertices.
CAPSULE_OUTER_STEP_DEG = 2.5
CAPSULE_STEP_DEG = 5.0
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
        fade = _smoothstep((pts[:, 2] - self.z_bot) / p("capsule_relief_fade"))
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
            # The bony canal: the fluid spaces and the spiral ligament on their lateral side.
            outline = bony_canal_outline(spiral, t, gap)
            return [[*outline, outline[0]]]

        # Past both ends of the canal far enough to clear its end caps and the round window, but
        # short of the basal cut, which must stay solid bone for the surface to be closed.
        start = math.radians(p("round_window_start") - 1.0)
        if not (start > math.radians(p("capsule_basal_cut"))):
            raise ValueError("the canal cavity reaches the basal cut")
        end = s.theta_max + 2 * gap / float(s.center_radius(s.theta_max))
        canal = sweep(s, grown_canal, start, end, step_deg=CAPSULE_STEP_DEG)
        return [_inward(canal), _inward(self.modiolus.geometry())]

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
    "organ-of-corti": (0.96, 0.62, 0.66, 1.0),
    "tectorial-membrane": (0.80, 0.86, 0.95, 1.0),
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
# Where the section plane cuts the basal turn on its far side (the near side, at 5°, is the
# canal's basal end).
BASAL_SECTION_DEG = SECTION_AZIMUTH_DEG + 180.0
# Where each cut structure is labelled on the cut face, spread over turns so labels don't overlap;
# the others are not cut and keep their anchor.
SECTION_LABEL_ANGLES_DEG = {
    "scala-tympani": BASAL_SECTION_DEG,
    "scala-vestibuli": BASAL_SECTION_DEG,
    "scala-media": 545.0,
    "basilar-membrane": BASAL_SECTION_DEG,
    "osseous-spiral-lamina": 365.0,
}
# The otic capsule is labelled in the bone above and lateral to the middle turn, on the cut face
# (545° = 185° + one turn): clear of the canal labels, which sit inside or beside the canal.
CAPSULE_SECTION_LABEL_DEG = 545.0
# The organ of Corti and the tectorial membrane are labelled on the middle turn's cut face, which
# the Section close-up view frames.
ORGAN_SECTION_DEG = 545.0
SECTIONED = (
    *SECTION_LABEL_ANGLES_DEG,
    "otic-capsule",
    "spiral-ligament",
    "stria-vascularis",
    "spiral-limbus",
    "organ-of-corti",
    "tectorial-membrane",
)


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
    floor = sec.half_thickness(u)
    # Above the organ of Corti and the tectorial membrane where they reach this far.
    o = organ_of_corti(spiral, t)
    floor = max(floor, _top_at(o.top, u) + c, _top_at(tectorial_outline(spiral, t), u) + c)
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
    duct = duct_span(t_part)

    geometries: dict[str, Geometry] = {
        "scala-tympani": sweep(spiral, profile_scala_tympani, 0.0, t_part),
        "scala-vestibuli": sweep(spiral, profile_scala_vestibuli, 0.0, t_part),
        "scala-media": sweep(spiral, profile_scala_media, *duct),
        "basilar-membrane": sweep(spiral, profile_basilar_membrane, 0.0, t_part),
        "osseous-spiral-lamina": sweep(spiral, profile_osl, 0.0, t_part),
        "helicotrema": sweep(spiral, profile_full, t_part, theta_max),
        "round-window": sweep(spiral, profile_round_window, deg(p("round_window_start")), deg(p("round_window_end"))),
        "modiolus": modiolus.housing(),
        "otic-capsule": capsule.geometry(),
        "spiral-ligament": sweep(spiral, profile_spiral_ligament, 0.0, theta_max),
        "stria-vascularis": sweep(spiral, profile_stria, *duct),
        "spiral-limbus": sweep(spiral, profile_limbus, 0.0, t_part),
        "spiral-ganglion": ganglion_geometry(spiral),
        "cochlear-nerve": _merge([nerve_geometry(modiolus), nerve_below(capsule.z_bot)]),
        # In the scala media, over the same stretch of the spiral; its uv.x is the membrane's.
        "organ-of-corti": organ_geometry(spiral, t_part),
        "tectorial-membrane": sweep(spiral, profile_tectorial, *duct),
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

    def organ_anchor(t_deg: float) -> list[float]:
        # In the Hensen's cells, lateral to the tunnel: halfway up the organ.
        o = organ_of_corti(spiral, deg(t_deg))
        return anchor(t_deg, o.hensen[0], o.floor[-1][1] + 0.45 * o.height)

    def tectorial_anchor(t_deg: float) -> list[float]:
        # Midway through its thickness, over the pillar cells.
        ring = tectorial_outline(spiral, deg(t_deg))
        u = organ_of_corti(spiral, deg(t_deg)).pillar_head[0]
        return anchor(t_deg, u, 0.5 * (_top_at(ring, u) - _top_at([(x, -y) for x, y in ring], u)))

    def ganglion_anchor(t_deg: float) -> list[float]:
        uc, vc, _, _ = ganglion_section(spiral, deg(t_deg))
        return anchor(t_deg, uc, vc)

    def axial(r: float, phi_deg: float, z: float) -> list[float]:
        """A point given by its radius, azimuth and height (OCF), in glTF."""
        phi = deg(phi_deg)
        pt = np.array([r * math.cos(phi), r * math.sin(phi), z])
        return [float(x) for x in snap(ocf_to_gltf(pt)[0], 4)]

    nerve_zs, nerve_radii = nerve_profile(modiolus)
    section_col = int(round(SECTION_AZIMUTH_DEG / NERVE_STEP_DEG))
    core_col = int(round(BASAL_SECTION_DEG / NERVE_STEP_DEG))
    nerve_low = float(nerve_zs[0] + 0.25 * (nerve_zs[-1] - nerve_zs[0]))
    core_z = 0.5 * (float(spiral.center_z(deg(BASAL_SECTION_DEG))) - section_extent(spiral, deg(BASAL_SECTION_DEG))[2] + modiolus.z_bot)
    below_mid = capsule.z_bot - p("capsule_clearance") - 0.5 * p("cochlear_nerve_shown")
    # Facing the default camera, which looks from glTF (+x, +y, +z): OCF azimuth about -49 deg.
    # Keep in step with the overview pose in src/content/views.ts (position x 13, z 15).
    facing = math.degrees(math.atan2(-15.0, 13.0))

    t_hel = math.degrees((t_part + theta_max) / 2)
    _, h_hel, _ = wh(t_hel)
    anchors = {
        **{name: canal_anchor(name, t) for name, t in CANAL_LABEL_ANGLES_DEG.items()},
        "helicotrema": anchor(t_hel, 0.0, h_hel),
        "round-window": anchor(-1.3, 0.0, -0.5 * wh(0)[2]),
        # On the flank of its base, below the basal turn and facing the default camera (its core
        # holds the cochlear nerve).
        "modiolus": axial(modiolus.radius_at(deg(facing % 360.0), 0.5 * modiolus.z_bot), facing, 0.5 * modiolus.z_bot),
        # On the outer surface, lateral to the basal turn and facing the default camera.
        "otic-capsule": anchor(45.0, wh(45.0)[0] + p("capsule_wall"), 0.0),
        "spiral-ligament": ligament_anchor(330.0, LIGAMENT_SAMPLES // 2),
        "stria-vascularis": stria_anchor(80.0),
        "spiral-limbus": limbus_anchor(110.0),
        "spiral-ganglion": ganglion_anchor(100.0),
        "cochlear-nerve": axial(0.5 * p("cochlear_nerve_diameter"), facing, below_mid),
        # Facing the default camera, near the limbus's label.
        "organ-of-corti": organ_anchor(130.0),
        "tectorial-membrane": tectorial_anchor(150.0),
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
        "spiral-ganglion": ganglion_anchor(BASAL_SECTION_DEG),
        "cochlear-nerve": axial(0.5 * float(np.interp(nerve_low, nerve_zs, nerve_radii[:, section_col])), SECTION_AZIMUTH_DEG, nerve_low),
        # In the bone between the nerve's trunk and the side of the core, halfway between the
        # bottom of the basal turn and the modiolus's floor.
        "modiolus": axial(
            0.5 * (float(np.interp(core_z, nerve_zs, nerve_radii[:, core_col])) + modiolus.radius_at(deg(BASAL_SECTION_DEG), core_z)),
            BASAL_SECTION_DEG,
            core_z,
        ),
        # In the bone, diagonally above and lateral to the canal.
        "otic-capsule": anchor(CAPSULE_SECTION_LABEL_DEG, *_in_the_wall(spiral, deg(CAPSULE_SECTION_LABEL_DEG), 60.0)),
        "organ-of-corti": organ_anchor(ORGAN_SECTION_DEG),
        "tectorial-membrane": tectorial_anchor(ORGAN_SECTION_DEG),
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
