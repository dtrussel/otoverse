# Research: scala cross-sections along the spiral

Date: 2026-12-19. Purpose: support replacing the model's idealised canal cross-section (an
ellipse split at the partition, constant aspect ratio 0.85, half-width 0.95 → 0.45 mm) with
anatomical, research-informed scala outlines that vary along the spiral. Conventions follow
[references.md](../references.md), [cochlea-model.md](../cochlea-model.md) and
[spiral-ganglion-and-nerve.md](./spiral-ganglion-and-nerve.md). Angles are measured from the round
window (0°) about the modiolar axis, as in Verbist et al. 2010, unless a row says otherwise.
Parameter names match `tools/assets/cochlea/params.py`.

## Summary

- **Access.** Same routes as the earlier notes: PubMed in MEDLINE format with `curl` (paced for
  its reCAPTCHA and browser check), full texts only through PMC's OAI-PMH service for
  open-access articles. Wysocki 1999, Thorne 1999, Biedron 2010, Zrunek 1980/1981, Braun 2012,
  Schurzig 2021, Micuda 2024 and Raufer 2020 were read as abstracts only. All data are **human**
  unless marked otherwise.
- **The key source is new and large: Agrawal et al. 2026** (J Anat, 100 human temporal bones,
  synchrotron phase-contrast imaging at 9 µm, mid-modiolar slices every 1°, full text read). It
  gives, per angle, the area, long-axis width and largest inscribed circle of the **scala
  tympani (ST)** and of the **scala vestibuli and media together (SVM)**. The scala media was
  not separated. Means ± SD:

  | Angle | ST area (mm²) | SVM area (mm²) | SVM / ST | ST width (mm) | SVM width (mm) | ST circle Ø (mm) | SVM circle Ø (mm) |
  | ----- | ------------- | -------------- | -------- | ------------- | -------------- | ---------------- | ----------------- |
  | 180°  | 1.35 ± 0.23   | 1.19 ± 0.22    | 0.88     | 1.69 ± 0.14   | 1.63 ± 0.16    | 0.92 ± 0.11      | 0.89 ± 0.09       |
  | 360°  | 1.01 ± 0.14   | 1.24 ± 0.25    | 1.23     | 1.43 ± 0.11   | 1.58 ± 0.20    | 0.89 ± 0.09      | 0.93 ± 0.13       |
  | 540°  | 0.73 ± 0.13   | 1.07 ± 0.21    | 1.47     | 1.40 ± 0.14   | 1.44 ± 0.18    | 0.71 ± 0.08      | 0.86 ± 0.11       |
  | 720°  | 0.68 ± 0.14   | 0.88 ± 0.17    | 1.29     | 1.58 ± 0.17   | 1.44 ± 0.16    | 0.60 ± 0.08      | 0.75 ± 0.08       |

  The ratio column is ours (area ÷ area).

  - Volumes: ST **33.0 ± 5.3 mm³**, SVM **30.7 ± 4.7 mm³**. The largest cochleae had up to
    **1.9×** the volume of the smallest.
  - The authors' reading: the scalae change "from more circular at the base to more ovoid or
    triangular in the apex". ST area fell 50 % from 180° to 720°, SVM area only 26 %.

- **The scala tympani is larger at the base, the scala vestibuli (with media) from the second
  half of the first turn onwards.** The crossover lies between 180° and 360° (Agrawal 2026).
  Wysocki 1999 (25 bones, latex casts, abstract) agrees for the upper coil: the vestibular
  scala "is less prominent than the tympanic scala in the basic and middle coil" and has
  "greater dimensions" in the upper coil. The middle coil is where the two sources differ;
  Agrawal's SVM includes the scala media.
- **ST shape (Avci et al. 2014, 16 bones, micro-CT, full text).**
  - At the round window the ST is an oval with a **vertical** long axis. Within about 30° it
    becomes an oval with a **horizontal** long axis. Its area peaks at **2.3 mm²** within the
    first 20°, then falls to **0.6 mm²** by the end of the second turn.
  - Heights 0.2 mm from the modiolar wall, at the centre, and 0.2 mm from the lateral wall,
    round window → end of the second turn: modiolar **0.82 → 0.72 mm**, central **1.63 → 0.65
    mm**, lateral **0.86 → 0.35 mm**. The central height is the largest, the lateral height
    drops after **450°**: the ST "flattens" towards the lateral wall.
  - So the apical ST is a **wedge, deepest next to the modiolus and shallow laterally**. A
    "flatter floor" is not what the data show. What they show is a scala wider than it is tall
    (width 1.4–1.7 mm, inscribed circle ≤ 0.92 mm beyond 180°) whose lateral part gets shallow.
  - The ST narrows by **≈0.3 mm** over the ascending part of the basal turn, and there the
    osseous spiral lamina shifts towards the ST (Biedron et al. 2010, abstract). Avci's largest
    inscribed circle fell by 0.25 mm between 60° and 180°.
- **Basilar membrane width: 0.13–0.14 mm at the base to 0.42 mm at the apex** (Liu et al.
  2015, one specimen, full text). Its share of the ST width rose from 11 % to 73–80 %.
  - Raufer et al. 2020 (abstract): the BM and the soft-tissue "bridge" between it and the lamina
    have **similar widths that increase linearly** towards the apex. The osseous spiral lamina
    gets narrower, so the **total partition width is roughly constant**.
  - The model's BM is **≈0.85 mm at the base and narrows apically**. That is about 6× too wide
    at the base and the wrong trend.
- **Osseous spiral lamina: thickness ≈0.1 mm** throughout, width decreasing from about
  **1.8 mm at the base to 0.2 mm at 720°** (Bom Braga et al. 2023, 3 bones, full text). The
  1.8 mm is larger than the canal widths above, so use the trend, not that number.
- **Not found: scala media area, the angle of Reissner's membrane, and the scala vestibuli's
  shape** (beyond "ovoid or triangular in the apex"). Keep them `illustrative`.
- **Recommendation in one line:** drive the outlines from the per-angle **areas** (sourced) and
  **widths** (qualitative). Make the base-to-apex **shape change** qualitative. Make the shape
  exponents, the scala media and Reissner's angle illustrative. Proposed numbers are under
  [Proposed outlines](#proposed-outlines).
- **The model today, for comparison.** At 180/360/540/720°, each half-ellipse covers 0.97, 0.76,
  0.58 and 0.42 mm². That is 72–62 % of the measured ST and 82–48 % of the measured SVM. The
  canal is 1.71 → 1.12 mm wide, against a measured 1.4–1.7 mm. Each half of the canal holds
  ≈26 mm³, against 31–33 mm³ measured. The canal is too small apically, and its upper half is
  too small from the middle turn on.

## Verification levels used here

As in [lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md):

- `bibliographic`: title, journal, year, volume and pages confirmed on the PubMed record.
- `values-from-abstract`: in addition, the value or statement was read in the abstract on the
  PubMed record.
- `values-from-full-text`: the value or statement was read in the open-access full text, served
  by PMC's OAI-PMH service.
- `unverified`: standard anatomy or a commonplace that we did not find in a source we opened.

"Derived" in a row means we computed it from sourced values. The derivation is ours, not the
paper's.

## Findings

### Areas, widths and volumes along the spiral

| #   | Claim                                                                                                                                                                                                                                                                                                                                                | Source                                    | Verification                     |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- | -------------------------------- |
| A1  | **100 bones** (38 male, 54 female, 8 unknown; aged 50–97), SR-PCI at 9 µm. ST and combined SVM segmented. Mid-modiolar slices every 1°; per slice the area (pixel count), the long-axis width ("total span of the … long axes"), the tilt of the long axis, and the largest inscribed circle. 0° is the plane through the centre of the round window | Agrawal et al. 2026                       | values-from-full-text            |
| A2  | Per-angle means at 180/360/540/720°: see the table in the Summary (Table 7 of the paper, with 95 % CI and range)                                                                                                                                                                                                                                     | Agrawal et al. 2026                       | values-from-full-text            |
| A3  | ST volume 33.01 ± 5.26 mm³ (21.72–45.53); SVM 30.74 ± 4.67 mm³ (21.23–43.75). Larger in males (ST 35.98, SVM 33.26 mm³) than in females (31.35, 29.34 mm³); no left/right difference                                                                                                                                                                 | Agrawal et al. 2026                       | values-from-full-text            |
| A4  | Base to apex, the scalae change "from more circular at the base to more ovoid or triangular in the apex". ST area −50 % from 180° to 720°, SVM area −26 %                                                                                                                                                                                            | Agrawal et al. 2026 (discussion)          | values-from-full-text            |
| A5  | Some specimens had an SVM inscribed circle smaller than the ST's. SVM measurements varied more (SD 14 % of the mean inscribed circle at 360°)                                                                                                                                                                                                        | Agrawal et al. 2026                       | values-from-full-text            |
| A6  | Mean bony height of the cochlea 4.12 ± 0.26 mm (3.52–4.62); A-value 9.17 ± 0.39 mm; lateral-wall length 41.58 ± 2.19 mm (13.76 mm at 180°, 22.80 at 360°, 29.43 at 540°, 35.08 at 720°)                                                                                                                                                              | Agrawal et al. 2026                       | values-from-full-text            |
| A7  | **ST, 16 bones, micro-CT:** sectional area peaks at **2.3 mm²** within the first 20° and falls to **0.6 mm²** by the end of the second turn. Between-specimen variability of the area 14–24 %                                                                                                                                                        | Avci et al. 2014                          | values-from-full-text            |
| A8  | **25 bones, latex casts cut in 1 mm segments:** height and width of SV and ST measured (values only in diagrams). The SV is smaller than the ST in the basal and middle coil and larger in the upper coil. The two scalae "present alternate dominance in their width and height"                                                                    | Wysocki 1999                              | values-from-abstract (no number) |
| A9  | Same method in cat, dog, cattle and macaque: the dominance alternates two to five times along the length. **Animal**                                                                                                                                                                                                                                 | Wysocki 2001                              | values-from-abstract             |
| A10 | Resin casts, 8 (ST) and 7 (SV) places over 1¾ turns: height and width "do not decrease continuously but show enlargements in some places". The sectional areas of both scalae show the same                                                                                                                                                          | Zrunek et al. 1980; Zrunek & Lischka 1981 | values-from-abstract (no number) |
| A11 | ST and SV of 15 fresh bones, micro-CT. The greatest variability is in the round-window region (basal 45°), in the ST's cross-sectional size and its orientation relative to the SV, which are correlated. The ST height "changes substantially" with angle and with distance from the lateral wall                                                   | Schurzig et al. 2021                      | values-from-abstract (no number) |
| A12 | Cross-sectional area and volume of the human fluid spaces from MR microscopy (25 µm voxels). In the human specimen Reissner's membrane "was not consistently resolved", so the scala media was not separated. Values are in the paper, not the abstract                                                                                              | Thorne et al. 1999                        | values-from-abstract (no number) |
| A13 | Scala media cross-sectional area in humans                                                                                                                                                                                                                                                                                                           | Not found                                 | **unverified (no value)**        |

Derived (ours) from A2: the **mean height** (area ÷ width) is 0.80, 0.71, 0.52 and 0.43 mm for
the ST, and 0.73, 0.78, 0.74 and 0.61 mm for the SVM, at 180/360/540/720°. The ST's share of
the summed mean heights, roughly where the partition sits, is **0.52, 0.48, 0.41, 0.41**. The
partition moves down relative to the canal from base to apex. The "width" is the long-axis span,
which is tilted. The radial width is at most that.

### Scala tympani shape

| #   | Claim                                                                                                                                                                                                                                                                                                                                                         | Source              | Verification          |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | --------------------- |
| T1  | Heights 0.2 mm from the modiolar wall, at the centre, and 0.2 mm from the lateral wall. Round window → end of second turn: modiolar 0.82 ± 0.09 → 0.72 ± 0.11 mm; central 1.63 ± 0.18 → 0.65 ± 0.14 mm; lateral 0.86 ± 0.23 → 0.35 ± 0.09 mm. The central height is significantly larger than the other two (p < 0.01)                                        | Avci et al. 2014    | values-from-full-text |
| T2  | Course of the heights: the central height falls over the first 130°, stays flat from 130° to 380°, rises slightly near 410–460°, then falls. The lateral height falls from 20° to 60°, stays flat to 450°, then "decreased considerably". The modiolar height is nearly constant beyond 180°. At 600–720° the mean modiolar height exceeds the central height | Avci et al. 2014    | values-from-full-text |
| T3  | "Due to flattening of the ST shape at around the 450° position, the height decreased toward the lateral wall"                                                                                                                                                                                                                                                 | Avci et al. 2014    | values-from-full-text |
| T4  | "The ST has an initial oval shape at the beginning of the RW, with the long axis in the vertical direction. This initial shape changes to an oval shape, with the long axis in the horizontal direction" within the first 30°                                                                                                                                 | Avci et al. 2014    | values-from-full-text |
| T5  | The largest inscribed circle fills on average 82 % (55–95 %) of the sectional area. It decreased by 0.25 mm between 60° and 180° and again beyond 450°. Its relative SD between specimens was 9–15 %                                                                                                                                                          | Avci et al. 2014    | values-from-full-text |
| T6  | The ST's vertical course shows dips, jumps and peaks. Vertical jumps lie at 450–500°, where the first and second turns come close and the ST "appears to be deflected upward"                                                                                                                                                                                 | Avci et al. 2014    | values-from-full-text |
| T7  | The ST diameter decreases by ≈300 µm over the ascending part of the basal turn, more than a linear decrease would give (p ≤ 0.001). This goes with a shift of the osseous spiral lamina towards the ST and a narrowing of the bony capsule                                                                                                                    | Biedron et al. 2010 | values-from-abstract  |
| T8  | In 35 unimplanted bones (SR-PCI, every 5°), ST diameter and area decrease from base to apex. Even the smallest ST fits a 0.4 mm electrode up to 720°                                                                                                                                                                                                          | Micuda et al. 2024  | values-from-abstract  |

### Scala vestibuli, scala media and Reissner's membrane

| #   | Claim                                                                                                      | Source                                                                  | Verification                       |
| --- | ---------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | ---------------------------------- |
| V1  | SVM larger than ST from 360° on (area ratio 1.23–1.47), smaller at 180° (0.88)                             | Agrawal et al. 2026                                                     | derived from values-from-full-text |
| V2  | SR-PCI resolves Reissner's membrane, the basilar membrane and the spiral ligament in human bones           | Agrawal et al. 2018 (secondary spiral lamina)                           | values-from-full-text              |
| V3  | The SV is "rounded-triangular"                                                                             | Not found. Only A4's "ovoid or triangular in the apex", for both scalae | **unverified**                     |
| V4  | Angle of Reissner's membrane to the basilar membrane; position of its lateral attachment; scala media size | Not found                                                               | **unverified (no value)**          |

### Cochlear partition: basilar membrane and osseous spiral lamina

| #   | Claim                                                                                                                                                                                                                                                                                                                                                         | Source                | Verification          |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- | --------------------- |
| P1  | **One mid-aged woman with normal hearing**, SEM of a mid-modiolar half: BM width (tympanic lip to basilar crest) lower basal 144.5, upper basal 213.5, lower middle 231, upper middle 281.5, lower apical 352, apex 418 µm. ST width (same specimen) 1.29, 1.25, 0.72, 0.70, 0.44, 0.57 mm; BM/ST 11.2 → 80.0 % / 73.3 %. The text gives "126 μm at the base" | Liu et al. 2015       | values-from-full-text |
| P2  | The BM's width increases and its thickness decreases towards the apex (mean thickness 0.55–1.16 µm)                                                                                                                                                                                                                                                           | Liu et al. 2015       | values-from-full-text |
| P3  | The bridge (soft tissue between the osseous spiral lamina and the BM) and the BM have **similar widths that increase linearly** from base to apex. The OSL width decreases, so the **total partition width is approximately constant**                                                                                                                        | Raufer et al. 2020    | values-from-full-text |
| P4  | **3 bones** (one otosclerotic), micro-CT 2.5–14 µm: OSL thickness constant at **≈0.1 mm** (≈20 % lower near 360°); OSL width from **≈1.8 mm at the base to 0.2 mm at 720°**. Its two plates are porous, joined by bony pillars                                                                                                                                | Bom Braga et al. 2023 | values-from-full-text |
| P5  | The OSL and the **basilar crest** form a "hammock" that supports the BM. Radially, the BM runs from the spiral limbus "to the narrowing wedge of the BC at the lateral wall". In humans a secondary spiral lamina exists only near the round window (16 bones)                                                                                                | Agrawal et al. 2018   | values-from-full-text |

P5 verifies the term "basilar crest", left unverified as L9 in
[lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md).

The 1.8 mm basal OSL width in P4 exceeds the canal widths in A2. The paper measured "along the
reference axis" from the helicotrema, and the basal values may include the hook. Use only its
trend.

### Variability

| #   | Claim                                                                                                                    | Source              | Verification          |
| --- | ------------------------------------------------------------------------------------------------------------------------ | ------------------- | --------------------- |
| X1  | Per-angle SDs are 14–21 % of the mean area. Example: ST area at 180° ranges 0.90–2.01 mm². Scala volumes vary up to 1.9× | Agrawal et al. 2026 | values-from-full-text |
| X2  | Number of turns 2.64 ± 0.17 (2.39–2.84). "The individual cochleae are not simply scaled versions of the same blueprint"  | Avci et al. 2014    | values-from-full-text |
| X3  | The positions of the ST's minima and maxima also vary between individuals (T5)                                           | Avci et al. 2014    | values-from-full-text |

## Proposed outlines

What is **measured** (Agrawal 2026 unless noted):

- the per-angle areas of the ST and the SVM;
- the long-axis widths;
- the inscribed circles, which are a lower bound on each scala's height and width;
- the ST's modiolar, central and lateral heights (Avci 2014);
- the BM width (one specimen) and its trend.

Everything else below is **our choice**.

Keyframes at 0°, 180°, 360°, 540°, 720° and the apex (929°), interpolated smoothly in angle:

| Quantity                                     | 0°                 | 180° | 360° | 540° | 720° | Apex         | Tag          | Basis                                                                                                                                                                   |
| -------------------------------------------- | ------------------ | ---- | ---- | ---- | ---- | ------------ | ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ST area (mm²)                                | 2.0 (2.3 near 20°) | 1.35 | 1.01 | 0.73 | 0.68 | ≈0.5         | sourced      | A2 at 180–720°; A7 for the basal peak. The 0° and apex values are illustrative                                                                                          |
| SV + SM area (mm²)                           | ≈1.2               | 1.19 | 1.24 | 1.07 | 0.88 | ≈0.6         | sourced      | A2 at 180–720°; 0° and apex illustrative (no data below 180° or beyond 720°)                                                                                            |
| Canal width (mm)                             | 1.75               | 1.7  | 1.6  | 1.45 | 1.45 | room-limited | qualitative  | Larger of the two long-axis widths (A2), rounded. Radial width ≤ long-axis width. Keep the existing cap by the lateral radius near the apex                             |
| ST height, centre (mm)                       | 1.3                | 0.97 | 0.93 | 0.75 | 0.63 | ≈0.5         | qualitative  | ≈1.05 × the ST inscribed circle (A2), our factor; matches Avci's 0.65 mm at the end of the second turn (T1). 0° is a compromise with Avci's 1.63 mm at the round window |
| ST lateral depth ÷ modiolar depth            | 1.0                | 1.0  | 1.0  | 0.8  | 0.5  | 0.5          | qualitative  | Avci: 0.86/0.82 at the round window, 0.35/0.72 ≈ 0.49 by the end of the second turn, with the drop after 450° (T1–T3)                                                   |
| ST fill (area ÷ width × centre height)       | —                  | 0.82 | 0.76 | 0.70 | 0.68 | ≈0.68        | qualitative  | Derived from the three rows above. Above π/4 = a fuller than elliptical, rounded-box ST; below it, a wedge                                                              |
| Fraction of canal height below the partition | 0.55               | 0.52 | 0.48 | 0.41 | 0.41 | 0.41         | qualitative  | Derived mean heights (A1–A2 note). The partition sits lower in the canal apically                                                                                       |
| BM width (mm)                                | 0.13               | 0.15 | 0.23 | 0.28 | 0.35 | 0.42         | qualitative  | Liu 2015 (P1, one specimen), mapped by its turn labels; trend confirmed by Raufer 2020 (P3)                                                                             |
| Bridge width (mm), optional                  | = BM width         |      |      |      |      |              | qualitative  | P3: "similar widths". Could be drawn as part of the BM or limbus, or left out                                                                                           |
| OSL thickness (mm)                           | 0.1                |      |      |      |      |              | sourced      | P4 (3 bones). The model's `partition_thickness` (0.04 mm) could stay for the BM only                                                                                    |
| Reissner's angle to the BM                   | 40°                |      |      |      |      | 30°          | illustrative | Not found (V4). Chosen so that the SM is a triangle and the SV looks rounded-triangular                                                                                 |
| SM share of the SV + SM area                 | ≈15 %              |      |      |      |      | ≈20 %        | illustrative | Not found (A12, A13). Pick it with Reissner's angle so that the SV area is what remains                                                                                 |

Shapes in the model's terms (section coordinates: _u_ radial, outward; _v_ axial, upward; the
partition at _v_ = 0):

- **Scala tympani.** Roof is the partition (OSL medially, then bridge and BM). Floor: a depth
  profile _d(u)_ from the modiolar to the lateral wall, scaled to the ST height above. At the base
  use a symmetric superellipse, exponent ≈2.3 (fill ≈0.82). Beyond 450°, tilt the floor so that
  the lateral depth falls to about half the modiolar depth, giving a wedge that is deepest next to
  the modiolus. Pick the exponent per keyframe so that the drawn area matches the sourced area to
  within its SD. The first 30° can stay simple. The real ST there is a vertical oval
  (T4), but the hook is not modelled.
- **Scala vestibuli + media.** The upper wall is a dome (superellipse, exponent ≈2) of the height
  needed to reach the sourced SVM area. Reissner's membrane runs straight from the limbus lip up
  to the lateral wall at the chosen angle. The SM is the triangle below it. The SV above it reads
  rounded-triangular because the membrane cuts off its lower lateral corner.
- **Basilar membrane and osseous spiral lamina.** Set the BM width in millimetres, not as a share
  of the canal. The OSL fills the rest of the partition from the modiolar wall to the bridge.
  With the widths above, the OSL's share of the canal width is ≈0.8 at the base and ≈0.45 at
  720°. That replaces `osl_fraction_base`/`_apex` (0.55 → 0.25), which put a ≈0.85 mm BM at the
  base.
- **Checks a generator test could make.** At 180/360/540/720° the drawn ST and SV + SM areas
  should lie within ±1 SD of A2. The SV + SM area should exceed the ST area from 360° on. Each
  scala's volume should lie within the range in A3 (21.7–45.5 mm³ for ST).

Vertical room: with these heights the canal at 180° is ≈1.9 mm tall (ST 0.97 + SVM ≈0.9),
against 1.45 mm today. Turns stacked in a mid-modiolar section must still fit a cochlear height
of about 4.1 mm (A6). The heights may need trimming, or the scalae tilting (A1 measures a tilt),
to fit. Trim the heights, not the areas.

## Suggested parameter tags

| Parameter (new or changed)                         | Tag                 | Note                                                                                                                                  |
| -------------------------------------------------- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `st_area_*`, `svm_area_*` keyframes                | sourced             | Agrawal 2026 means at 180–720°; Avci 2014 basal peak. Basal and apical end values are illustrative extrapolations: say so in the note |
| Canal width keyframes                              | qualitative         | Long-axis widths, interpreted as radial width                                                                                         |
| ST height, lateral/modiolar ratio, partition level | qualitative         | Derived from sourced measurements with our own factors                                                                                |
| Shape exponents (fill)                             | illustrative        | Fitted so the areas come out right                                                                                                    |
| `bm_width_base` / `_apex` (0.15 / 0.42 mm)         | qualitative         | One specimen (Liu 2015); trend confirmed by Raufer 2020                                                                               |
| OSL thickness 0.1 mm                               | sourced             | Bom Braga 2023, 3 bones; say "n = 3" in the note                                                                                      |
| Reissner's angle, SM share                         | illustrative        | No human value found                                                                                                                  |
| `geometry.status` of ST and SV                     | `research-informed` | Once the drawn areas match A2. The SM, Reissner's membrane, the BM and the OSL stay `illustrative`                                    |

## References

All confirmed on their PubMed records (MEDLINE format: authors, title, journal, year, volume,
issue, pages, DOI, PMID, PMCID).

| Id           | Citation                                                                                                                                                                                                                                                                                                                                            | Use                                                          | Verified                         |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ | -------------------------------- |
| agrawal2026  | Agrawal SK, Li H, Spedaliere C, Rask-Andersen H, Ladak HM. _The cochlear morphometry compendium: High-resolution synchrotron measurements and normative reference values._ J Anat 2026;249(6):1290–1308. doi:10.1111/joa.70175. PMID 42121315, PMC13398783                                                                                          | Per-angle ST and SVM areas, widths, volumes (n = 100)        | values-from-full-text            |
| avci2014     | Avci E, Nauwelaers T, Lenarz T, Hamacher V, Kral A. _Variations in microanatomy of the human cochlea._ J Comp Neurol 2014;522(14):3245–61. doi:10.1002/cne.23594. PMID 24668424, PMC4265794                                                                                                                                                         | ST heights, shape, area peak 2.3 mm² (n = 16)                | values-from-full-text            |
| wysocki1999  | Wysocki J. _Dimensions of the human vestibular and tympanic scalae._ Hear Res 1999;135(1–2):39–46. doi:10.1016/s0378-5955(99)00088-x. PMID 10491952                                                                                                                                                                                                 | SV smaller than ST basally, larger in the upper coil         | values-from-abstract (no number) |
| liu2015bm    | Liu W, Atturo F, Aldaya R, Santi P, Cureoglu S, Obwegeser S, Glueckert R, Pfaller K, Schrott-Fischer A, Rask-Andersen H. _Macromolecular organization and fine structure of the human basilar membrane – RELEVANCE for cochlear implantation._ Cell Tissue Res 2015;360(2):245–62. doi:10.1007/s00441-014-2098-z. PMID 25663274, PMC4412841         | BM width 0.13–0.14 → 0.42 mm (1 specimen)                    | values-from-full-text            |
| raufer2020   | Raufer S, Idoff C, Zosuls A, Marino G, Blanke N, Bigio IJ, O'Malley JT, Burgess BJ, Nadol JB, Guinan JJ Jr, Nakajima HH. _Anatomy of the human osseous spiral lamina and cochlear partition bridge: relevance for cochlear partition motion._ J Assoc Res Otolaryngol 2020;21(2):171–182. doi:10.1007/s10162-020-00748-1. PMID 32166603, PMC7270316 | BM and bridge widen, OSL narrows, partition width ≈ constant | values-from-full-text            |
| bombraga2023 | Bom Braga GO, Parrilli A, Zboray R, Bulatović M, Wagner F. _Quantitative evaluation of the 3D anatomy of the human osseous spiral lamina using microCT._ J Assoc Res Otolaryngol 2023;24(4):441–452. doi:10.1007/s10162-023-00904-3. PMID 37407801, PMC10504225                                                                                     | OSL thickness ≈0.1 mm; width trend (n = 3)                   | values-from-full-text            |
| biedron2010  | Biedron S, Prescher A, Ilgner J, Westhofen M. _The internal dimensions of the cochlear scalae with special reference to cochlear electrode insertion trauma._ Otol Neurotol 2010;31(5):731–7. doi:10.1097/MAO.0b013e3181d27b5e. PMID 20142798                                                                                                       | ST narrows ≈0.3 mm in the ascending basal turn               | values-from-abstract             |
| agrawal2018  | Agrawal S, Schart-Morén N, Liu W, Ladak HM, Rask-Andersen H, Li H. _The secondary spiral lamina and its relevance in cochlear implant surgery._ Ups J Med Sci 2018;123(1):9–18. doi:10.1080/03009734.2018.1443983. PMID 29537931, PMC5901472                                                                                                        | Basilar crest; BM attachment; secondary lamina only basally  | values-from-full-text            |

Optional extras, also confirmed on PubMed (abstracts carry no numbers we use):

- Thorne M, Salt AN, DeMott JE, Henson MM, Henson OW Jr, Gewalt SL. Laryngoscope
  1999;109(10):1661–8. doi:10.1097/00005537-199910000-00021. PMID 10522939.
- Zrunek M, Lischka M, Hochmair-Desoyer I, Burian K. Arch Otorhinolaryngol 1980;229(3–4):159–65.
  doi:10.1007/BF02565517. PMID 6894087.
- Zrunek M, Lischka M. Arch Otorhinolaryngol 1981;233(1):99–104. doi:10.1007/BF00464279.
  PMID 6976166.
- Wysocki J. Hear Res 2001;161(1–2):1–9. doi:10.1016/s0378-5955(01)00314-8. PMID 11744275
  (animals).
- Schurzig D, Timm ME, Majdani O, Lenarz T, Rau TS. Ear Hear 2021;42(4):1034–1041.
  doi:10.1097/AUD.0000000000000998. PMID 33480625.
- Micuda A, Li H, Rask-Andersen H, Ladak HM, Agrawal SK. Laryngoscope 2024;134(6):2889–2897.
  doi:10.1002/lary.31263. PMID 38189807.

Housekeeping for references.md: the existing `avci2014` and `wysocki1999` rows can be upgraded.
Avci's author list is now confirmed on PubMed (it was flagged as unchecked). Add DOI and PMID to
both rows.

## Unverified

- **Scala media area and Reissner's membrane angle** in humans: not found. Thorne 1999 could not
  separate the human scala media. Agrawal 2026 measured the SV and SM together.
- **SV shape** beyond "ovoid or triangular in the apex" (A4): not found.
- **Absolute ST heights between 30° and 450°** (Avci's plateau values) are only in a figure.
  Wysocki's and Zrunek's numbers are in diagrams or full texts we could not open.
- **BM width** rests on one specimen (Liu 2015); population values were not found. Raufer 2020's
  widths are in the full text, which OAI did not serve.
- **OSL width**: the only numbers (Bom Braga 2023, n = 3) disagree with the canal widths at the
  base. Use the trend only.
- **Scalar tilt** (Agrawal 2026, Fig. 14d) is reported only as a plot.
- **Access limits**: as before, only open-access full texts via OAI; PMC article pages and
  publisher sites were not reachable.

## Update: full-text audit (2026-12-20)

Raufer et al. 2020 was later read in full on its PMC article page (PMC7270316): the bridge and
the BM have similar widths that increase linearly, and the total partition width stays nearly
constant at about 1.3 mm (P3). Liu 2015's BM thickness (P2) is in its full text too. Agrawal
2026's per-angle SDs are 14–21 % of the mean areas (X1 said 13–20 %). See
[references.md](../references.md#full-text-audit-2026-12-20).
