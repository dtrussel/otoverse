# Research: basal hook and round window orientation

Date: 2026-12-20. Purpose: support issue #3, extending the spiral below 0° with a hook segment
and orienting the round window membrane as the literature describes, while keeping 0° at the
round window as the consensus cochlear coordinate system defines it (Verbist et al. 2010).
Conventions follow [references.md](../references.md), [cochlea-model.md](../cochlea-model.md)
and [scala-cross-sections.md](./scala-cross-sections.md). Angles are measured from the centre
of the round window (0°) about the modiolar axis, unless a row says otherwise. Parameter names
match `tools/assets/generate_cochlea.py` (v0.10.0), or are proposed new names.

## Summary

- **Access.** As in the earlier notes: PubMed records in MEDLINE format with `curl` (paced for
  its reCAPTCHA check; single records fetched as a search for `<PMID>[pmid]`), open-access full
  texts through PMC's OAI-PMH service (`pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/`), and Crossref for
  spot checks of DOIs. Li et al. 2007 has a PMC id (PMC2556227) but OAI would not serve it
  (`cannotDisseminateFormat`), so it was read as an abstract only. All data are **human**
  unless marked otherwise.
- **The 0° convention (Verbist 2010, full text read).** The zero reference angle is the
  **centre of the round window**. The plane of rotation is the "Cochlear View" plane, through
  the basal turn and perpendicular to the modiolus. The z axis runs through the centre of the
  modiolus, with its **origin at the helicotrema** and positive towards the apex. Angles are
  positive in the right ear and negative in the left (right-hand rule). The generator already
  puts 0° at the round window. Its z origin at the basal turn is a documented deviation and can
  stay. Anything basal to the round window centre, the hook, therefore has **negative angles**.
- **Hook length: 2.38 ± 0.20 mm (range 1.86–2.92) of basilar membrane basal to the 0° plane**
  (Agrawal et al. 2026, n = 100, synchrotron imaging, full text). That is about 6.8 % of the
  membrane's 35.04 mm length. Helpard et al. 2021 (n = 10, same group, abstract) measured a
  shorter hook: their two duct lengths, from the round window and from the basal tip, differ
  by **1.65 mm** (34.68 − 33.03 mm, our subtraction of the two means). See
  [Disagreements](#disagreements-between-sources).
- **Hook angle, radius of curvature and out-of-plane rise: no human measurement found.** The
  hook's shape is described only qualitatively ("complex morphology", "large anatomic
  variations"; Agrawal 2026, Atturo et al. 2014, Kerkhofs et al. 2022). Helpard 2021 fitted a
  3D polynomial to the hook's basilar membrane, but its coefficients are not in the abstract
  and the full text was not open. **These must stay `illustrative`.**
- **The partition twists in the hook.** On MRI, the osseous spiral lamina rotates by **25.95°
  on average** between 1 and 7 mm from the posterior margin of the round window, most strongly
  near the window (Gibson et al. 2012, n = 20, abstract). The angle was measured against the
  vertical axis of an oblique sagittal image, so its direction in the cochlear frame is not
  known. → `qualitative`.
- **Round window size: 2.20 ± 0.21 mm (long axis) × 1.64 ± 0.18 mm (short axis)** (Agrawal
  2026, n = 100, full text). Other series agree within their spread (long 1.90 mm, short
  1.54 mm, area 2.08 mm², range 0.99–3.20, Atturo et al. 2014, n = 30; area 2.29 mm², Okuno &
  Sando 1988). The window is **larger anteroposteriorly than inferosuperiorly** (Agrawal 2026).
- **Round window shape: not flat and seldom round.** It is ovoid, skewed and saddle-shaped
  (Atturo 2014; Nomura et al. 2019, one specimen). It is fan-shaped or conical, with a
  **posterosuperior "horizontal" part (3/7 of the area) and an anteroinferior "vertical" part
  (4/7)** (Okuno & Sando 1988, abstract). → `qualitative`.
- **Round window orientation: its plane meets the scala tympani's centre line at 28.2 ± 10.9°**
  (3D CT, n = 28). Measured endoscopically it is 25.9 ± 5.6° (n = 32; Anschuetz et al. 2019,
  full text). The membrane is therefore **not a cross-section of the scala tympani**: it is an
  oblique window in its wall, about 26–28° off the canal's direction. The model now draws it
  as a scaled cross-section (90°). That is wrong and should change. Which way the 28° tilt
  turns, that is about which axis, is shown only in a figure. → tilt angle `sourced`, its
  direction `illustrative`.
- **Crista fenestrae.** A bony ridge at the **anteroinferior** margin of the round window. It
  limits the opening into the scala tympani (short diameter measured from it 1.30 mm, range
  1.07–1.44, Cornwall et al. 2021, n = 14; 1.31 mm, Atturo 2014) and forms a "doorstep" into
  the scala. → `qualitative`.
- **The scala tympani near the window.** The basilar membrane lies **0.58 ± 0.10 mm** from the
  round window margin at its superior aspect and **1.23 ± 0.12 mm** at its lateral aspect
  (Takahashi & Sando 1990, n = 6, abstract). The scala's area peaks at **2.3 mm²** within the
  first 20° past the window, then falls (Avci et al. 2014, full text; already used by the
  model). No measurement of how the scala tympani narrows _basal to_ 0° was found. → taper
  `illustrative`, position of the window under the partition `sourced` (small n).
- **Recommendation in one line:** extend the partition and scala vestibuli about 2.4 mm
  (sourced) beyond 0°, laid out over about −30° (derived, illustrative). End the scala tympani
  at a round window drawn as a saddle-shaped ellipse, 2.20 × 1.64 mm (sourced), tilted 28° to
  the canal's centre line (sourced), centred on 0° (definition). Concrete values are under
  [Recommendations for the generator](#recommendations-for-the-generator).

## Verification levels used here

As in [lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md): `bibliographic` (title,
journal, year, volume and pages confirmed on the PubMed record), `values-from-abstract` (the
value or statement read in the abstract on the PubMed record), `values-from-full-text` (read in
the open-access full text served by PMC's OAI-PMH service), `secondary` (a value read in
another paper's full text that cites the original, not in the original itself), and
`unverified`.

## Findings

### The consensus coordinate system and 0°

Verbist et al. 2010 (consensus statement, full text through OAI, PMC2945386):

- "The zero reference angle was chosen at the center of the round window, which has a close
  relationship to the basal end of the Organ of Corti" (abstract). The panel chose the round
  window because it is "an easily visualized landmark in close relationship to the basilar
  membrane".
- Plane of rotation: the Cochlear View plane, "the plane through the basal turn of the cochlea
  and perpendicular to the modiolus".
- z axis: through the centre of the modiolus. Origin: "the location where the defined z-axis
  leaves the bony modiolus … presumably located at the height of the helicotrema". Apex-ward
  is positive. The panel rejected an origin at the basal turn because "the basal turn is not
  completely flat".
- Sign: "positive angles will be used in the right ear and negative values in the left ear".
- Earlier systems differ by a few degrees. In the histological approach (Stakhovskaya et al.),
  zero is placed on the organ of Corti **1 mm from its basal end**, "estimated" to approximate
  the border of the round window next to the vestibule. In Cohen's CView, round-window
  insertions entered at a mean 13.5° from that system's geometric zero. Cohen thought the
  correction to the organ of Corti's basal end should be "nearer to five degrees than to ten".
  Washington University's template used the **anterior margin** of the round window as 0°.
- Avci et al. 2014 measured distances from the **anterior/inferior edge** of the round window,
  not its centre (full text). So their "within the first 20°" is offset from Verbist's 0° by
  half a window's angular width.

**For the generator:** keep 0° at the centre of the round window. The hook lies at negative
angles. The generator's z origin at the basal turn differs from Verbist's (helicotrema); that
is already documented in `generate_cochlea.py` and can stay. If the model ever adds a left ear
(#5), the angle sign flips by convention.

### Basal hook geometry

| Quantity                                                      | Value                                                                 | n   | Source                 | Level                 |
| ------------------------------------------------------------- | --------------------------------------------------------------------- | --- | ---------------------- | --------------------- |
| Basilar membrane length basal to 0° (hook length)             | 2.38 ± 0.20 mm (1.86–2.92); 6.8 % of 35.04 ± 2.14 mm                  | 100 | Agrawal et al. 2026    | values-from-full-text |
| Duct length from basal tip − length from RW centre            | 34.68 ± 1.72 − 33.03 ± 1.62 mm = 1.65 mm (our subtraction)            | 10  | Helpard et al. 2021    | values-from-abstract  |
| Regression between the two                                    | CDL_HR = 1.06 · CDL_RW − 0.26 (R² = 0.99)                             | 10  | Helpard et al. 2021    | values-from-abstract  |
| Rotation of the osseous spiral lamina                         | 25.95° mean, 1–7 mm from the posterior RW margin; largest near the RW | 20  | Gibson et al. 2012     | values-from-abstract  |
| Distance from the RW to the lowest point of the basal-turn ST | 5.15 ± 0.34 mm                                                        | 6   | Takahashi & Sando 1990 | values-from-abstract  |
| Angular extent below 0°                                       | not found                                                             | —   | —                      | unverified            |
| Radius of curvature of the hook                               | not found                                                             | —   | —                      | unverified            |
| Out-of-plane rise or tilt of the hook                         | not found                                                             | —   | —                      | unverified            |

- Agrawal 2026 defines the hook region length as "the distance on the basilar membrane from the
  basal-most tip to the 0° plane through the center of the round window". They note that most
  studies, which use Verbist's 0°, "generally exclude" this segment. The hook is "difficult to
  characterize in sectioned histology samples and is not visible in the majority of clinical CT
  or micro‐CT acquisitions".
- Helpard 2021 "determined" a "three-dimensional polynomial model … to describe the average BM
  hook region morphology". Its coefficients are not in the abstract, and no open full text was
  found. Getting that paper would be the best way to make the hook's shape research-informed.
- Hook variability: "The lateral vestibular wall and the cochlear 'hook' displayed large
  anatomic variations" (Atturo, Barbara & Rask-Andersen 2014, 23 microdissected bones,
  abstract). "The anatomy of the hook region is individually highly variable" (Kerkhofs et al.
  2022, 17 bones, OCT through the round window, full text; no dimensions). Kerkhofs 2022 also
  says transmembrane OCT shows "the first 1–3 mm of the most basal portion of the inner ear,
  namely the proximal hook region".
- The vertical course just apical to 0° varies. In Avci 2014 (n = 16), some scalae tympani run
  **down** from the round window and turn up at 75–120° ("rollercoaster"); others rise from the
  start ("sloping"). Pietsch et al. 2017 (108 cochleae, full text) found "approximately half"
  with the rollercoaster profile. They also found that the cochlea departs from a logarithmic
  spiral most "in the cochlear base (0–90°) and at the end of the first turn (180–270°)". Both
  describe the canal apical to 0°, not the hook, but they mean that the slope with which the
  hook joins the basal turn has no single correct sign.
- One human-anatomy statement often repeated, that the hook "curves in the opposite direction
  to that of the cochlear spiral", was found only in a guinea-pig paper (Horii et al. 2024,
  full text). It is **not** cited for humans here.

### Round window membrane: size and shape

| Quantity                                                  | Value                                                                      | n                           | Source                  | Level                                                   |
| --------------------------------------------------------- | -------------------------------------------------------------------------- | --------------------------- | ----------------------- | ------------------------------------------------------- |
| Long-axis diameter                                        | 2.20 ± 0.21 mm (1.68–2.64)                                                 | 100                         | Agrawal et al. 2026     | values-from-full-text                                   |
| Short-axis diameter (perpendicular)                       | 1.64 ± 0.18 mm (1.20–2.01)                                                 | 100                         | Agrawal et al. 2026     | values-from-full-text                                   |
| Longest / smallest diameter                               | 1.90 / 1.54 mm                                                             | 30                          | Atturo et al. 2014 (RW) | values-from-abstract (n secondary, Marx 2025)           |
| Diameter from the crista fenestrae                        | 1.31 mm                                                                    | 30                          | Atturo et al. 2014 (RW) | values-from-abstract                                    |
| Area                                                      | 2.08 mm² (0.99–3.20)                                                       | 30                          | Atturo et al. 2014 (RW) | values-from-abstract (abstract prints "mm")             |
| Area; horizontal / vertical parts                         | ≈2.29 mm²; 3/7 posterosuperior "horizontal", 4/7 anteroinferior "vertical" | 53 bones (adult and infant) | Okuno & Sando 1988      | values-from-abstract                                    |
| Area of the vertical segment's opening (seen from the ST) | 0.8–1.75 mm²                                                               | 15                          | Roland et al. 2007      | values-from-abstract                                    |
| Short diameter, limited by the crista fenestrae           | 1.30 mm (1.07–1.44)                                                        | 14                          | Cornwall et al. 2021    | values-from-abstract                                    |
| Largest inscribed circle                                  | 1.22 ± 0.11 mm (1.00–1.34)                                                 | 16                          | Avci et al. 2014        | values-from-full-text                                   |
| Transverse diameter                                       | 1.65 mm (0.96–2.28)                                                        | 549 (as cited)              | Su et al. 1982          | secondary (Anschuetz 2019); Su's record has no abstract |

- Agrawal 2026: "the human round window is seldom truly round, but rather ovoid, skewed, and
  nonplanar, with a saddle‐like configuration", and "consistently larger in the anteroposterior
  dimension than in the inferosuperior dimension". Their long axis is "the longest edge‐to‐edge
  dimension … in any direction", measured on the 3D segmentation, and the short axis is the
  longest dimension perpendicular to it.
- Atturo 2014 (RW): "seldom round but ovoid or orthogonal, skewed, and nonplanar (saddlelike).
  Membrane is fan shaped or conical with an anteroinferior and a posterosuperior part." The
  crista fenestrae "of the anterior component form a 'doorstep' that may limit the entry to the
  scala tympani".
- Nomura et al. 2019 (one left temporal bone, 3D model, abstract): contour "approximately
  elliptic, with a saddle shape", with a line of inflection along the short axis.
- Marx et al. 2025 (systematic review, 16 studies, 808 bones, full text) tabulates the spread.
  Membrane areas run from 0.04 mm² (seen through an undrilled niche) to 2.89 mm² (whole
  membrane). The review attributes much of the spread to where and how each study measured.
  Shapes in one series: 50 % oval, 25 % round, the rest triangular or pear-shaped (Mehanna,
  as cited by Marx).
- Avci 2014 also reports "maximum RW height (short diameter) 1.50 mm" and "maximum RW width
  (long diameter) 1.72 mm". From the text these read as the largest values in the sample, not
  as means. They are not used here.
- Area of an ellipse 2.20 × 1.64 mm: π/4 · 2.20 · 1.64 ≈ **2.83 mm²** (our arithmetic). That is
  larger than the measured 2.08–2.29 mm². The diameters span a curved, non-elliptic membrane,
  so a flat ellipse with these axes overstates the area by roughly a quarter.

### Round window membrane: orientation

| Quantity                                                                                           | Value        | n        | Source                 | Level                 |
| -------------------------------------------------------------------------------------------------- | ------------ | -------- | ---------------------- | --------------------- |
| Angle between the RW plane and the ST centre line at the RW centre ("fenestro-basal angle"), 3D CT | 28.2 ± 10.9° | 28       | Anschuetz et al. 2019  | values-from-full-text |
| Same angle, endoscopic                                                                             | 25.9 ± 5.6°  | 32       | Anschuetz et al. 2019  | values-from-full-text |
| Angle between the vertical part of the RW and the plane of the tympanic sulcus                     | 73.3° (mean) | 53 bones | Okuno & Sando 1988     | values-from-abstract  |
| Direction of electrode advancement against the inferior RW                                         | 31.9 ± 3.6°  | 6        | Takahashi & Sando 1990 | values-from-abstract  |

- Anschuetz 2019 method (full text): on 3D models from CT (voxels 0.156 × 0.156 × 0.2 mm), the
  scala tympani's centre line was approximated semi-automatically from landmarks including the
  round window centre, and its **tangent computed at the round window centre**. The membrane
  ("which has a curved shape") was approximated by **a plane fitted through the 20 membrane
  vertices closest to its centre**. The angle between that plane and the tangent is the
  fenestro-basal angle. That is exactly the quantity a generator needs. The direction of the
  tilt (about which axis) is only in their Fig. 3.
- Okuno & Sando's 73.3° is measured against the tympanic sulcus, a middle-ear landmark outside
  the model. Takahashi & Sando's 31.9° refers to a surgical insertion direction. Neither can be
  placed in the cochlear frame, so neither is used for the orientation. Takahashi's angle is
  close to Anschuetz's 28°, which is consistent but not the same quantity.
- Breinbauer & Praetorius 2015 (100 ears on clinical CT, abstract): the orientation of the
  basal turn and the ideal insertion vector differ by "as great as 60 degrees" between people.
  Lüers et al. 2018 (review, abstract): the optimal trajectory depends on the round window, the
  hook and "the variable orientation and size of the cochlea's basal turn". So any single
  orientation drawn is one plausible case.
- Consequence for the model. The membrane today is a 0.88× copy of the scala tympani's
  cross-section at 0°, so it stands at 90° to the canal. The measured 28° means it lies much
  closer to parallel with the canal: a window in the scala's wall that faces the middle ear,
  not a cap on its end. As a check (our geometry): a plane at 28° through a tube of diameter
  _d_ cuts an ellipse _d_ × _d_/sin 28° ≈ _d_ × 2.1 _d_. For the scala's diameter near the
  window (≈1.2–1.6 mm) that is 2.5–3.4 mm long, longer than the measured 2.2 mm. So the
  membrane covers only part of the scala's circumference. The crista fenestrae and the hook's
  wall close the rest.

### Round window niche and crista fenestrae

These lie on the middle-ear side of the capsule, which the model does not include. They are
listed for completeness.

| Quantity                                                     | Value                                                  | n                           | Source                         | Level                |
| ------------------------------------------------------------ | ------------------------------------------------------ | --------------------------- | ------------------------------ | -------------------- |
| Niche: largest diameter; aperture to RW margin; volume       | 2.98 ± 0.23 mm; 0.66 ± 0.16 mm; 4.65 ± 0.67 mm³        | 5                           | Takahashi, Sando & Takagi 1989 | values-from-abstract |
| Niche (mould): bony overhang; height; anteroposterior length | 2.1 mm (1.9–2.4); 2.0 mm (1.8–2.15); 4.0 mm (3.3–4.95) | 14 (n secondary, Marx 2025) | Shakeel et al. 2015            | values-from-abstract |
| Niche depth                                                  | 1.34 mm (0.69–2.28)                                    | 549 (as cited)              | Su et al. 1982                 | secondary            |
| Opening for atraumatic ST access (facial recess)             | 1.56 ± 0.10 mm (1.43–1.72)                             | 8                           | Rau et al. 2019                | values-from-abstract |

- The niche lies **posteroinferior** to the round window and is pouch-shaped (Takahashi 1989).
  The crista fenestrae sits at the **anteroinferior** margin (Cornwall 2021; Atturo 2014). The
  fustis, a bony plate on the niche's floor, points to the anterior part of the membrane and
  the basal scala tympani at 155.4 ± 16.2° to its centre line (Anschuetz 2019, n = 32; Marx
  2025).
- Li et al. 2007 (one 14-year-old's temporal bone, 3D model, abstract): the "anteroinferior
  margin of the RWM or adjacent otic capsule" is the cochleostomy site that avoids "critical
  cochlear structures". In other words, the partition (lamina and basilar membrane) passes
  over the **posterosuperior** part of the window. This agrees with Takahashi 1990: the
  membrane is 0.58 mm from the window's superior margin. Okuno 1988 puts the "horizontal" part
  posterosuperiorly, and Marx 2025 notes that this part lies close to the osseous spiral
  lamina.

### Variability

- Hook length: SD 0.20 mm, range 1.86–2.92 mm (Agrawal 2026).
- Round window: long axis range 1.0 mm, short axis range 0.8 mm. "The smallest round window
  diameters … up to 40% smaller than the largest" (Agrawal 2026).
- Orientation: SD 10.9° on CT, 5.6° endoscopically (Anschuetz 2019). Up to 60° spread in the
  ideal insertion vector (Breinbauer 2015).
- Bone bulging into the basal scala tympani at the anterior pillar of the window: 5 of 32
  sides (15.6 %), "only minor narrowing" (Anschuetz 2019).

## Disagreements between sources

- **Hook length.** Agrawal 2026: 2.38 ± 0.20 mm (n = 100) of basilar membrane basal to 0°.
  Helpard 2021: the two duct lengths differ by 1.65 mm on average (n = 10). Both come from the
  same group with the same imaging. The definitions may differ (Helpard's duct length may not
  follow the basilar membrane's centre through the hook, and the abstract does not say), and
  the samples differ in size. Verbist 2010's histological convention places 0° 1 mm from the
  organ of Corti's basal end, called an estimate. **Prefer Agrawal 2026** (largest n, full
  text, the definition stated) and note the others.
- **Round window size.** The long axis is 1.90 mm (Atturo 2014) against 2.20 mm (Agrawal
  2026), and the areas 2.08–2.29 mm² against 2.83 mm² for an ellipse of Agrawal's axes. The
  methods differ: photographs from the labyrinthine side versus 3D segmentation measured edge
  to edge. **Prefer Agrawal 2026** for the diameters. Do not claim an area.
- **Where 0° falls.** Earlier systems used the window's anterior margin (Washington
  University), its anterior/inferior edge (Avci 2014) or a geometric zero (CView, 5–13.5° off).
  Values taken from those papers need an offset of up to half a window's width before they are
  compared with Verbist angles.

## Recommendations for the generator

Concrete proposals for #3. "Derived" means computed by us from a sourced value and the model's
own geometry. Tag derived values `illustrative` unless the arithmetic is trivial.

| Proposed parameter            | Proposed value                                                                                                                                                  | Tag                                         | Basis                                                                                              |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `hook_length`                 | 2.38 mm (SD 0.20, range 1.86–2.92), along the partition from 0° to its basal tip                                                                                | sourced                                     | Agrawal 2026, n = 100                                                                              |
| `hook_start` (angular extent) | ≈ −30°: 2.38 mm laid along the partition at the model's radius at 0° (≈4.5–4.8 mm; 2.38 / 4.6 rad ≈ 30°)                                                        | illustrative                                | Derived; no measured angle exists                                                                  |
| `hook_straightening`          | Radius of curvature grows towards the basal tip (e.g. ×1.5 at the tip). The hook "opens out" towards the vestibule instead of continuing the logarithmic spiral | illustrative                                | No human radius of curvature found; Pietsch 2017: the base departs most from a log spiral          |
| `hook_rise`                   | 0 mm (continue the basal turn's height, slope continuous at 0°)                                                                                                 | illustrative                                | No out-of-plane measurement found; sign varies apical to 0° (Avci 2014, Pietsch 2017)              |
| `hook_partition_twist`        | ≈26° rotation of the partition about the canal's centre line, spread from the basal tip to ≈90°, steepest at the window                                         | qualitative                                 | Gibson 2012 (n = 20, MRI); direction in the cochlear frame unverified                              |
| `duct_start`                  | From 3° to the hook's basal tip (`hook_start` plus a small end-cap margin)                                                                                      | qualitative                                 | The basilar membrane, and with it the organ of Corti, extends 2.38 mm basal to 0° (Agrawal 2026)   |
| Scala tympani in the hook     | Ends at the round window. From 0° to the window's basal edge its height tapers to the membrane; no extension beyond                                             | qualitative                                 | The ST is closed by the membrane (Verbist 2010; Li 2007; Takahashi 1990); taper shape illustrative |
| Scala vestibuli in the hook   | Continues to the hook's tip and opens towards the vestibule (not modelled), as now                                                                              | illustrative                                | Vestibule out of scope (cochlea-model.md)                                                          |
| `round_window_long_axis`      | 2.20 mm (SD 0.21)                                                                                                                                               | sourced                                     | Agrawal 2026                                                                                       |
| `round_window_short_axis`     | 1.64 mm (SD 0.18)                                                                                                                                               | sourced                                     | Agrawal 2026                                                                                       |
| `round_window_centre`         | 0° (by definition); replaces `round_window_start` −2° and `round_window_end` −0.6°                                                                              | sourced (convention)                        | Verbist 2010                                                                                       |
| `round_window_tilt`           | 28° between the membrane's best-fit plane and the ST centre line's tangent at 0°                                                                                | sourced                                     | Anschuetz 2019, 3D CT, SD 10.9°, n = 28                                                            |
| Tilt direction                | Membrane faces outwards and downwards from the basal turn, its long axis roughly along the canal                                                                | illustrative                                | Direction only in a figure; "larger anteroposteriorly" (Agrawal 2026) is a head-frame statement    |
| `round_window_saddle`         | Saddle-shaped surface, depth ≈10 % of the short axis, inflection along the short axis                                                                           | qualitative (shape), illustrative (depth)   | Atturo 2014; Nomura 2019; Okuno 1988                                                               |
| Position under the partition  | Window's superior margin ≈0.6 mm below the basilar membrane, lateral margin ≈1.2 mm                                                                             | sourced (small n)                           | Takahashi & Sando 1990, n = 6, abstract                                                            |
| Crista fenestrae (optional)   | Low bony ridge along the window's anteroinferior margin, narrowing the opening into the ST                                                                      | qualitative (position), illustrative (size) | Cornwall 2021; Atturo 2014                                                                         |
| Round window niche            | Not modelled (middle ear). If ever added: niche posteroinferior to the window, ≈2–3 mm across                                                                   | illustrative                                | Takahashi 1989; Shakeel 2015 (small n)                                                             |
| `capsule_basal_cut`           | Move from −5° to beyond the hook's basal tip so the capsule encloses the hook; the vestibule side stays cut                                                     | illustrative                                | Follows from the hook                                                                              |

Other notes for the implementer:

- **Keep the Greenwood overlay consistent.** The model maps Greenwood onto the partition's
  length. Adding 2.38 mm basal to 0° lengthens the partition by ≈7 %. Either map over the whole
  length, hook included (as Agrawal 2026 and Helpard 2021 recommend for tonotopy), or state
  that the overlay starts at 0°. Agrawal 2026's Table 6 (8000 Hz at a mean 52°, 125 Hz at
  749°) can serve as a check.
- **Ganglion.** The spiral ganglion's extent (720°, Li 2021) is measured from 0°. Leave
  `ganglion_start` alone; nothing found puts ganglion cells in the hook.
- **Info panel.** Suggested text for the round window: "A thin, saddle-shaped membrane about
  2.2 × 1.6 mm that closes the scala tympani at the base of the cochlea, facing the middle
  ear. It lies obliquely, about 28° to the canal, not across it. Angles in the cochlea are
  measured from its centre (0°). The basilar membrane continues about 2.4 mm beyond it into the
  hook." Mark the hook's shape as illustrative in `geometry.status`.
- **Document in cochlea-model.md.** The hook's angle, curvature and rise are illustrative; its
  length is sourced. The window's size and tilt are sourced, the tilt's direction is not. The
  niche and vestibule are still omitted.

## References (verified this time)

Proposed new entries for `docs/science/references.md` and `src/content/references.ts`. Each
was confirmed on its PubMed record (MEDLINE format), with DOI and PMID as the record lists
them; Atturo 2014 (RW), Helpard 2021 and Agrawal 2026 were also checked on Crossref.

Core (used for model values):

- **anschuetz2019**: Anschuetz L, Alicandri-Ciufelli M, Wimmer W, Bonali M, Caversaccio M,
  Presutti L. The endoscopic anatomy of the cochlear hook region and fustis: surgical
  implications. Acta Otorhinolaryngol Ital 2019;39(5):353–357. doi:10.14639/0392-100X-2388.
  PMID 31708582, PMC6843579. Used for: round window plane at 28.2 ± 10.9° (CT, n = 28) and
  25.9 ± 5.6° (endoscopic, n = 32) to the scala tympani's centre line. Verified:
  values-from-full-text.
- **atturo2014rw**: Atturo F, Barbara M, Rask-Andersen H. Is the human round window really
  round? An anatomic study with surgical implications. Otol Neurotol 2014;35(8):1354–1360.
  doi:10.1097/MAO.0000000000000332. PMID 24608377. Used for: saddle-shaped, ovoid, fan-shaped
  membrane; diameters 1.90 / 1.54 mm; crista fenestrae "doorstep". Verified:
  values-from-abstract.
- **helpard2021**: Helpard L, Li H, Rohani SA, Rask-Andersen H, Ladak HM, Agrawal S.
  Three-dimensional modeling and measurement of the human cochlear hook region: considerations
  for tonotopic mapping. Otol Neurotol 2021;42(6):e658–e665. doi:10.1097/MAO.0000000000003065.
  PMID 34111048. Used for: hook length (duct lengths 34.68 vs 33.03 mm, n = 10); a 3D
  polynomial hook model exists. Verified: values-from-abstract.
- **okuno1988**: Okuno H, Sando I. Anatomy of the round window. A histopathological study with
  a graphic reconstruction method. Acta Otolaryngol 1988;106(1–2):55–63.
  doi:10.3109/00016488809107371. PMID 3421099. Used for: fan shape, horizontal (3/7) and
  vertical (4/7) parts, area ≈2.29 mm². Verified: values-from-abstract.
- **takahashi1990**: Takahashi H, Sando I. Computer-aided 3-D temporal bone anatomy for
  cochlear implant surgery. Laryngoscope 1990;100(4):417–421.
  doi:10.1288/00005537-199004000-00017. PMID 2319894. Used for: basilar membrane 0.58 ± 0.10 mm
  from the window's superior margin, 1.23 ± 0.12 mm from its lateral margin (n = 6). Verified:
  values-from-abstract.
- **gibson2012**: Gibson D, Gluth MB, Whyte A, Atlas MD. Rotation of the osseous spiral lamina
  from the hook region along the basal turn of the cochlea: results of a magnetic resonance
  image anatomical study using high-resolution DRIVE sequences. Surg Radiol Anat
  2012;34(8):781–785. doi:10.1007/s00276-011-0896-5. PMID 22120898. Used for: lamina rotation
  25.95°, 1–7 mm from the window (n = 20). Verified: values-from-abstract.
- **cornwall2021**: Cornwall HL, Marway PS, Bance M. A micro-computed tomography study of
  round window anatomy and implications for atraumatic cochlear implant insertion. Otol
  Neurotol 2021;42(2):327–334. doi:10.1097/MAO.0000000000002924. PMID 33290359. Used for:
  crista fenestrae at the anteroinferior margin; short diameter 1.30 mm (n = 14). Verified:
  values-from-abstract.
- **agrawal2026** (already listed): extend "Used for" with hook length 2.38 ± 0.20 mm and round
  window diameters 2.20 ± 0.21 × 1.64 ± 0.18 mm (n = 100). Verified: values-from-full-text.
- **verbist2010** (already listed): can be upgraded. Author list confirmed on PubMed (Verbist
  BM, Skinner MW, Cohen LT, Leake PA, James C, Boëx C, Holden TA, Finley CC, Roland PS, Roland
  JT Jr, Haller M, Patrick JF, Jolly CN, Faltys MA, Briaire JJ, Frijns JH). PMID 20147866,
  PMC2945386. Full text read through OAI: 0° at the round window centre, z origin at the
  helicotrema, sign by ear. Verified: values-from-full-text.

Supporting (context, qualitative statements or cross-checks):

- **pietsch2017**: Pietsch M, Aguirre Dávila L, Erfurt P, Avci E, Lenarz T, Kral A. Spiral
  form of the human cochlea results from spatial constraints. Sci Rep 2017;7(1):7500.
  doi:10.1038/s41598-017-07795-4. PMID 28790422, PMC5548794. Rollercoaster profile in about
  half of 108 cochleae; departure from a log spiral largest at 0–90°. Verified:
  values-from-full-text. (A publisher correction exists, PMID 29717182.)
- **marx2025**: Marx M, Nieto P, Sagot O, de Bonnecaze G, Gallois Y. Round window niche and
  membrane dimensions: a systematic review. Audiol Res 2025;15(4):90.
  doi:10.3390/audiolres15040090. PMID 40863016, PMC12382609. Spread of reported sizes; conical
  membrane. Verified: values-from-full-text.
- **kerkhofs2022**: Kerkhofs L, Starovoyt A, Wouters J, Putzeys T, Verhaert N. Optical
  coherence tomography-based atlas of the human cochlear hook region. J Clin Med
  2022;12(1):238. doi:10.3390/jcm12010238. PMID 36615042, PMC9820872. Hook "individually highly
  variable". Verified: values-from-full-text (no dimensions used).
- **atturo2014hook**: Atturo F, Barbara M, Rask-Andersen H. On the anatomy of the 'hook' region
  of the human cochlea and how it relates to cochlear implantation. Audiol Neurootol
  2014;19(6):378–385. doi:10.1159/000365585. PMID 25377867. Large hook variation (23 bones).
  Verified: values-from-abstract (no number in the abstract).
- **roland2007**: Roland PS, Wright CG, Isaacson B. Cochlear implant electrode insertion: the
  round window revisited. Laryngoscope 2007;117(8):1397–1402. doi:10.1097/MLG.0b013e318064e891.
  PMID 17585282. Vertical segment's opening 0.8–1.75 mm² (n = 15). Verified:
  values-from-abstract.
- **li2007**: Li PM, Wang H, Northrop C, Merchant SN, Nadol JB Jr. Anatomy of the round window
  and hook region of the cochlea with implications for cochlear implantation and other
  endocochlear surgical procedures. Otol Neurotol 2007;28(5):641–648.
  doi:10.1097/mao.0b013e3180577949. PMID 17667773, PMC2556227. Anteroinferior margin safe for a
  cochleostomy (one bone). Verified: values-from-abstract (OAI did not serve the full text).
- **nomura2019**: Nomura Y, Tanaka T, Kobayashi H, Kimura Y, Soejima Y, Sawabe M. A
  3-dimensional model of the human round window membrane. Ann Otol Rhinol Laryngol
  2019;128(6 suppl):103S–110S. doi:10.1177/0003489419833406. PMID 31092039. Elliptic,
  saddle-shaped (one specimen). Verified: values-from-abstract.
- Optional, only if the niche is ever modelled: Takahashi H, Sando I, Takagi A. Computer-aided
  three-dimensional reconstruction and measurement of the round window niche. Laryngoscope
  1989;99(5):505–509. doi:10.1288/00005537-198905000-00008. PMID 2709939 (values-from-abstract).
  Shakeel M, Spielmann PM, Jones SE, Hussain SS. Direct measurement of the round window niche
  dimensions using a 3-dimensional moulding technique — a human cadaveric temporal bone study.
  Clin Otolaryngol 2015;40(6):657–661. doi:10.1111/coa.12438. PMID 25891637
  (values-from-abstract). Rau TS, Kreul D, Lexow J, Hügl S, Zuniga MG, Lenarz T, Majdani O.
  Characterizing the size of the target region for atraumatic opening of the cochlea through
  the facial recess. Comput Med Imaging Graph 2019;77:101655.
  doi:10.1016/j.compmedimag.2019.101655. PMID 31539862 (values-from-abstract). Breinbauer HA,
  Praetorius M. Variability of an ideal insertion vector for cochlear implantation. Otol
  Neurotol 2015;36(4):610–617. doi:10.1097/MAO.0000000000000719. PMID 25634464
  (values-from-abstract). Lüers JC, Hüttenbrink KB, Beutner D. Surgical anatomy of the round
  window — implications for cochlear implantation. Clin Otolaryngol 2018;43(2):417–424.
  doi:10.1111/coa.13048. PMID 29240305 (values-from-abstract, review).

## Unverified

- The hook's angular extent, radius of curvature, and rise or tilt out of the basal turn's
  plane in humans. Helpard 2021's polynomial coefficients would supply its shape; the full text
  was not reachable.
- The direction of the round window's 28° tilt in the cochlear frame (Anschuetz 2019, Fig. 3
  only).
- How the scala tympani's cross-section changes between 0° and the window's basal edge.
- Su et al. 1982 (Laryngoscope 92(5):483–486, doi:10.1288/00005537-198205000-00003, PMID
  7078322): its PubMed record has no abstract. The 1.65 mm and 1.34 mm values and n = 549 come
  from Anschuetz 2019's citation only.
- The model's current statement that at the round window the scala tympani is "an oval with a
  vertical long axis" (scala-cross-sections.md, from Avci 2014) was not found in Avci's text
  this time. It may be in a figure. Recheck before the hook's cross-sections build on it.
- Atturo 2014 (RW)'s n = 30 and Shakeel 2015's n = 14 come from Marx 2025's table; their own
  abstracts do not state n.
