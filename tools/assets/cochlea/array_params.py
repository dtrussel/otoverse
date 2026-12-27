"""Parameters of the electrode arrays, tagged like the cochlea's (params.py), but in tables of their
own, one per array: each goes into its array's manifest, and the cochlea's stays as it is."""

from __future__ import annotations

from dataclasses import dataclass

from .params import Param


@dataclass(frozen=True)
class Series:
    """A parameter with one value per contact, or per angle in ``angles_deg``."""

    values: tuple[float, ...]
    unit: str
    status: str  # as Param.status
    note: str
    angles_deg: tuple[float, ...] | None = None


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
        "smooth course between the two angles, its start at the round window's centre, and the "
        "distance beyond 360 deg, held at 0.34 mm.",
        (90.0, 360.0),
    ),
    "height_share": Param(
        0.6,
        "ratio",
        "illustrative",
        "Height of the array's centre line in the scala tympani from 360 deg on, as a share of the "
        "room between its floor (0) and the cochlear partition (1) at that place; from the round "
        "window's centre the share changes evenly up to there. No measured height found; chosen so the array "
        "clears floor, wall and partition alike.",
    ),
    "diameter_at_window": Param(
        0.7,
        "mm",
        "illustrative",
        "Diameter of the array at the round window, and of its lead. No verifiable value found; "
        "chosen to pass through the model's round window.",
    ),
    "diameter_at_tip": Param(
        0.3,
        "mm",
        "illustrative",
        "Diameter of the array just before its rounded tip; in between it tapers evenly along its "
        "length. No verifiable value found; chosen to clear the model's narrow scala tympani at the "
        "deepest contact. Below the 0.4 mm that fits even the smallest of 35 human "
        "scalae tympani up to 720 deg (Micuda et al. 2024, abstract).",
    ),
    "tip_length": Param(
        0.8,
        "mm",
        "illustrative",
        "Length of the array beyond the middle of its most apical contact. No verifiable value found.",
    ),
    "contact_length": Param(
        0.5,
        "mm",
        "illustrative",
        "Length of a contact along the array. No verifiable value found; chosen to be seen and picked.",
    ),
    "contact_height": Param(
        0.02,
        "mm",
        "illustrative",
        "Thickness of a contact, drawn as a band round the array, a contact gap (0.005 mm) outside its "
        "surface. A real contact does not go all the way round: the band is seen from every side.",
    ),
    "lead_length": Param(
        1.5,
        "mm",
        "illustrative",
        "Length of the lead drawn outside the round window's centre, straight on from the array's "
        "course there. Its real course through the middle ear is not modelled.",
    ),
}

# A composite of two devices: no single product has both the count and the depth.
PERIMODIOLAR_ARRAY: ArrayParameters = {
    "deepest_contact_angle": Param(
        381.0,
        "deg",
        "sourced",
        "Angular insertion depth of the most apical contact: mean of 44 ears (SD 51, range 267-494) "
        "with a precurved array, on X-ray (Landsberger et al. 2015, Table 1). Other studies of the "
        "same array in that table: means of 348-469 deg. Their 0 deg is where a line through the "
        "superior semicircular canal and the vestibule crosses the lead, close to but not identical "
        "with the model's window centre. Not the device the number of contacts is from.",
    ),
    "contact_count": Param(
        22,
        "count",
        "sourced",
        "Number of contacts of a slim perimodiolar array (Walia et al. 2024). Not the "
        "device the deepest contact's angle was measured with: the array is a composite.",
    ),
    "most_basal_contact_angle": Param(
        20.0,
        "deg",
        "illustrative",
        "Angle of the most basal contact: a round value just inside the round window, near the mean of "
        "22.9 deg (SD 14.4, range 3-49) of the slim array the number of contacts is from (Walia et "
        "al. 2024). The other 20 contacts are spaced evenly along the array between the two end ones, "
        "so their angles are illustrative too.",
    ),
    "modiolar_wall_distance": Param(
        0.46,
        "mm",
        "illustrative",
        "Radial distance from the scala tympani's modiolar wall, at its widest, to the array's "
        "centre line, once the array has reached it. Chosen so the contacts lie on average as far "
        "from the closest point of the modiolus as published for precurved arrays: 0.47 mm (Davis et "
        "al. 2016). That is one mean over all contacts; no course along the array was found.",
    ),
    "modiolar_wall_reached": Param(
        90.0,
        "deg",
        "illustrative",
        "Angle from which the array keeps that distance; up to there it crosses smoothly from the round "
        "window's centre to the modiolar side. No verifiable value found.",
    ),
    "height_share": Param(
        0.5,
        "ratio",
        "illustrative",
        "Height of the array's centre line in the scala tympani from 360 deg on, as a share of the "
        "room between its floor (0) and the osseous spiral lamina (1) at that place; from the round "
        "window's centre the share changes evenly up to there. No measured height found; chosen so "
        "the array clears floor, modiolar wall and lamina alike.",
    ),
    "diameter_at_window": Param(
        0.6,
        "mm",
        "illustrative",
        "Diameter of the array at the round window, and of its lead. No verifiable value found; "
        "chosen to pass through the model's round window and to clear the modiolar wall.",
    ),
    "diameter_at_tip": Param(
        0.4,
        "mm",
        "illustrative",
        "Diameter of the array just before its rounded tip; in between it tapers evenly along its "
        "length. No verifiable value found. A 0.4 mm array fits even the smallest of 35 human "
        "scalae tympani up to 720 deg (Micuda et al. 2024, abstract).",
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
    "contact_height": LATERAL_WALL_ARRAY["contact_height"],
    "lead_length": LATERAL_WALL_ARRAY["lead_length"],
}
