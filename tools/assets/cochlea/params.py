"""Generator parameters, and the quantities that vary along the spiral (keyframes): every value
tagged ``sourced``, ``qualitative`` or ``illustrative``. What each tag means is defined in one
place, docs/science/cochlea-model.md (Parameters). Do not present illustrative values as anatomy."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Param:
    value: float
    unit: str
    status: str  # "sourced" | "qualitative" | "illustrative" (see the module docstring)
    note: str


PARAMETERS: dict[str, Param] = {
    "lateral_wall_spiral_scale": Param(
        4.242,
        "mm",
        "qualitative",
        "Scale c of the lateral wall's spiral R = limit + c exp(-b t), t in radians from the round "
        "window (0 deg), where R = 5.24 mm. Fitted by us, not a published value: with "
        "lateral_wall_spiral_decay, and given lateral_wall_spiral_limit, it is the least-squares fit "
        "to the mean lengths of the lateral wall from 0 deg to 180, 360, 540 and 720 deg in 100 human "
        "bones (13.76, 22.80, 29.43, 35.08 mm; Agrawal et al. 2026, Table 2), measured along the "
        "model's own lateral wall, its rise included; rms misfit 0.16 mm, every length within 0.3 SD. "
        "That agreement is by construction, not a check of the model.",
    ),
    "lateral_wall_spiral_decay": Param(
        0.1698,
        "1/rad",
        "qualitative",
        "Decay b of the lateral wall's spiral towards its limit: fitted by us, not a published "
        "value, in the same least-squares fit as lateral_wall_spiral_scale.",
    ),
    "lateral_wall_spiral_limit": Param(
        1.0,
        "mm",
        "illustrative",
        "Radius the lateral wall's spiral tends to as it winds on, so the apical turn tightens less "
        "than in a logarithmic spiral (limit 0), as the measured lengths ask (Agrawal et al. 2026, "
        "Table 2). Chosen by us, not measured: large enough for the basilar membrane's relative "
        "positions and the canal's width at 720 deg to lie in their published ranges, small enough "
        "for the turns to keep bone between them within the measured cochlear height. Left free, the "
        "fit of the lengths would put it at 1.43 mm, where the model's turns collide. Beyond 720 deg "
        "no length pins the radius (1.27 mm at the apex). The per-angle radii are published only as a "
        "plot (Agrawal et al. 2026, Fig. 12a), which was not read.",
    ),
    "angular_length": Param(
        929.0,
        "deg",
        "sourced",
        "Mean number of turns 2.6 (929 deg; range 774-1037 deg), corrosion casts. "
        "Erixon et al. 2009.",
    ),
    "centerline_rise": Param(
        3.43,
        "mm",
        "illustrative",
        "Axial rise of the canal centre from base to apex: enough for the turns, as tightly wound "
        "as the measured lateral wall makes them, to keep bone between them. With the scalae's "
        "heights it makes the canal about 4.6 mm tall (modelHeight_mm), within the bony height of 100 human cochleae (4.12 +/- 0.26 mm, "
        "range 3.52-4.62; Agrawal et al. 2026).",
    ),
    "rise_exponent": Param(
        1.155,
        "-",
        "illustrative",
        "A little above 1, the basal turn is flatter and the later turns rise faster. Chosen, with "
        "centerline_rise, between two limits: larger values leave the basal turn too low for the "
        "modiolus to carry its lamina under the second turn, smaller ones leave no bone between the "
        "middle turn and the apical turn above it. No measured rise per angle was used.",
    ),
    "hook_length": Param(
        2.38,
        "mm",
        "sourced",
        "Length of the basilar membrane basal to 0 deg (the hook region), along its middle: 2.38 mm "
        "(SD 0.20, range 1.86-2.92), synchrotron imaging of 100 human cochleae, Agrawal et al. "
        "2026. The partition is extended this far below 0 deg; the hook's angular extent follows "
        "from it and the hook's shape (hook_opening). The hook stays level with the basal end: no "
        "measurement of its rise or tilt out of the basal turn's plane was found.",
    ),
    "hook_opening": Param(
        0.15,
        "ratio",
        "illustrative",
        "How much the hook opens out instead of continuing the lateral wall's spiral: 30 deg below "
        "0 deg its lateral wall lies this fraction further from the axis than the spiral's "
        "(growing with the square of the angle, so the curve joins the spiral smoothly). No human "
        "radius of curvature of the hook was found; the base is where the cochlea departs most "
        "from a logarithmic spiral (Pietsch et al. 2017).",
    ),
    "hook_tip_taper": Param(
        10.0,
        "deg",
        "illustrative",
        "Over how much of the hook, from its tip, the canal and everything in it close together: "
        "each cross-section shrinks towards the middle of the basilar membrane, as a quarter sine "
        "from full size to hook_tip_size. A drawing choice in place of a flat end; the shape is "
        "not measured. In life the scala vestibuli opens into the vestibule here, which is not "
        "modelled. Short enough to end before the round window's plane reaches the partition.",
    ),
    "hook_tip_size": Param(
        0.1,
        "ratio",
        "illustrative",
        "Size of the cross-section left at the hook's very tip, as a fraction of its full size: a "
        "small blunt end, so the thin structures keep a face of their own there (hook_tip_taper).",
    ),
    "round_window_aspect": Param(
        2.20 / 1.64,
        "ratio",
        "sourced",
        "Proportions of the round window membrane: its long axis over its short axis, the ratio of "
        "the means in 100 human cochleae, Agrawal et al. 2026 (long axis, the longest edge-to-edge "
        "dimension, 2.20 mm, SD 0.21, range 1.68-2.64; short axis, the longest dimension "
        "perpendicular to it, 1.64 mm, SD 0.18, range 1.20-2.01). Only the ratio is drawn: the "
        "ellipse is as large as fits in the model's scala tympani at 0 deg, smaller than the mean "
        "diameters (its fitted size is a derived value in the manifest, not a measurement).",
    ),
    "round_window_tilt": Param(
        28.2,
        "deg",
        "sourced",
        "Angle between the round window membrane's plane and the scala tympani's centre line at the "
        "window's centre: 28.2 deg (SD 10.9) on 3D CT of 28 human ears, Anschuetz et al. 2019 "
        "(25.9 +/- 5.6 deg endoscopically). The membrane is an oblique window in the scala's wall, "
        "not a cross-section of it. Which way it tilts was not found in text (a figure only): here "
        "it faces down and towards the hook, its long axis along the canal (illustrative). Its "
        "centre lies at 0 deg by definition (Verbist et al. 2010).",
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
        0.4,
        "ratio",
        "illustrative",
        "Least share of the canal width left to the osseous spiral lamina where the canal is narrow "
        "near the apex: the basilar membrane, the bridge and the basilar crest give way to it "
        "there, so the limbus keeps room for the tectorial membrane's attachment.",
    ),
    "bridge_min_share": Param(
        0.25,
        "ratio",
        "illustrative",
        "Least width of the bridge (from the spiral limbus's lip to the basilar membrane), as a "
        "share of the basilar membrane's width, where the canal is too narrow near the apex for "
        "the bridge, the membrane and the basilar crest at their full widths: the bridge narrows "
        "to this first, then the crest gives way. A drawing choice.",
    ),
    "basilar_crest_end_trim": Param(
        0.5,
        "deg",
        "illustrative",
        "How far short of the cochlear partition's apical end the spiral ligament's basilar crest "
        "ends, so it stays clear of the helicotrema's start. A drawing choice.",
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
    "spiral_ligament_extent_hook": Param(
        1.0,
        "deg",
        "illustrative",
        "As spiral_ligament_extent_below, basal to the round window, where the hook has no scala "
        "tympani to line: the ligament stops at the partition (a token extent, so its outline "
        "keeps its points). Near the window it ends where the scala tympani's lateral wall meets "
        "the window's plane. A drawing choice; no measured value.",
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
        0.155,
        "mm",
        "illustrative",
        "The modiolus ends where the turns leave it less than this radius on some side: its top, "
        "under the apical turn. Chosen so the core still carries the lamina to about 850 deg, near "
        "the partition's end.",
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
        -30.0,
        "deg",
        "illustrative",
        "Angle of the flat face that ends the capsule just beyond the canal's basal end, the "
        "hook's tip (about -25 deg). The round window niche and the vestibule, which continue from "
        "here, are not modelled.",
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
        "How far past the hook's tip the scala media and what it holds (stria, organ of Corti, "
        "tectorial membrane) begin: just past the canal's basal end cap, so their own end caps stay "
        "inside the canal. The basilar membrane, and with it the organ of Corti, runs on into the "
        "hook (Agrawal et al. 2026).",
    ),
    "duct_end_trim": Param(
        4.0,
        "deg",
        "illustrative",
        "How far short of the end of the partition the scala media and what it holds end: the "
        "duct ends blindly before the helicotrema.",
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
        0.3,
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
    status: str  # "sourced" | "qualitative" | "illustrative" (see the module docstring)
    note: str


# Angles from the round window of the keyframes below: those of the per-angle measurements of
# Agrawal et al. 2026, the basal end and the apex (the angular length).
KEYFRAME_DEG = (0.0, 180.0, 360.0, 540.0, 720.0, 929.0)

KEYFRAMES: dict[str, Keyframes] = {
    "scala_tympani_area": Keyframes(
        (1.25, 1.35, 1.01, 0.73, 0.68, 0.12),
        "mm2",
        "sourced",
        "Sectional area of the scala tympani. 180-720 deg: means of 100 human bones (SD 0.13-0.23 "
        "mm2), Agrawal et al. 2026. 0 deg and apex are illustrative: the area peaks at 2.3 mm2 "
        "within the first 20 deg (Avci et al. 2014), at the round window; at 0 deg it is as large "
        "as the measured cochlear height leaves room for (the canal's lowest point lies there). "
        "At the apex it is kept small, as the narrow apical turn must fit above the middle one "
        "with bone between them and within the measured cochlear height.",
    ),
    "scala_vestibuli_media_area": Keyframes(
        (1.2, 1.19, 1.24, 1.07, 0.88, 0.12),
        "mm2",
        "sourced",
        "Sectional area of the scala vestibuli and scala media together (above the partition). "
        "180-720 deg: means of 100 human bones (SD 0.17-0.25 mm2), Agrawal et al. 2026. 0 deg and "
        "apex are illustrative (no data below 180 deg or beyond 720 deg): the apex value is kept "
        "small for the same reason as the scala tympani's.",
    ),
    "canal_width": Keyframes(
        (1.75, 1.7, 1.6, 1.45, 1.58, 1.2),
        "mm",
        "qualitative",
        "Radial width of the canal: the larger of the two scalae's long-axis widths at each angle "
        "(Agrawal et al. 2026, Table 7: 1.69, 1.58, 1.44 and 1.58 mm at 180-720 deg), rounded to "
        "1.7, 1.6 and 1.45 mm at 180-540 deg and 1.58 mm as measured at 720 deg; 0 deg and the "
        "apex are illustrative. Qualitative, not sourced: a scala's long-axis width is not the "
        "canal's radial width, so reading it as one is our interpretation. Near the apex the "
        "spiral's narrowing room caps it: the canal is at most 80 % of the lateral-wall radius "
        "wide, leaving room for the modiolus. The cap binds from about 560 deg on and overrides "
        "the keyframes there: at 720 deg the model's canal is 1.20 mm wide, not 1.58 mm.",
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
        (1.0, 1.0, 2.2, 2.5, 1.2, 1.0),
        "ratio",
        "illustrative",
        "Height of the dome of the scala vestibuli 0.2 mm from the lateral wall over that 0.2 mm "
        "from the modiolar wall. No human value found. Above 1 from the second turn on, so the "
        "dome is lowest beside the modiolus, under the shallow lateral edge of the scala tympani "
        "of the turn above: the turns nest without colliding. Falls back to 1 towards the apex, as "
        "no turn lies above from about 570 deg on. The scalae's long axes are tilted in real sections (Agrawal et al. 2026, "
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
    "lateral_wall_to_basilar_membrane": Keyframes(
        (0.63, 0.63, 0.48, 0.51, 0.44, 0.44),
        "mm",
        "sourced",
        "Distance from the canal's lateral wall to the middle of the basilar membrane. 180-720 deg: "
        "means of 100 human bones (SD 0.07-0.10 mm, range 0.20-0.92), Agrawal et al. 2026, Table 5. "
        "0 deg and apex are illustrative, held from their neighbours (no data). Which surface "
        "Agrawal's lateral wall follows (bone or the spiral ligament's face) is not stated; here it "
        "is the canal's lateral wall, and the spiral ligament's basilar crest spans the gap from "
        "the membrane to it. Near the apex the lamina keeps lamina_min_share of the canal, which "
        "can bring the membrane closer to the wall.",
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
    # keyframes, holding the end values. Those angles date from an earlier spiral, without a hook. On
    # the present one, along the membrane's middle, the last four regions lie 5-32 deg further
    # apically (383, 512, 647, 834 deg) and the first 28 deg further basally (23 deg). Read there, no
    # keyframe would change by more than 0.006 (share), 1.2 deg (pillar angle) or 1.0 deg (slope),
    # less than the smallest step between neighbouring regions (0.016, 4.0 and 2.2 deg), so they were
    # not read again. The calculation is in docs/science/cochlea-model.md, Known simplifications.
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
