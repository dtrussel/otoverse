"""Assembly: every structure's geometry, colours, labels and section, written to the GLB and
the manifest."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict
from pathlib import Path

import numpy as np
from glb import Mesh, write_glb

from .canal import (
    LIGAMENT_SAMPLES,
    STRIA_SAMPLES,
    _limbus,
    _stria_inset,
    band_midpoint,
    basilar_membrane_midline,
    bony_canal_outline,
    profile_basilar_crest,
    profile_basilar_membrane,
    profile_full,
    profile_limbus,
    profile_osl,
    profile_scala_tympani,
    profile_scala_vestibuli,
    profile_spiral_ligament,
    profile_stria,
    section,
    section_extent,
    hook_start,
    polyline_length,
    round_window,
)
from .capsule import Capsule, _ray_hits
from .core import NERVE_STEP_DEG, ganglion_geometry, ganglion_section, nerve_below, nerve_geometry, nerve_profile
from .meshing import Geometry, _merge, slab, sweep, sweep_from_hook
from .organ import (
    _top_at,
    duct_span,
    organ_geometry,
    organ_of_corti,
    profile_scala_media,
    profile_tectorial,
    tectorial_outline,
)
from .params import KEYFRAME_DEG, KEYFRAMES, PARAMETERS, p
from .spiral import Spiral

GENERATOR_VERSION = "0.15.2"

# Structures around the canal rather than in it, left out of the canal's derived metrics. The
# modiolus's base reaches below the basal turn, so the model height is the canal's own.
OUTSIDE_CANAL = ("otic-capsule", "spiral-ligament", "cochlear-nerve", "modiolus")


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
# (illustrative). Not exactly 0°, where the canal was once capped: 5° cuts through the round
# window's region, by the membrane's apical half.
SECTION_AZIMUTH_DEG = 5.0
# Where the section plane cuts the basal turn on its far side (the near side, at 5°, is by the
# round window).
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


def basilar_membrane_geometry(spiral: Spiral, t_part: float, **options) -> Geometry:
    """The basilar membrane, from the hook's tip to t_part. It carries the tonotopic map: its uv.x
    is the fraction of its own length."""
    span = (hook_start(spiral), t_part)
    return sweep_from_hook(spiral, profile_basilar_membrane, *span, uv_span=span, **options)


def build(out_glb: Path, out_manifest: Path) -> dict:
    theta_max = math.radians(p("angular_length"))
    spiral = Spiral.from_parameters()
    t_part = theta_max - math.radians(p("helicotrema_extent"))
    deg = math.radians
    capsule = Capsule(spiral, t_part)
    modiolus = capsule.modiolus
    duct = duct_span(spiral, t_part)
    # The partition and the scala vestibuli run on past the round window (0) into the hook.
    t_hook = hook_start(spiral)
    window = round_window(spiral)
    if not (t_hook + deg(p("hook_tip_taper")) <= min(window.angles)):
        raise ValueError("the hook's taper reaches the scala tympani")

    geometries: dict[str, Geometry] = {
        # It ends at the round window: swept from the window's oblique plane. The regular rings
        # start 1 deg past the plane's last crossing, so every point of the oblique start has a
        # step of its own (a point starting at t0 itself would give zero-length edges).
        "scala-tympani": sweep(
            spiral, profile_scala_tympani, max(window.angles) + deg(1.0), t_part, start_angles=window.angles
        ),
        "scala-vestibuli": sweep_from_hook(spiral, profile_scala_vestibuli, t_hook, t_part),
        "scala-media": sweep_from_hook(spiral, profile_scala_media, *duct),
        "basilar-membrane": basilar_membrane_geometry(spiral, t_part),
        "osseous-spiral-lamina": sweep_from_hook(spiral, profile_osl, t_hook, t_part),
        "helicotrema": sweep(spiral, profile_full, t_part, theta_max),
        # Over the scala tympani's cut, a contact gap outside it.
        "round-window": slab(window.membrane(), window.normal, window.gap, window.thickness),
        "modiolus": modiolus.housing(),
        "otic-capsule": capsule.geometry(),
        # The ligament on the lateral wall and its basilar crest, which holds the membrane.
        "spiral-ligament": _merge(
            [
                sweep_from_hook(spiral, profile_spiral_ligament, t_hook, theta_max),
                sweep_from_hook(spiral, profile_basilar_crest, t_hook, t_part - deg(p("basilar_crest_end_trim"))),
            ]
        ),
        "stria-vascularis": sweep_from_hook(spiral, profile_stria, *duct),
        "spiral-limbus": sweep_from_hook(spiral, profile_limbus, t_hook, t_part),
        "spiral-ganglion": ganglion_geometry(spiral),
        "cochlear-nerve": _merge([nerve_geometry(modiolus), nerve_below(capsule.z_bot)]),
        # In the scala media, over the same stretch of the spiral; its uv.x is the membrane's.
        "organ-of-corti": organ_geometry(spiral, t_part),
        "tectorial-membrane": sweep_from_hook(spiral, profile_tectorial, *duct),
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
            return anchor(t_deg, sec.bm_centre, 0.0)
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
        # The middle of the membrane, at 0 deg.
        "round-window": [float(x) for x in snap(ocf_to_gltf(window.drawn_centre)[0], 4)],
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
        "spiral-ligament": ligament_anchor(365.0, LIGAMENT_SAMPLES // 4),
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
        # In the bone, diagonally above and lateral to the canal, clear of the helicotrema's and
        # the scala media's labels.
        "otic-capsule": anchor(CAPSULE_SECTION_LABEL_DEG, *_in_the_wall(spiral, deg(CAPSULE_SECTION_LABEL_DEG), 40.0)),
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
    bm_mid = basilar_membrane_midline(spiral, np.linspace(t_hook, t_part, 4000))
    hook_mid = basilar_membrane_midline(spiral, np.linspace(t_hook, 0.0, 200))
    # The bone and the ligament lining it are not part of the canal: they would inflate its height.
    all_points = snap(np.vstack([g.positions for name, g in geometries.items() if name not in OUTSIDE_CANAL]), 4)
    derived = {
        "spiralCoefficientC_mm": round(spiral.c, 4),
        "spiralDecayB_perRad": round(spiral.b, 5),
        "spiralLimitRadius_mm": round(spiral.limit, 4),
        "turns": round(p("angular_length") / 360.0, 3),
        "basalTurnDiameterModel_mm": round(float(spiral.lateral_radius(0.0) + spiral.lateral_radius(math.pi)), 3),
        "apexLateralRadius_mm": round(float(spiral.lateral_radius(theta_max)), 3),
        "lateralWallLengthToHelicotrema_mm": round(polyline_length(lateral), 2),
        # The whole membrane, hook included: the tonotopic map spans it (Agrawal et al. 2026).
        "basilarMembraneLength_mm": round(polyline_length(bm_mid), 2),
        "hookBasilarMembraneLength_mm": round(polyline_length(hook_mid), 2),
        "hookAngularExtent_deg": round(math.degrees(-t_hook), 1),
        # The drawn membrane's axes: fitted to the model's scala tympani at 0 deg, with the
        # measured proportions (round_window_aspect). Not a measured size.
        "roundWindowLongAxisFittedToModel_mm": round(2 * window.half_long, 2),
        "roundWindowShortAxisFittedToModel_mm": round(2 * window.half_short, 2),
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
            "angularZero": "+X = centre of the round window; the basal hook lies at negative angles",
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
        # The membrane's centre and its normal out of the scala tympani (towards the middle ear),
        # for the camera view that faces it.
        "roundWindow": {
            "centre": anchors["round-window"],
            "normal": [float(x) for x in snap(ocf_to_gltf(window.normal)[0], 6)],
        },
        "structures": structures,
    }
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
