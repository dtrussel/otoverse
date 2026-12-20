# Research: spiral ganglion (Rosenthal's canal) and cochlear nerve

Date: 2026-12-19. Purpose: support adding the spiral ganglion, in Rosenthal's canal, and the
cochlear nerve, running down the modiolus to the internal auditory canal, to
`tools/assets/generate_cochlea.py`. Conventions follow [references.md](../references.md),
[cochlea-model.md](../cochlea-model.md) and [lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md).
Angles are measured from the round window (0°) about the modiolar axis, as in Verbist et al. 2010,
unless a row says otherwise.

## Summary

- **Access.** Same routes as the lateral-wall note: PubMed in MEDLINE format with `curl` (paced
  for its reCAPTCHA), full texts only through PMC's OAI-PMH service for open-access articles, and
  Crossref for two DOI checks. Stakhovskaya 2007, Sridhar 2006 and Makary 2011 are in PMC but
  not in the open-access subset, so only their abstracts were read. All data below are **human**
  unless marked otherwise.
- **Angular extent of the spiral ganglion: about 1.75–2 turns, well short of the organ of Corti.**
  - In 10 cochleae imaged by synchrotron, the mean was **720° (range 662–799°)**, against 925°
    (868–1073°) for the basilar membrane. The ganglion was **14.6 mm (14–15.1 mm)** long, against
    34.6 mm for the basilar membrane (Li et al. 2021, full text).
  - 3D reconstructions from histology of 15 implanted ears: **695° (684–704°)** (Danielian et al.
    2020, full text). Eight male cochleae: the centre line of Rosenthal's canal spanned
    **1¾–2 turns** and was **15.98 ± 1.33 mm** long (Kawano et al. 1996, abstract).
  - An outlier: micro-CT gave **565 ± 29° (510–615°)** for the end of Rosenthal's canal (Avci et al.
    2014, full text; the abstract says 560–650°). Danielian 2020 put this down to micro-CT's
    limited resolution.
  - The "1.75 turns" figure is supported (Kawano 1996: 1¾–2 turns). We could not read
    Stakhovskaya 2007's own numbers. Two later papers cite it as **630–720°**, with 0° set 1 mm
    from the basal end of the organ of Corti (Danielian 2020) or as 720° (Li 2021).
- **Shape: a canal for the first ≈450°, then a shared central space.** In one cochlea, Rosenthal's
  canal was a distinct bony canal for the first ≈450°. Beyond that, the ganglion cells lie in a
  common "central modiolus" space, which formed a tight spiral to 720°. That space measured
  **1.95 mm high, 0.96 mm across at its base, 0.47 mm³**. The ganglion there formed a helical
  cylinder **≈1.51 mm long and ≈0.2 mm in diameter** (Li et al. 2025, full text, 1 specimen).
- **The two maps diverge apically.** The ganglion and organ-of-Corti angle–frequency maps stay
  aligned up to about **650°**. Beyond it, the ganglion's map is compressed: the apical 1.37 mm
  of the ganglion serves 9.6 mm (28 %) of the basilar membrane, for 20–500 Hz (Li 2025).
- **Radius of Rosenthal's canal from the axis: not measured in any source we opened.** Derived
  only: the first-turn ganglion length of 11.95 mm in Li 2025 gives a mean radius of **≈1.9 mm**.
  The scala tympani's inner wall over its first turn (14.21 mm, Danielian 2020) gives ≈2.26 mm.
  The model's canal inner wall over 0–360° is already in that range (3.46 → 1.28 mm).
- **Cross-section of Rosenthal's canal: no human height, width or area found.** Only the apical
  ganglion cylinder of ≈0.2 mm diameter (Li 2025). **Make it `illustrative`.**
- **Neuron numbers.** Myelinated fibres in the cochlear nerve of normal-hearing people: ~31,000
  to 32,000 (Spoendlin & Schrott 1989, abstract; see the note on its wording in N1). **Type I
  ≈96 %** of afferents (Liu et al. 2015). Type II ≈3 % in adults (Arnold 1987), more in neonates.
  Loss with age: **≈100 cells per year** in ears with normal hair cells (Makary et al. 2011).
- **Cochlear nerve size, normal-hearing MRI** (sourced, three studies agree): about **1.0–1.4 mm**
  across and **≈1.0–1.1 mm²** in cross-section. At the fundus of the internal auditory canal:
  vertical 1.4 ± 0.21 mm, horizontal 1.0 ± 0.15 mm, area 1.1 ± 0.26 mm² (Jaryszak et al. 2009).
- **Route of the fibres (human, 1 specimen, Li 2025).** In the internal auditory canal, the nerve
  is "comma-shaped". Its **central trunk carries fibres tuned below 1000 Hz**; a "tail" of
  fascicles enters through several bony foramina of the fundus and forms a "rotated drape" that
  reaches Rosenthal's canal. This supports, qualitatively, "apical (low-frequency) fibres in the
  core, basal fibres around it". The words "tractus spiralis foraminosus" and "cribriform area"
  were not found in any source we opened.
- **Statements for the app** (see [Statements to check](#statements-to-check)):
  - Peripheral processes reach the organ of Corti through the **habenula perforata**:
    **verified** (Liu et al. 2015, full text, human).
  - Reissner's membrane attaches medially to the spiral limbus: **supported indirectly** by two
    abstracts, not stated in so many words. "To the upper surface" is not verified.

## Verification levels used here

As in [lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md):

- `bibliographic`: title, journal, year, volume and pages confirmed on the PubMed record or by
  Crossref.
- `values-from-abstract`: in addition, the value or statement was read in the abstract on the
  PubMed record.
- `values-from-full-text`: the value or statement was read in the open-access full text, served
  by PMC's OAI-PMH service.
- `unverified`: standard anatomy or a commonplace that we did not find in a source we opened.

"Secondary" in a row means that a paper we read reports another paper's result, which we did not
read ourselves.

## Findings

### Rosenthal's canal: position and extent

| #   | Claim                                                                                                                                                                                                                                                                                                                                                         | Source                                                   | Verification                      |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | --------------------------------- |
| R1  | The modiolus contains the hearing neurons, which innervate the cochlea from within Rosenthal's canal, "positioned adjacent to the ST" (scala tympani)                                                                                                                                                                                                         | Starovoyt et al. 2023 (contrast-enhanced micro-CT)       | values-from-full-text             |
| R2  | Fragile bony columns connect the spiral canal (Rosenthal's) with the osseous spiral lamina. Extensive bony fenestrae surround the nerve elements and let perilymph reach the modiolus                                                                                                                                                                         | Glueckert et al. 2005 (SEM, fresh human tissue)          | values-from-abstract              |
| R3  | Peripheral axons run through the bony osseous spiral lamina, so a fracture of the lamina damages them                                                                                                                                                                                                                                                         | Benchetrit et al. 2026                                   | values-from-abstract              |
| R4  | **10 cochleae, synchrotron imaging:** mean angular length 720° (662–799°) for the spiral ganglion and 925° (868–1073°) for the basilar membrane. Lengths 14.6 mm (14–15.1) and 34.6 mm (31.5–36.9). The ganglion extends "approximately two turns". Dendrites leave the radial direction apically from ≈400° (≈700 Hz) and in the basal hook                  | Li et al. 2021                                           | values-from-full-text             |
| R5  | **15 ears of implant users, 3D histology:** spiral ganglion neurons end at 695.22° (683.6–703.8°), "1.93 turns". This is on average 74 % (65–80 %) of the cochlear duct's angular length. Along the scala tympani to that point, the inner wall is 17.87 mm (16.34–18.92) and the outer wall 34.48 mm. First turn: inner wall 14.21 mm, outer wall 23.92 mm   | Danielian et al. 2020                                    | values-from-full-text             |
| R6  | **8 male cochleae, 3D histology:** centre line of Rosenthal's canal 15.98 ± 1.33 mm, spanning 1¾–2 turns. The scala tympani's inner wall is 18.29 ± 1.47 mm, the organ of Corti 35.58 ± 1.41 mm                                                                                                                                                               | Kawano et al. 1996                                       | values-from-abstract              |
| R7  | **16 bones, micro-CT:** Rosenthal's canal ends at 565 ± 29° (510–615°) from the anterior/inferior edge of the round window. Its length correlates with that of the scala tympani (R² = 0.83). The abstract gives "between 560 and 650°"                                                                                                                       | Avci et al. 2014                                         | values-from-full-text             |
| R8  | Earlier work reported 630–720° (Stakhovskaya 2007, 0° 1 mm from the basal end of the organ of Corti); 630–720°, mean 676.8° (Kawano 1996); 1¾ turns, 630° (Ariyasu 1989, 2 bones)                                                                                                                                                                             | Danielian et al. 2020, citing them                       | values-from-full-text (secondary) |
| R9  | Nadol & Merchant described a spiral ganglion of one and a half turns                                                                                                                                                                                                                                                                                          | Li et al. 2021, citing them                              | values-from-full-text (secondary) |
| R10 | **1 cochlea, synchrotron imaging:** Rosenthal's canal is well defined only in the basal turn and the first part of the second turn, up to ≈450° (≈500 Hz). Beyond 450° the ganglion cells lie in a shared central modiolar space, a tight spiral from 450° to 720°. The ganglion was 14.73 mm long: 11.95 mm in the first turn and 2.78 mm in the second turn | Li et al. 2025                                           | values-from-full-text             |
| R11 | The text of Li 2025 also says "the RC length was 13.36 mm, extending beyond an angular depth of 450 degrees, reaching up to 720 degrees". This is hard to reconcile with R10; we read it as the canal plus its spiral continuation                                                                                                                            | Li et al. 2025                                           | values-from-full-text (ambiguous) |
| R12 | Rosenthal's canal does not always start at the level of the round window membrane. Its apical end (the "apical bulb") lies next to the scala tympani of the third turn                                                                                                                                                                                        | Starovoyt et al. 2023                                    | values-from-full-text             |
| R13 | The ganglion and organ-of-Corti maps stay aligned up to ≈650° (≈230 Hz). Beyond it, the ganglion's map is compressed: several octaves span only 670–720°                                                                                                                                                                                                      | Li et al. 2025                                           | values-from-full-text             |
| R14 | At the extreme base and apex, the spiral ganglion does not extend as far as the organ of Corti; radial fibres take a tangential course into the modiolus. Cubic function from 7 cochleae                                                                                                                                                                      | Sridhar et al. 2006                                      | values-from-abstract              |
| R15 | Ganglion percentage length as a function of rotation angle from the round window is "fairly constant across subjects". The critical-band distance along the ganglion varies along the spiral. (No numbers in the abstract)                                                                                                                                    | Stakhovskaya et al. 2007                                 | values-from-full-text             |
| R16 | Radius of Rosenthal's canal from the modiolar axis, per turn                                                                                                                                                                                                                                                                                                  | Not found. See the derivation under Suggested parameters | **unverified (no value)**         |

### Rosenthal's canal: cross-section

| #   | Claim                                                                                                                                                                                                                                                          | Source                                                                                             | Verification              |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------- |
| X1  | **1 cochlea:** the central modiolus (ganglion beyond ≈450°) is a "rhomboid-pyramidal" space, 1.95 mm high, 0.96 mm across at its base, 0.47 mm³. The ganglion there is a helical cylinder ≈1.51 mm long and ≈200 µm in diameter, of type I cells ≈22 µm across | Li et al. 2025                                                                                     | values-from-full-text     |
| X2  | Height and width, or area, of Rosenthal's canal per turn                                                                                                                                                                                                       | Not found. Starovoyt 2023 measured its volume, but only in a supplementary table we could not open | **unverified (no value)** |

### Neuron numbers and types

| #   | Claim                                                                                                                                                                                                                                                                                                                                                                                                                          | Source                                      | Verification                      |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------- | --------------------------------- |
| N1  | "We found from 32,000 to 31,000 myelinated nerve fibres in the cochlear nerve of normal hearing individuals" (verbatim, so probably a typo for a range near 31,000–32,000). Fibre counts in the lamina, ganglion and nerve correspond well. Type I peripheral axons are about half the diameter of the central axons; the central axons average 2.5 (the abstract says "millimicrons"; read µm), range 0.5–7 µm at 40–50 years | Spoendlin & Schrott 1989                    | values-from-abstract              |
| N2  | Total spiral ganglion cells: "around 30,000–35,000" (Guild 1931; Hinojosa 1985). In a 49-year-old with a normal audiogram, 33,462 cochlear nerve fibres (Spoendlin & Schrott)                                                                                                                                                                                                                                                  | Li et al. 2025, citing them                 | values-from-full-text (secondary) |
| N3  | The apical turn is innervated by 3694 myelinated fibres, ≈10 % of all fibres to the cochlea (one normal-hearing person). 513 unmyelinated fibres, mostly efferent, intraganglionic spiral bundle or type II                                                                                                                                                                                                                    | Pamulova et al. 2006                        | values-from-abstract              |
| N4  | Type I neurons are **96 %** of the afferent population. In humans, unlike other mammals, their soma and pre- and post-somatic segments are unmyelinated. Type I innervate inner hair cells, type II outer hair cells                                                                                                                                                                                                           | Liu et al. 2015                             | values-from-full-text             |
| N5  | Small (type II) ganglion cells are about **3 %** of the ganglion cells, found almost only at the periphery of the ganglion. Large (type I) cells lie in the centre                                                                                                                                                                                                                                                             | Arnold 1987                                 | values-from-abstract              |
| N6  | In neonates, type II cells are more common: 24 % (middle turn) and 26 % (apical turn) of ganglion cells. Their share decreases with age                                                                                                                                                                                                                                                                                        | Chiong et al. 1993 (5 neonates and infants) | values-from-abstract              |
| N7  | In 100 ears with normal hair cells (newborn to 100 years), ganglion cell counts fell by about **100 cells per year** of life. Basal loss was slightly but not significantly greater                                                                                                                                                                                                                                            | Makary et al. 2011                          | values-from-full-text             |
| N8  | Some speech discrimination needs at least **10,000** spiral ganglion cells (100 hearing ears). 45 % of 62 profoundly deaf ears met that criterion                                                                                                                                                                                                                                                                              | Otte et al. 1978                            | values-from-abstract              |
| N9  | Surviving ganglion cells in implanted ears ranged from 2244 to 24,543                                                                                                                                                                                                                                                                                                                                                          | Danielian et al. 2020                       | values-from-full-text             |
| N10 | The apical ganglion beyond ≈450° holds ≈8000 neurons and serves ≈960 inner hair cells                                                                                                                                                                                                                                                                                                                                          | Li et al. 2025                              | values-from-full-text             |

### Cochlear nerve

| #   | Claim                                                                                                                                                                                                                                                                                                                   | Source                                               | Verification               |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- | -------------------------- |
| C1  | **MRI, 45 normal ears**, parasagittal CISS just medial to the fundus of the internal auditory canal: vertical diameter 1.4 ± 0.21 mm, horizontal 1.0 ± 0.15 mm, cross-sectional area 1.1 ± 0.26 mm²                                                                                                                     | Jaryszak et al. 2009                                 | values-from-abstract       |
| C2  | **MRI 3 T, 157 normal ears**: long diameter 1.35 ± 0.16 mm, short diameter 0.99 ± 0.18 mm, area 1.07 ± 0.30 mm². No effect of age                                                                                                                                                                                       | Nakamichi et al. 2013                                | values-from-abstract       |
| C3  | **MRI 3 T, 169 normal ears**, middle of the internal auditory canal: vertical 1.10 ± 0.21 mm, horizontal 1.11 ± 0.20 mm, area 0.98 ± 0.33 mm². Larger than the facial nerve. No effect of age                                                                                                                           | Kang et al. 2012                                     | values-from-abstract       |
| C4  | **1 cochlea:** in the internal auditory canal the nerve is "comma-shaped": a **central trunk with fibres tuned below 1000 Hz**, and a "tail" of fascicles entering several bony foramina. Separated axons form a "rotated drape" reaching Rosenthal's canal. The central trunk meets the ganglion at the central fundus | Li et al. 2025                                       | values-from-full-text      |
| C5  | Central axons reach the apical ganglion through a twisted bony trabecular meshwork from the fundus perforations. Axon fascicles reach the infero-medial poles of the ganglion cells; peripheral axons leave supero-laterally. Tonotopic regions stay separate in the shared apical space                                | Li et al. 2025                                       | values-from-full-text      |
| C6  | The intraganglionic spiral bundle is known to contain olivocochlear efferents; some fibres from it synapse on type II ganglion cells (human)                                                                                                                                                                            | Thiers et al. 2000                                   | values-from-abstract       |
| C7  | Peripheral axons lose their myelin beneath the inferior opening of the habenula perforata                                                                                                                                                                                                                               | Liu et al. 2015                                      | values-from-full-text      |
| C8  | The cisternal segment of the nerve (between the internal auditory canal and the brainstem) has an "oblique rotatory" tonotopic organization. Inferred from 31 patients after microvascular decompression; indirect                                                                                                      | De Ridder et al. 2004                                | values-from-abstract       |
| C9  | "Tractus spiralis foraminosus" and "cribriform area" as names for the perforated fundus                                                                                                                                                                                                                                 | Standard anatomy. No source we opened uses the terms | **unverified (term only)** |
| C10 | Length of the nerve in the internal auditory canal; the angle between the canal and the modiolar axis                                                                                                                                                                                                                   | Not researched in this run                           | **unverified (no value)**  |

### Relevance to cochlear implants

| #   | Claim                                                                                                                                                                  | Source                      | Verification                     |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------- | -------------------------------- |
| I1  | Implant electrodes sit in the scala tympani. Their target, the spiral ganglion cells, lie "some distance away in the central axis of the cochlea"                      | Lenarz et al. 2013 (review) | values-from-abstract             |
| I2  | Spiral ganglion cells in the modiolus are "widely thought to be the neural elements stimulated" by implants. Perimodiolar positioning aims at more focused stimulation | Yang et al. 2000            | values-from-abstract             |
| I3  | In 5 implanted cochleae, threshold and comfort levels correlated with the distance between the electrodes and Rosenthal's canal (no distance given in the abstract)    | Kawano et al. 1998          | values-from-abstract (no number) |
| I4  | Human type I neurons can stay electrically excitable without their peripheral process, which helps implant users                                                       | Liu et al. 2015             | values-from-full-text            |
| I5  | An 18 mm perimodiolar array near the inner wall would cover most of the ganglion if it reaches 1.93 turns; a lateral-wall array would need ≈34 mm                      | Danielian et al. 2020       | values-from-full-text            |
| I6  | Distance from the scala tympani (or an electrode) to the spiral ganglion, in mm                                                                                        | Not found                   | **unverified (no value)**        |

## Statements to check

- **(a) "The habenula perforata lets the peripheral processes pass from the osseous spiral
  lamina to the organ of Corti": verified** (human). Liu et al. 2015 (full text): the basement
  membrane "surrounded the neurons from the spiral ganglion (SG) to the nerve entry in the
  sensory organ (habenula perforata)". It also lined "the short canal into the sensory organ
  (habenular canal)", and peripheral axons "lost their myelin sheath beneath the inferior canal
  opening of the habenula perforata". That the processes cross the lamina first is in Benchetrit
  et al. 2026 (R3) and Glueckert et al. 2005 (R2). Suggested wording: _the peripheral processes
  run through the osseous spiral lamina and enter the organ of Corti through small openings, the
  habenula perforata._
- **(b) "Reissner's membrane attaches medially to the spiral limbus": supported indirectly, not
  stated directly.**
  - Quijano et al. 1990 (47 human cochleae, abstract): Reissner's membrane had "the highest cell
    densities … in the zones adjacent to the limbus spiralis and the stria vascularis", i.e. at
    its two ends.
  - Kimura et al. 1990 (abstract, species not stated): the mesothelial cells lining the limbus
    are "continuous with those of Reissner's membrane". The cells below them form a barrier
    "between the scala vestibuli and the limbus proper", which places this lining on the side
    facing the scala vestibuli.
  - Together these support "Reissner's membrane meets the spiral limbus at its inner edge".
    "Upper surface" is consistent with Kimura 1990 but was not read in so many words: keep it out
    of the app, or keep it `unverified`.
  - This upgrades M4 in [lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md) from
    `unverified` to "values-from-abstract (indirect)".

## Suggested parameters

Model reference (computed from the generator at the time, whose spiral was fitted to the A-value; it is fitted to measured lateral-wall lengths since #1): the canal's inner wall
lies at radius 3.46 mm at 0°, 2.16 mm at 180°, 1.28 mm at 360°, 0.96 mm at 450°, 0.70 mm at 540°
and 0.33 mm at 720°. Its mean over 0–360° (≈2.2 mm) is close to Danielian's first-turn inner
wall (14.21 mm ÷ 2π ≈ 2.26 mm). The model's modiolus radius is capped at 1.25 mm.

| Parameter (suggested name)                                | Value                                                                                 | Tag          | Note                                                                                                                                                                                                                                                                                                                                                              |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------- | ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ganglion_end_angle`                                      | 700° (range ≈660–800°)                                                                | sourced      | Li 2021: 720° (662–799°), n = 10. Danielian 2020: 695° (684–704°), n = 15. Kawano 1996: 1¾–2 turns. The model's canal runs to 929°, so the ganglion stops ≈230° before the apex. Avci 2014's 565° (micro-CT) is the low outlier.                                                                                                                                  |
| `ganglion_start_angle`                                    | ≈0–20°                                                                                | illustrative | Rosenthal's canal does not always start at the round window (Starovoyt 2023), but no angle was found. The model has no hook, so start at or just after 0°.                                                                                                                                                                                                        |
| `rosenthal_canal_end_angle` (distinct canal)              | ≈450°                                                                                 | qualitative  | Li 2025 (1 specimen) and "previous histological reports" it cites. Beyond it, draw the ganglion as one tighter helix inside the modiolus core, not as a separate canal per turn.                                                                                                                                                                                  |
| Ganglion radius from the axis                             | Just medial of the canal's inner wall: ≈0.3–0.4 mm in from the wall in the basal turn | qualitative  | Derived only. Li 2025's first-turn ganglion length 11.95 mm gives a mean radius ≈1.9 mm, ≈0.35 mm inside the first-turn inner wall (Danielian 2020, other specimens). Place it at the root of the osseous spiral lamina, next to the scala tympani (R1, R2). Beyond 450° keep it inside the modiolus, within a ≈0.5 mm radius (central space 0.96 mm across, X1). |
| Ganglion cross-section                                    | ≈0.3 mm (base) → 0.2 mm (apex) diameter                                               | illustrative | No human value for Rosenthal's canal. Only the apical ganglion cylinder ≈0.2 mm across is sourced (X1, 1 specimen). Keep it inside the modiolus and clear of the scala tympani.                                                                                                                                                                                   |
| `cochlear_nerve_diameter` (internal auditory canal)       | 1.4 × 1.0 mm ellipse (or a 1.2 mm circle); area ≈1.1 mm²                              | sourced      | Jaryszak 2009, Nakamichi 2013, Kang 2012 (C1–C3), MRI in normal-hearing adults. A circle of 1.2 mm diameter has 1.13 mm². It fits within the model's modiolus base (radius ≤1.25 mm).                                                                                                                                                                             |
| Nerve length below the cochlea, and its direction         | e.g. 2–3 mm stub along −Y                                                             | illustrative | Not researched (C10). The real internal auditory canal is not exactly coaxial with the modiolus; say so in the notes.                                                                                                                                                                                                                                             |
| Nerve twist (apical fibres central, basal fibres outside) | Optional texture or colour gradient                                                   | qualitative  | Li 2025 (C4, C5), 1 specimen: low-frequency fibres form the central trunk, basal fascicles wrap round as a "rotated drape". Only worth modelling as colour by frequency, if at all.                                                                                                                                                                               |
| `geometry.status` for both structures                     | `illustrative`                                                                        | —            | The angular extent and the nerve diameter are sourced, but the radius, cross-section and nerve path are not. Revisit `research-informed` for the ganglion if the radius and cross-section get sources.                                                                                                                                                            |

## Suggested info-panel text

**Spiral ganglion**

> The spiral ganglion holds the cell bodies of the hearing nerve's neurons, about 30,000 of them.
> It lies in Rosenthal's canal, a spiral channel in the bony core (modiolus), next to the scala
> tympani. It covers only about the first two turns, while the cochlear duct makes about two and
> a half, so neurons serving the apex crowd together near its upper end. About 96 % of the
> neurons (type I) carry signals from the inner hair cells. Their peripheral processes run out
> through the osseous spiral lamina and enter the organ of Corti through the habenula perforata.
> Its position and length follow published measurements; its thickness here is illustrative.

Clinical sentence (human): _A cochlear implant's electrodes, in the scala tympani, stimulate
these neurons directly. They can still be stimulated after the hair cells are lost, but they
are gradually lost with age and deafness (Liu et al. 2015; Makary et al. 2011)._

**Cochlear nerve**

> The cochlear nerve is formed by the central processes of the spiral ganglion neurons. It runs
> down the core of the modiolus and leaves the cochlea through small holes at the end of the
> internal auditory canal. In the canal it is about 1 to 1.4 mm across on MRI. Fibres from the
> apex (low pitches) form its central trunk.

Clinical sentence (human): _A deficient cochlear nerve has been associated with poor cochlear
implant performance, and its normal size on MRI is known (Jaryszak et al. 2009)._

## References

All confirmed on the PubMed record (MEDLINE format: authors, title, journal, year, volume, issue,
pages, DOI, PMID, PMCID). Stakhovskaya 2007 and Kawano 1996 were also checked on Crossref.
Stakhovskaya 2007 is already in references.md (bibliographic): it can now carry its PMID and
PMCID.

| Id               | Citation                                                                                                                                                                                                                                                                                                                                                                          | Use                                                                | Verified                                                             |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------------- |
| li2021           | Li H, Helpard L, Ekeroot J, Rohani SA, Zhu N, Rask-Andersen H, Ladak HM, Agrawal S. _Three-dimensional tonotopic mapping of the human cochlea based on synchrotron radiation phase-contrast imaging._ Sci Rep 2021;11(1):4437. doi:10.1038/s41598-021-83225-w. PMID 33627724, PMC7904830                                                                                          | Ganglion 720° (662–799°), 14.6 mm; n = 10                          | values-from-full-text                                                |
| danielian2020    | Danielian A, Ishiyama G, Lopez IA, Ishiyama A. _Morphometric linear and angular measurements of the human cochlea in implant patients using 3-dimensional reconstruction._ Hear Res 2020;386:107874. doi:10.1016/j.heares.2019.107874. PMID 31893539, PMC7100312                                                                                                                  | Ganglion 695° (684–704°); n = 15                                   | values-from-full-text                                                |
| kawano1996       | Kawano A, Seldon HL, Clark GM. _Computer-aided three-dimensional reconstruction in human cochlear maps: measurement of the lengths of organ of Corti, outer wall, inner wall, and Rosenthal's canal._ Ann Otol Rhinol Laryngol 1996;105(9):701–9. doi:10.1177/000348949610500906. PMID 8800056                                                                                    | Rosenthal's canal 15.98 mm, 1¾–2 turns                             | values-from-abstract                                                 |
| li2025           | Li H, Glueckert R, Schrott-Fischer A, Staxäng K, Ladak HM, Rask-Andersen H, Agrawal S. _The cochlear apex demystified: Implications from synchrotron radiation phase-contrast imaging and microscopy for cochlear implantation._ J Anat 2025;247(6):1283–1296. doi:10.1111/joa.70001. PMID 40511868, PMC12588173                                                                  | Canal to ≈450°, central modiolus, nerve organization               | values-from-full-text (1 specimen)                                   |
| avci2014         | (already listed) Avci E, Nauwelaers T, Lenarz T, Hamacher V, Kral A. J Comp Neurol 2014;522(14):3245–61. doi:10.1002/cne.23594. PMID 24668424, PMC4265794                                                                                                                                                                                                                         | Rosenthal's canal ends at 565 ± 29° (micro-CT)                     | values-from-full-text (author list now confirmed on PubMed)          |
| starovoyt2023    | Starovoyt A, Pyka G, Putzeys T, Balcaen T, Wouters J, Kerckhofs G, Verhaert N. _Human cochlear microstructures at risk of electrode insertion trauma, elucidated in 3D with contrast-enhanced microCT._ Sci Rep 2023;13(1):2191. doi:10.1038/s41598-023-29401-6. PMID 36750646, PMC9905077                                                                                        | Rosenthal's canal next to the scala tympani; start and apical bulb | values-from-full-text                                                |
| stakhovskaya2007 | (already listed) Stakhovskaya O, Sridhar D, Bonham BH, Leake PA. J Assoc Res Otolaryngol 2007;8(2):220–33. doi:10.1007/s10162-007-0076-9. PMID 17318276, PMC2394499                                                                                                                                                                                                               | Ganglion map differs from the organ of Corti's                     | values-from-full-text                                                |
| sridhar2006      | Sridhar D, Stakhovskaya O, Leake PA. _A frequency-position function for the human cochlear spiral ganglion._ Audiol Neurootol 2006;11 Suppl 1:16–20. doi:10.1159/000095609. PMID 17063006, PMC2432090                                                                                                                                                                             | Ganglion shorter than the organ of Corti at both ends              | values-from-abstract                                                 |
| spoendlin1989    | Spoendlin H, Schrott A. _Analysis of the human auditory nerve._ Hear Res 1989;43(1):25–38. doi:10.1016/0378-5955(89)90056-7. PMID 2613564                                                                                                                                                                                                                                         | ≈31,000–32,000 myelinated fibres; axon diameters                   | values-from-abstract                                                 |
| liu2015          | Liu W, Edin F, Atturo F, Rieger G, Löwenheim H, Senn P, Blumer M, Schrott-Fischer A, Rask-Andersen H, Glueckert R. _The pre- and post-somatic segments of the human type I spiral ganglion neurons — structural and functional considerations related to cochlear implantation._ Neuroscience 2015;284:470–482. doi:10.1016/j.neuroscience.2014.09.059. PMID 25316409, PMC4300406 | Type I 96 %; habenula perforata                                    | values-from-full-text                                                |
| makary2011       | Makary CA, Shin J, Kujawa SG, Liberman MC, Merchant SN. _Age-related primary cochlear neuronal degeneration in human temporal bones._ J Assoc Res Otolaryngol 2011;12(6):711–7. doi:10.1007/s10162-011-0283-2. PMID 21748533, PMC3214241                                                                                                                                          | Loss of ≈100 ganglion cells per year                               | values-from-full-text                                                |
| otte1978         | Otte J, Schuknecht HF, Kerr AG. _Ganglion cell populations in normal and pathological human cochleae. Implications for cochlear implantation._ Laryngoscope 1978;88(8 Pt 1):1231–46. doi:10.1288/00005537-197808000-00004. PMID 672357                                                                                                                                            | ≥10,000 cells for speech discrimination                            | values-from-abstract (PubMed spells the second author "Schunknecht") |
| arnold1987       | Arnold W. _Myelination of the human spiral ganglion._ Acta Otolaryngol Suppl 1987;436:76–84. doi:10.3109/00016488709124979. PMID 3478961                                                                                                                                                                                                                                          | Type II ≈3 %, at the ganglion's periphery                          | values-from-abstract                                                 |
| jaryszak2009     | Jaryszak EM, Patel NA, Camp M, Mancuso AA, Antonelli PJ. _Cochlear nerve diameter in normal hearing ears using high-resolution magnetic resonance imaging._ Laryngoscope 2009;119(10):2042–5. doi:10.1002/lary.20516. PMID 19650137                                                                                                                                               | Nerve 1.4 × 1.0 mm, 1.1 mm²                                        | values-from-abstract                                                 |
| nakamichi2013    | Nakamichi R, Yamazaki M, Ikeda M, Isoda H, Kawai H, Sone M, Nakashima T, Naganawa S. _Establishing normal diameter range of the cochlear and facial nerves with 3D-CISS at 3T._ Magn Reson Med Sci 2013;12(4):241–7. doi:10.2463/mrms.2013-0004. PMID 24172790                                                                                                                    | Nerve 1.35 × 0.99 mm, 1.07 mm²                                     | values-from-abstract                                                 |
| kang2012         | Kang WS, Hyun SM, Lim HK, Shim BS, Cho JH, Lee KS. _Normative diameters and effects of aging on the cochlear and facial nerves in normal-hearing Korean ears using 3.0-tesla magnetic resonance imaging._ Laryngoscope 2012;122(5):1109–14. doi:10.1002/lary.23184. PMID 22374919                                                                                                 | Nerve 1.10 × 1.11 mm, 0.98 mm²                                     | values-from-abstract                                                 |
| quijano1990      | Quijano ML, Kimura RS, Fowler KB. _Reissner's membrane in aging, Menière's disease, and profound sensorineural deafness._ ORL J Otorhinolaryngol Relat Spec 1990;52(5):273–80. doi:10.1159/000276150. PMID 2234897                                                                                                                                                                | Reissner's membrane ends at the limbus and the stria               | values-from-abstract (indirect)                                      |
| kimura1990       | Kimura RS, Nye CL, Southard RE. _Normal and pathologic features of the limbus spiralis and its functional significance._ Am J Otolaryngol 1990;11(2):99–111. doi:10.1016/0196-0709(90)90006-h. PMID 2344002                                                                                                                                                                       | Limbus lining continuous with Reissner's membrane                  | values-from-abstract (indirect; species not stated)                  |

Optional extras, also confirmed on PubMed:

- Glueckert R, Pfaller K, Kinnefors A, Rask-Andersen H, Schrott-Fischer A. Audiol Neurootol
  2005;10(5):258–73. doi:10.1159/000086000. PMID 15925863. (R2)
- Benchetrit L, Giardina CK, Hall AK, Arenberg JG, Quesnel AM. Otol Neurotol 2026;47(3):456–464.
  doi:10.1097/MAO.0000000000004786. PMID 41622539. (R3)
- Li H, Schart-Morén N, Rohani SA, Ladak HM, Rask-Andersen H, Agrawal S. Synchrotron
  radiation-based reconstruction of the human spiral ganglion. Ear Hear 2020;41(1):173–181.
  doi:10.1097/AUD.0000000000000738. PMID 31008733. (Abstract only: 28 cochleae, no numbers.)
- Pamulova L, Linder B, Rask-Andersen H. Otol Neurotol 2006;27(2):270–5.
  doi:10.1097/01.mao.0000187239.56583.d2. PMID 16437000. (N3)
- Chiong CM, Burgess BJ, Nadol JB Jr. Hear Res 1993;67(1–2):211–9.
  doi:10.1016/0378-5955(93)90249-z. PMID 8340274. (N6)
- Thiers FA, Burgess BJ, Nadol JB Jr. Hear Res 2000;150(1–2):119–31.
  doi:10.1016/s0378-5955(00)00193-3. PMID 11077197. (C6)
- De Ridder D, Ryu H, Møller AR, Nowé V, Van de Heyning P, Verlooy J. Neurosurgery
  2004;54(2):381–8. doi:10.1227/01.neu.0000103420.53487.79. PMID 14744285. (C8)
- Lenarz T, Pau HW, Paasche G. Curr Pharm Biotechnol 2013;14(1):112–23. PMID 23092261. (I1)
- Yang NW, Hodges AV, Balkany TJ. Ann Otol Rhinol Laryngol Suppl 2000;185:18–20.
  doi:10.1177/0003489400109s1207. PMID 11140988. (I2)
- Kawano A, Seldon HL, Clark GM, Ramsden RT, Raine CH. Acta Otolaryngol 1998;118(3):313–26.
  doi:10.1080/00016489850183386. PMID 9655204. (I3)
- Xiao AY et al. Otol Neurotol 2025;46(2):206–214. doi:10.1097/MAO.0000000000004370.
  PMID 39511734, PMC11723801. (Incomplete partition type II: ganglion ends at 540.5 ± 45.4°;
  canal 12.75 mm against 15.98 mm in normal cochleae. Malformation, so not for the model.)

## Unverified

- **Radius of Rosenthal's canal from the modiolar axis, per turn**: no source gives it. The
  ≈1.9 mm basal-turn mean is our derivation from one specimen's ganglion length (Li 2025).
- **Height, width or area of Rosenthal's canal**: nothing found for the basal and middle turns.
  Starovoyt 2023 lists a canal volume in a supplementary table we could not open.
- **Distance from the scala tympani or an electrode to the spiral ganglion**: nothing found in
  the abstracts and full texts we opened. Kawano 1998 measured it, but the values are not in the
  abstract.
- **Stakhovskaya 2007's own numbers** (including any "1.75 turns"): the full text was not
  available. Its 630–720° comes to us second-hand (Danielian 2020; Li 2021 cites 720°).
- **Total ganglion cell count from a primary source**: 30,000–35,000 is second-hand (Li 2025
  citing Guild 1931 and Hinojosa 1985). Spoendlin & Schrott 1989 count nerve fibres; its abstract
  wording ("from 32,000 to 31,000") looks garbled.
- **Adult type II share**: only Arnold 1987 (≈3 %) and Liu 2015 (type I 96 %, so ≈4 %) were read.
  The often-quoted 5–10 % was not found.
- **"Tractus spiralis foraminosus", "cribriform area"** and the length and direction of the
  nerve in the internal auditory canal: not found or not researched.
- **"Reissner's membrane attaches to the upper surface of the limbus"**: only implied (Kimura
  1990), not stated.
- **Access limits**: as before. Only open-access full texts (via PMC's OAI-PMH) were read;
  `www.ncbi.nlm.nih.gov`, `eutils.ncbi.nlm.nih.gov`, `europepmc.org` and `www.ebi.ac.uk` were
  blocked by this session's network.

## Update: full-text audit (2026-12-20)

Stakhovskaya 2007 (PMC2394499) and Makary 2011 (PMC3214241) were later read in full on their
PMC article pages. Stakhovskaya 2007: the ganglion "terminated at a rotation angle of 630–720°"
in its specimens, with 0° 1 mm from the basal end of the organ of Corti; percentage length as a
function of angle is "fairly constant across subjects" (R8, R15). Makary 2011: the decline of
100 cells per year and the non-significant basal excess hold in the full text (N7). Liu 2015's
96 % (N4) is in its full text too. See
[references.md](../references.md#full-text-audit-2026-12-20).
