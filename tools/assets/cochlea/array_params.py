"""Parameters of the electrode arrays, tagged like the cochlea's (params.py), but in tables of their
own, one per array: each goes into its array's manifest, and the cochlea's stays as it is."""

from __future__ import annotations

from dataclasses import dataclass

from .params import Param


@dataclass(frozen=True)
class Series:
    """A parameter with one value per contact, or per place along the array: an angle in
    ``angles_deg``, or a distance from its tip in ``from_tip_mm``."""

    values: tuple[float, ...]
    unit: str
    status: str  # as Param.status
    note: str
    angles_deg: tuple[float, ...] | None = None
    from_tip_mm: tuple[float, ...] | None = None


ArrayParameters = dict[str, Param | Series]

LATERAL_WALL_ARRAY: ArrayParameters = {
    "contact_angles": Series(
        (558.0, 478.0, 409.0, 355.0, 308.0, 261.0, 208.0, 160.0, 118.0, 81.0, 49.0, 21.0),
        "deg",
        "sourced",
        "Angular insertion depth of each contact, from the most apical one: means over 48 ears with a "
        "28 mm lateral-wall array, on CT (Canfarotta et al. 2020, Table 3). Means over cochleae of "
        "different sizes, so no single ear has them all. Their 0 deg is the round window marked on "
        "each patient's images, close to but not identical with the model's window centre.",
    ),
    "lateral_wall_distance": Series(
        (0.69, 0.34),
        "mm",
        "sourced",
        "Radial distance from the lateral wall to the array: mean 0.69 mm at 90 deg, falling to 0.34 "
        "mm at 360 deg, on flat-panel CT of a lateral-wall array (Sola et al. 2026, abstract). Read "
        "as from the wall at its widest to the array's centre line: the abstract names the array's "
        "centres as landmarks, but not the height at which the wall was taken. Illustrative: the "
        "smooth course between the two angles, and its start at the round window's centre.",
        (90.0, 360.0),
    ),
    "lateral_wall_distance_deepest": Param(
        0.46,
        "mm",
        "illustrative",
        "The same distance at the deepest contact, reached smoothly from 360 deg. None was published there; "
        "chosen so that the array, at its published size, clears the model's scala tympani.",
    ),
    "height_share": Param(
        0.54,
        "ratio",
        "illustrative",
        "Height of the array's centre line in the scala tympani from 360 deg on, as a share of the "
        "room between its floor (0) and the cochlear partition (1) at that place; from the round "
        "window's centre the share changes evenly up to there. No measured height found; chosen so the array "
        "clears floor, wall and partition alike.",
    ),
    "array_length": Param(
        28.0,
        "mm",
        "sourced",
        "Length of the array from its tip to where its thicker lead begins (Dhanasingh 2021, Figs. 3 and 4). The "
        "part that does not fit between the deepest contact and the round window is drawn outside it; "
        "the lead behind it is left out.",
    ),
    "section_width": Series(
        (0.49, 0.56, 0.60, 0.66, 0.74, 0.80),
        "mm",
        "sourced",
        "Width of the array's cross-section, across the way its contacts face, along a 28 mm lateral-wall "
        "array (Dhanasingh 2021, Fig. 4B). The places along the array are read off the drawing. "
        "Even between them, and as at the last place beyond.",
        from_tip_mm=(1.2, 7.5, 11.7, 16.1, 22.2, 28.0),
    ),
    "section_height": Series(
        (0.36, 0.41, 0.54, 0.69, 0.76, 0.80),
        "mm",
        "sourced",
        "Height of the same cross-sections, the way the contacts face (Dhanasingh 2021, Fig. 4B). "
        "Illustrative: their outline, a circle at the base that flattens towards the tip on the side "
        "without contacts, drawn after the figure.",
        from_tip_mm=(1.2, 7.5, 11.7, 16.1, 22.2, 28.0),
    ),
    "tip_length": Param(
        1.2,
        "mm",
        "qualitative",
        "Length of the array beyond the middle of its most apical contact, read off a drawing to "
        "scale (Dhanasingh 2021, Fig. 4B).",
    ),
    "single_contacts": Param(
        5,
        "count",
        "sourced",
        "The five most apical contacts are single plates on one side of the array; each of the others is "
        "a pair, one plate on either side (Dhanasingh 2021, text and Figs. 1, 3 and 4B).",
    ),
    "contact_orientation": Series(
        (28.0, 59.0),
        "deg",
        "sourced",
        "The way the contacts face, in the plane of the section: 0 deg to the modiolus, 90 deg to "
        "the cochlear partition. Means of 28 deg (SD 11) for the apical and 59 deg (SD 18) for the basal contacts, on "
        "flat-panel CT (Sola et al. 2026, abstract). Illustrative: that they hold for the most apical "
        "and the most basal contact, and turn evenly between them. Of a pair, one plate faces this way "
        "and the other the opposite one.",
        angles_deg=(558.0, 21.0),
    ),
    "contact_length": Param(
        0.55,
        "mm",
        "qualitative",
        "Length of an oval plate along the array. With its width it gives 0.14 mm2, the effective surface of "
        "an electrode of this maker's arrays (0.13-0.14 mm2, Sanderson et al. 2018). The oval is drawn after "
        "Dhanasingh 2021, Fig. 3.",
    ),
    "contact_width": Param(
        0.32,
        "mm",
        "qualitative",
        "Width of an oval plate, straight across: see its length.",
    ),
    "contact_height": Param(
        0.02,
        "mm",
        "illustrative",
        "Thickness of a contact's plate, drawn a contact gap (0.005 mm) outside the array's surface. Real plates "
        "are set into the silicone, with an opening over them.",
    ),
    "wire_diameter": Param(
        0.036,
        "mm",
        "illustrative",
        "Diameter of the wires in the silicone, one to each contact: drawn thicker than real ones, to be "
        "seen. With another array they measure 0.025 mm (Rau et al. 2015).",
    ),
    "wire_wave": Param(
        1.0,
        "mm",
        "illustrative",
        "Length of the waves in the wires. That they are wavy is sourced (Dhanasingh 2021, Fig. 3); the "
        "length, the swing and the place of each wire in the silicone are not.",
    ),
}

PERIMODIOLAR_ARRAY: ArrayParameters = {
    "deepest_contact_angle": Param(
        381.0,
        "deg",
        "sourced",
        "Angular insertion depth of the most apical contact: mean of 44 ears (SD 51, range 267-494) "
        "with a precurved array, on X-ray (Landsberger et al. 2015, Table 1). Other studies of the "
        "same array in that table: means of 348-469 deg. Their 0 deg is where a line through the "
        "superior semicircular canal and the vestibule crosses the lead, close to but not identical "
        "with the model's window centre.",
    ),
    "contact_count": Param(
        22,
        "count",
        "sourced",
        "Number of contacts of the array the deepest contact's angle was measured with (Rau et al. 2015).",
    ),
    "most_basal_contact_angle": Param(
        20.0,
        "deg",
        "illustrative",
        "Angle of the most basal contact: a round value just inside the round window, near the mean of "
        "22.9 deg (SD 14.4, range 3-49) of a slimmer array of 22 contacts (Walia et "
        "al. 2024). The other 20 contacts are spaced evenly along the array between the two end ones, "
        "so their angles are illustrative too.",
    ),
    "modiolar_wall_distance": Param(
        0.46,
        "mm",
        "illustrative",
        "Radial distance from the scala tympani's modiolar wall, at its widest, to the array's "
        "centre line, once the array has reached it. Chosen so the contacts lie on average as far "
        "from the closest point of the modiolus as published for precurved arrays, 0.47 mm (Davis et "
        "al. 2016), as an array of the published size allows in the model: 0.50 mm. That is one mean "
        "over all contacts; no course along the array was found.",
    ),
    "modiolar_wall_reached": Param(
        150.0,
        "deg",
        "illustrative",
        "Angle from which the array keeps that distance; up to there it crosses smoothly from the round "
        "window's centre to the modiolar side. No verifiable value found.",
    ),
    "height_share": Param(
        0.54,
        "ratio",
        "illustrative",
        "Height of the array's centre line in the scala tympani from 360 deg on, as a share of the "
        "room between its floor (0) and the osseous spiral lamina (1) at that place; from the round "
        "window's centre the share changes evenly up to there. No measured height found; chosen so "
        "the array clears floor, modiolar wall and lamina alike.",
    ),
    "diameter_at_window": Param(
        0.8,
        "mm",
        "sourced",
        "Diameter of the array at its base, drawn at the round window and along the lead (Rau et al. 2015: from 0.8 mm "
        "down to 0.5 mm at the tip).",
    ),
    "diameter_at_tip": Param(
        0.5,
        "mm",
        "sourced",
        "Diameter of the array just before its tip (Rau et al. 2015). In between it is drawn to taper evenly along its "
        "length, and the tip round.",
    ),
    "tip_length": Param(
        0.6,
        "mm",
        "illustrative",
        "Length of the array beyond the middle of its most apical contact. No verifiable value found.",
    ),
    "contact_length": Param(
        0.3,
        "mm",
        "illustrative",
        "Length of a contact along the array. No verifiable value found; chosen to be seen and picked, "
        "with a clear gap between neighbours.",
    ),
    "contact_span": Param(
        180.0,
        "deg",
        "sourced",
        "The contacts are half bands (Rau et al. 2015): each goes half-way round the array.",
    ),
    "contact_orientation": Param(
        0.0,
        "deg",
        "illustrative",
        "The way the middle of each half band faces, in the plane of the section: 0 deg to the modiolus, "
        "as these arrays are meant to lie. No measured direction found.",
    ),
    "contact_height": LATERAL_WALL_ARRAY["contact_height"],
    "wire_diameter": Param(
        0.036,
        "mm",
        "illustrative",
        "Diameter of the wires in the silicone, one to each contact: drawn thicker than the real 0.025 mm "
        "(Rau et al. 2015), to be seen. Their place in the silicone is illustrative too.",
    ),
    "lead_length": Param(
        1.5,
        "mm",
        "illustrative",
        "Length of the lead drawn outside the round window's centre, straight on from the array's "
        "course there. Its real course through the middle ear is not modelled.",
    ),
}
