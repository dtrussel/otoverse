# Research: organ of Corti and tectorial membrane

Date: 2026-12-19. Purpose: support adding the organ of Corti (one sculpted solid with the
tunnel of Corti) and the tectorial membrane to the Cochlea Explorer (#22). Conventions follow
[references.md](../references.md) and [cochlea-model.md](../cochlea-model.md). Parameter names
match the ones in `tools/assets/cochlea/params.py`.

## Summary

- **Access.** As in the earlier notes: PubMed search pages in MEDLINE format with `curl`
  (article pages sit behind a proof-of-work browser check, so single records were fetched as a
  search for `<PMID>[pmid]`), and open-access full texts through PMC's OAI-PMH service
  (`pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/`). E-utilities and `www.ncbi.nlm.nih.gov` were not
  reachable. Meenderink 2019 (newborn vs adult organ of Corti, human) and Raufer 2019 are not in
  the open-access subset: abstracts only.
- **The key source is Giese et al. 2024** (J Anat, full text read). One normal human cochlea
  removed at skull-base surgery (50-year-old man), a 1 µm mid-modiolar plastic section, five
  frequency regions. It gives, per region, the width of the pillar-cell base (the floor of the
  tunnel of Corti), the basilar membrane width, the share of the membrane under the pillars,
  the pillar lengths, the angle between the pillars and the slope of the reticular lamina.
  **One specimen.**
- **Jang et al. 2026** (Front Neurosci, full text read): width-to-height ratio of the human
  organ of Corti, one specimen per method, **2.1 at the base to 2.6 at the apex** (X-ray
  microscopy) and 2.4 to 2.9 (histology). No absolute sizes.
- **No human absolute height or width of the whole organ of Corti** was found in an abstract or
  full text we could open (Giese 2024 plots it in Fig. 3 only; Meenderink 2019's numbers are in
  a full text we could not open).
- **No human tectorial membrane width or thickness** was found. Its attachments are documented:
  medially to the spiral limbus through the interdental cells (Andrade 2016, mouse; Raufer 2019,
  human), laterally a "marginal net" to the reticular lamina at the Hensen's cells' border
  (Glueckert 2005, human). **Keep its dimensions `illustrative`.**

## Verification levels used here

As in [lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md): `bibliographic`,
`values-from-abstract`, `values-from-full-text` (read in the PMC OAI full text), `unverified`.

## Findings

### Organ of Corti and tunnel of Corti

Giese 2024, Table 3 and Table 4 and text, specimen 1 (human). Frequency regions as the authors
estimated them from synchrotron imaging of a matched cochlea.

| Region (Hz)                   | 8000–16 000 | 500–1000 | 250–500 | 125–250 | 20–125 |
| ----------------------------- | ----------- | -------- | ------- | ------- | ------ |
| Basilar membrane width (µm)   | 129.9       | 216.1    | 255.3   | 299     | 296.3  |
| Pillar cell width (µm)        | 38.9        | 77.1     | 95.1    | 104.0   | 110.6  |
| Pillar on the BM (%)          | 30          | 36       | 37      | 35      | 37     |
| Angle between the pillars (°) | 57.8        | 79.3     | 75.3    | 80.1    | 85.9   |
| Reticular lamina slope (°)    | 10.0        | 20.0     | 25.4    | 29.3    | 27.1   |
| Bridge width, vestibular (µm) | 36.2        | 74.5     | 193.2   | 160.4   | 228.0  |

| #   | Claim                                                                                                                                                                                                                                                                                                              | Source         | Verification          |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------- | --------------------- |
| O1  | The table above (human, one cochlea)                                                                                                                                                                                                                                                                               | Giese 2024     | values-from-full-text |
| O2  | Inner pillar rod length rises 43 → 62 µm (+44 %) and outer pillar length 46 → 99 µm (+115 %) from base to apex. The angle between the pillars rises from 57.8° to 85.9°. (The law of cosines on these lengths and angles gives a base of 43 and 113 µm, close to the measured pillar widths of 38.9 and 110.6 µm.) | Giese 2024     | values-from-full-text |
| O3  | The inner pillar's foot is anchored on the tympanic lip, where the basilar membrane attaches; its rod is near perpendicular to the lip's slope and parallel to the inner hair cell                                                                                                                                 | Giese 2024     | values-from-full-text |
| O4  | The reticular lamina's slope to the basilar membrane rises from 10° (8–16 kHz) to 27° (20–125 Hz); the height of the organ and of the pillars peaks at 125–250 Hz                                                                                                                                                  | Giese 2024     | values-from-full-text |
| O5  | At the base the organ of Corti, including the spiral limbus, is small and "rodent-like"                                                                                                                                                                                                                            | Giese 2024     | values-from-full-text |
| O6  | Width-to-height ratio of the human organ of Corti (width from the inner hair cells to the Hensen's cells): basal lower 2.1, basal upper 2.1, middle lower 2.4, middle upper 2.5, apex 2.6 (X-ray microscopy); histology 2.4, 2.4, 2.6, 2.9 (no apex)                                                               | Jang 2026      | values-from-full-text |
| O7  | The width grows faster than the height from base to apex; the height is "mechanically constrained by the cytoarchitecture of supporting cells"                                                                                                                                                                     | Jang 2026      | values-from-full-text |
| O8  | Hensen's and Claudius cells form the lateral part of the organ; a fourth, irregular row of outer hair cells occurs in humans                                                                                                                                                                                       | Glueckert 2005 | values-from-abstract  |
| O9  | Absolute height and width of the human organ of Corti, base to apex                                                                                                                                                                                                                                                | Not found      | **unverified**        |

### Tectorial membrane

| #   | Claim                                                                                                                                                                                        | Source         | Verification                     |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- | -------------------------------- |
| T1  | Acellular, mostly type II collagen and α- and β-tectorin; attached medially to the spiral limbus through a dense matrix bound to the interdental cells. **Mouse**                            | Andrade 2016   | values-from-full-text            |
| T2  | **Human**: the tectorial membrane–limbus attachment lies above the moving soft-tissue bridge at the base, not above fixed bone                                                               | Raufer 2019    | values-from-abstract             |
| T3  | **Human**: the distal (lateral) attachment to the reticular lamina is a "marginal net", extended through marginal pillars; stereocilia imprints reach the distal end of the marginal pillars | Glueckert 2005 | values-from-abstract             |
| T4  | **Human**: the TM and the inner hair cells' cuticular plates stay parallel along the cochlea, the cilia at a right angle to the TM                                                           | Giese 2024     | values-from-full-text            |
| T5  | **Human**: the TM has a gradient structure; its α-tectorin-positive amorphous layer may be replenished during life                                                                           | Hayashi 2015   | values-from-abstract (no number) |
| T6  | Radial width and thickness of the human TM, base to apex                                                                                                                                     | Not found      | **unverified**                   |

## How the model uses it

Giese's regions were placed at the model's own Greenwood positions (the frequency map the
tonotopy overlay uses, along the canal's centre line): 8–16 kHz at about 51°, 500–1000 Hz at
378°, 250–500 Hz at 491°, 125–250 Hz at 615°, 20–125 Hz at 820°. The values were then read off
at the generator's keyframe angles (0, 180, 360, 540, 720, 929°), holding the end values.

| Parameter                             | Value                                | Tag          | Note                                                                                                                                                                |
| ------------------------------------- | ------------------------------------ | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `pillar_share` (keyframes)            | 0.30 → 0.37                          | sourced      | Tunnel floor width over the basilar membrane width (O1). Applied to the model's own membrane width (Liu 2015, 0.13 → 0.42 mm), so the tunnel is 0.04 → 0.15 mm wide |
| `pillar_angle` (keyframes)            | 58° → 86°                            | sourced      | Angle between the pillars at the tunnel's apex (O1, O2)                                                                                                             |
| `pillar_ratio` (keyframes)            | 1.07 → 1.60                          | qualitative  | Outer over inner pillar length; only the end values are in the text (O2), interpolated in between                                                                   |
| `reticular_lamina_slope` (keyframes)  | 10° → 27°                            | sourced      | O1, O4                                                                                                                                                              |
| `organ_of_corti_aspect` (keyframes)   | 2.1 → 2.6                            | sourced      | Width over height (O6, X-ray microscopy, one specimen). Sets the height from the drawn width                                                                        |
| `organ_of_corti_width`                | inner hair cells to Hensen's cells   | illustrative | No absolute width found (O9). Drawn from 0.6 tunnel widths medial to the tympanic lip to 0.85 of the membrane width lateral to it, capped by the stria              |
| `tunnel_wall`                         | 0.15 of the tunnel's height          | illustrative | Pillar thickness around the tunnel; rendering                                                                                                                       |
| `tectorial_thickness`                 | 0.5 of the organ's height            | illustrative | No human value (T6); thinner at the limbus and at its lateral edge                                                                                                  |
| `subtectorial_gap`                    | 0.015 mm                             | illustrative | In life the outer hair cells' stereocilia are embedded in the TM. A gap keeps the two solids, and the endolymph between them, apart                                 |
| TM attachment and extent              | limbus lip → over the Hensen's cells | qualitative  | T1–T3                                                                                                                                                               |
| `geometry.status`, organ of Corti     | `research-informed`                  | —            | The tunnel's proportions and the overall aspect ratio come from human measurements; its absolute width is illustrative                                              |
| `geometry.status`, tectorial membrane | `illustrative`                       | —            | Only its attachments are sourced                                                                                                                                    |

## Suggested info-panel text

**Organ of Corti**

> The organ of Corti is the sensory epithelium of the cochlea. It sits on the basilar membrane
> and holds one row of inner hair cells, the true sensory receptors, and three (in humans
> sometimes four) rows of outer hair cells, which amplify the membrane's motion. Pillar cells
> frame a triangular fluid space, the tunnel of Corti. Towards the apex the human organ becomes
> wider and taller and its tunnel wider (Giese 2024).

**Tectorial membrane**

> The tectorial membrane is an acellular gel of collagen and tectorins. It is anchored to the
> spiral limbus and lies over the hair cells, whose stereocilia touch it. When the basilar
> membrane moves, the two shear against each other and the hair bundles bend.

## References (verified this time)

- Giese D, Li H, Liu W, Staxäng K, Hodik M, Ladak HM, Agrawal S, Schrott-Fischer A, Glueckert
  R, Rask-Andersen H. Microanatomy of the human tunnel of Corti structures and cochlear
  partition-tonotopic variations and transcellular signaling. J Anat 2024;245(2):271–288.
  doi:10.1111/joa.14045. PMID 38613211, PMC11259753. Full text (OAI).
- Jang SS, Malhotra C, McInturff S, Batts S, Stankovic KM. High resolution, contrast-enhanced
  X-ray microscopy of the ex vivo human cochlea: technical feasibility and biometric case
  analysis. Front Neurosci 2026;20:1838204. doi:10.3389/fnins.2026.1838204. PMID 42529727,
  PMC13417989. Full text (OAI).
- Glueckert R, Pfaller K, Kinnefors A, Rask-Andersen H, Schrott-Fischer A. Ultrastructure of the
  normal human organ of Corti. New anatomical findings in surgical specimens. Acta Otolaryngol
  2005;125(5):534–539. PMID 16092547. Abstract.
- Hayashi H, Schrott-Fischer A, Glueckert R, Liu W, Salvenmoser W, Santi P, Rask-Andersen H.
  Molecular organization and fine structure of the human tectorial membrane: is it replenished?
  Cell Tissue Res 2015;362(3):513–527. doi:10.1007/s00441-015-2225-5. PMID 26085343. Abstract.
- Already in the list: Andrade 2016, Raufer 2019, Liu 2015 (basilar membrane).

## Unverified

- Absolute height and width of the human organ of Corti (only plotted in Giese 2024, Fig. 3).
- Human tectorial membrane width and thickness, and how they change from base to apex.
- Giese 2024 and Jang 2026 each rest on one specimen per method.

## Update: full-text audit (2026-12-20)

Andrade 2016 (T1) was read as its NIH author manuscript (PMC4805521). Glueckert 2005 now links
its DOI (doi:10.1080/00016480510028537, from its Crossref record). Raufer 2019 remains
abstract-only. See [references.md](../references.md#full-text-not-read).
