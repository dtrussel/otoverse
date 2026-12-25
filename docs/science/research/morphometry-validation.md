# Research: validating the cochlea's geometry against published human morphometry

Date: 2026-12-20. Purpose: support issue #1. It compares the generator's derived metrics
(`basilarMembraneLength_mm`, `lateralWallLengthToHelicotrema_mm`, `modelHeight_mm`) and its
cross-section areas with published human ranges, like for like, and names the parameters that
would bring an out-of-range metric into range. Conventions follow
[references.md](../references.md), [cochlea-model.md](../cochlea-model.md),
[scala-cross-sections.md](./scala-cross-sections.md) and
[basal-hook-and-round-window.md](./basal-hook-and-round-window.md). Angles are measured from the
centre of the round window (0°) about the modiolar axis (Verbist et al. 2010), unless a row says
otherwise. Model values are for generator v0.11.1 (`src/content/generated/cochlea-manifest.json`)
and parameter names match `tools/assets/cochlea/params.py`.

## Summary

- **Access.** As in the earlier notes: PubMed records in MEDLINE format with `curl`, open-access
  full texts through PMC's OAI-PMH service (`pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/`), and Crossref
  for DOI spot checks. Stakhovskaya et al. 2007 (PMC2394499) is an author manuscript that OAI
  would not serve (`cannotDisseminateFormat`); its abstract has no lengths. Hardy 1938, Kawano et
  al. 1996 and the other histological series were not found on PubMed by title; their values
  are taken from the table of a review (Koch et al. 2017) and are marked `secondary`. All data
  are **human**.
- **The key source is again Agrawal et al. 2026** (100 bones, synchrotron phase-contrast imaging,
  full text). Besides the scala areas already used, it gives per-angle **partial lengths** along
  the lateral wall, the basilar membrane (BM) and the modiolar wall, and the per-angle
  **distance from the lateral wall to the BM's centre line**. Those make a like-for-like check
  possible at 180°, 360°, 540° and 720°, not only for the totals.
- **Basilar membrane length is out of range.** Model **42.47 mm** (hook included) against
  **35.04 ± 2.14 mm (range 30.08–40.44)**: +3.5 SD, above the largest of 100 cochleae. Every
  partial length is out too (+3.3 to +5.2 SD). Other series agree with Agrawal: 34.68 ± 1.72 mm
  hook included (Helpard et al. 2021, n = 10), 34.6 mm (31.5–36.9; Li et al. 2021, n = 10), and
  histological organ of Corti means of 28.4–35.6 mm (Koch et al. 2017, secondary).
- **Root cause: the model's BM lies against the lateral wall.** Agrawal measured the BM's centre
  line **0.63 ± 0.07, 0.48 ± 0.07, 0.51 ± 0.10 and 0.44 ± 0.08 mm** inside the lateral wall at
  180/360/540/720°. In the model it is **0.075–0.175 mm** inside, 5–8 SD too lateral. Moving it
  to Agrawal's distances alone brings the BM to **36.3 mm** (+0.6 SD; our computation).
- **Lateral wall length: in range, but long per angle.** Model 42.01 mm (0° to the partition's
  end, 904°) against 41.58 ± 2.19 mm (Agrawal, to the bony apex) and 42.0 mm (38.6–45.6; Erixon
  et al. 2009, casts). But the partial lengths run +1.0, +2.0, +2.3 and +1.8 SD over Agrawal's at
  180–720° (all inside his ranges). The total agrees only because the model has fewer turns
  (2.58 against 2.66). A logarithmic spiral fitted to Agrawal's four partial lengths has the
  model's decay (b = 0.105 /rad) but a smaller scale (c = 4.96 mm, against 5.36). The model
  takes its scale from the A-value, which is measured from the round window's centre and is not
  the lateral wall's R(0°) + R(180°). That last point is our inference.
- **Model height: in range.** 4.57 mm against 4.12 ± 0.26 mm (3.52–4.62; Agrawal, n = 100) and
  4.4 ± 0.3 mm (3.9–4.8; Avci et al. 2014, n = 16). It is +1.7 SD on Agrawal, near the top of
  his range.
- **Scala tympani (ST) and scala vestibuli + media (SVM) areas: in range** at 180–720° (within
  1 SD of Agrawal; the generator's tests already enforce this). Two exceptions: the ST near the
  round window is 1.37 mm² against the 2.3 mm² peak (Avci 2014), a documented simplification;
  and the apex (beyond 720°) has no data.
- **Scala media: out of range (too small).** No per-angle human area was found. By volume, the
  model's scala media holds about **2.1 mm³** (our integration), against **4.48 ± 0.52 mm³**
  (Kanaris et al. 2026, n = 6, full text) and **7.67 ± 1.66 mm³ (3.45–11.53)** (Morita et al.
  2009, n = 31, full text), both from 3D reconstruction of celloidin histology. Its share of the
  cochlear volume is 3.1 %, against 7.71 ± 0.58 % (Kanaris 2026). The scala vestibuli alone
  has no published human value to compare with.
- **Recommendation in one line:** add a sourced keyframe for the lateral wall–BM distance
  (Agrawal Table 5) and place the BM by it. Fit the spiral to Agrawal's lateral-wall partial
  lengths rather than to the A-value. Enlarge the scala media towards a mean area of about
  0.13–0.22 mm² (derived from the volumes). Details are under
  [Parameters to change](#parameters-to-change).

## Outcome (generator v0.13.0, issue #1)

The tables under "The model against the published values" and "Draft validation table" record
the model **before** the changes (v0.11.1; v0.12.0, #32, changed only the bone, so its canal
was the same). What was done, and the result; the final table is
in [cochlea-model.md](../cochlea-model.md#validation-against-published-human-morphometry):

- Change 1 done: keyframe `lateral_wall_to_basilar_membrane` (0.63, 0.63, 0.48, 0.51, 0.44,
  0.44 mm; sourced at 180–720°). The gap is spanned by a basilar crest of the spiral ligament
  inside the canal; the ligament's thickness stays illustrative. Near the apex the lamina keeps
  40 % of the width (`lamina_min_share`, illustrative), so at 720° the distance is 0.40 mm.
- Change 2 done: `lateral_wall_spiral_scale` 4.96 mm and `lateral_wall_spiral_decay`
  0.1056 rad⁻¹, a least-squares fit (ours) along the model's own lateral wall, rise included,
  tagged `sourced` with a note on the fit. `basal_turn_diameter` and `apex_lateral_radius` are
  gone; A stays as a cross-check (R(0) + R(180) = 8.52 mm).
- Change 3 not done in v0.13.0 (apical keyframes, 958°); see the v0.15.0 outcome below.
- Change 4 done with illustrative levers (lamina share, a narrower bridge, a stronger scala
  vestibuli tilt, smaller apical areas): scala media ≈8.1 mm³, within Morita's range.
- `canal_width` at 720°: 1.45 → 1.58 mm, the larger of the two Table 7 widths, as the note says.
  The spiral's cap (the canal at most 80 % of the lateral-wall radius wide) overrides it from
  about 550° on: the model's width at 720° stays 1.05 mm.

Result (z on Agrawal 2026 unless stated): BM 42.47 → 33.09 mm (−0.9 SD); BM partials 13.76,
21.61, 26.97, 30.48 mm (−0.7 to +0.2); BM relative positions 41.6, 65.3, 81.5, 92.1 % (+0.5,
+2.1, +2.5, +2.2; above the range at 540°); lateral wall 42.01 → 38.46 mm to 904° (38.87 to
929°, −1.2); its partials 13.35, 22.94, 29.83, 34.80 mm (−0.6 to +0.3); LW–BM 0.63, 0.48,
0.51, 0.40 mm; modiolar wall 7.97, 12.43, 14.67, 15.84 mm (−0.5 to −1.6); height 4.57 →
4.59 mm (+1.8); ST areas 1.36, 1.03, 0.75, 0.70 mm² and SV + SM 1.14, 1.17, 1.00, 0.82 mm²
(within 1 SD); volumes ST 29.5, SV + SM 31.8, SM 8.1 mm³ (SM +0.3 SD on Morita, but +7.0 SD on
Kanaris, far above that series). The round
window's fitted axes became 1.81 × 1.35 mm and the hook's extent 26.9°.

## Outcome (generator v0.15.0, issue #36)

Change 3, done differently: instead of keyframed radii, one more constant. The lateral wall is
_R(θ) = R∞ + c·e^(−bθ)_, so the radius tends to a limit rather than to zero.

- Fitted freely to Table 2 (three constants, four lengths; ours), _R∞_ = 1.43 mm, c = 4.07 mm and
  b = 0.231 rad⁻¹ meet every length within 0.04 mm, and the BM's relative positions would lie
  within 0.5 SD of the means. But the turns then collide: with the measured scala areas and a
  height under 4.62 mm, the bony canals of the middle and apical turns overlap or keep less than
  the 0.11 mm the tests ask for with the model's power-law rise, unless the basal turn is laid so low that the modiolus no longer
  carries its lamina. (Free heights at every keyframe only just reached 0.11 mm, with uneven rises.)
- So _R∞_ = 1.0 mm was chosen (`illustrative`), and c = 4.242 mm and b = 0.1698 rad⁻¹ fitted for it
  (`qualitative`; rms misfit 0.16 mm). The rise became 3.43 mm with exponent 1.155, and the scala
  vestibuli's apical area and tilt were reduced a little (all illustrative) to hold the height.
- 958° was tried and not taken: it lowers the relative positions further, but crowds the turns more.
- Fig. 12a was not read.

The results, with what got worse, are in
[cochlea-model.md](../cochlea-model.md#validation-against-published-human-morphometry).

## Verification levels used here

As in [basal-hook-and-round-window.md](./basal-hook-and-round-window.md):

- `bibliographic`: title, journal, year, volume and pages confirmed on the PubMed record.
- `values-from-abstract`: the value was read in the abstract on the PubMed record.
- `values-from-full-text`: the value was read in the open-access full text served by PMC's
  OAI-PMH service.
- `secondary`: the value was read in another paper's full text that cites the original, not in
  the original.
- `unverified`: not found in a source we opened.

"Derived" means we computed it from sourced values; the derivation is ours. "Model (ours)" means
we computed it by running the generator's own functions (`cochlea.spiral`, `cochlea.canal`,
`cochlea.organ`) read-only at v0.11.1; only the three metrics in `derived` are in the manifest.

## Findings

### Definitions, so the comparison is like for like

| #   | Measure                   | Published definition                                                                                                                                                            | Model definition                                                                                                | Source                    | Verification          |
| --- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ------------------------- | --------------------- |
| D1  | BM length                 | "along the center of the basilar membrane, measured from the basal tip of the basilar membrane in the hook region to the apical tip of the basilar membrane in the helicotrema" | Mid-membrane path from the hook's tip to the partition's end (904°), hook included. **Same scope**              | Agrawal 2026              | values-from-full-text |
| D2  | Partial BM length at θ    | From the **basal tip** (hook included) to angle θ                                                                                                                               | Hook (2.38 mm) + mid-membrane path 0° → θ                                                                       | Agrawal 2026              | values-from-full-text |
| D3  | Lateral wall length       | From the 0° plane through the round window's centre "to the apical tip of the bony labyrinth" (2.66 turns on average)                                                           | `lateralWallLengthToHelicotrema_mm`: 0° to the partition's end (904°). To the canal's end (929°) it is 42.46 mm | Agrawal 2026              | values-from-full-text |
| D4  | Lateral wall–BM distance  | Distance from the lateral wall to the centre of the BM at each angle, from landmarks on the lateral wall and BM                                                                 | Lateral-wall radius minus the BM midline's radius                                                               | Agrawal 2026              | values-from-full-text |
| D5  | Cochlear height H         | "the distance spanned by the cochlear labyrinth along the z-axis (mid-modiolar axis)"                                                                                           | `modelHeight_mm`: axial span of all canal meshes (bone, ligament, nerve and modiolus excluded)                  | Agrawal 2026              | values-from-full-text |
| D6  | Scala areas               | Area in mid-modiolar slices every 1°; ST and SV + SM together (scala media not separated)                                                                                       | Area of the drawn ST profile, and of the SV + SM profiles, in the section at θ                                  | Agrawal 2026              | values-from-full-text |
| D7  | Scala media (duct) volume | Volume of the cochlear duct from 3D reconstruction of serial celloidin sections                                                                                                 | Integral of the drawn SM area along the canal, 0° to 5° short of the partition's end (ours)                     | Kanaris 2026; Morita 2009 | values-from-full-text |

Which surface Agrawal's "lateral wall" follows (the bone or the spiral ligament's inner face) is
not stated. Two things suggest the bone: the end point is "the apical tip of the bony labyrinth",
and the BM's centre lies 0.44–0.63 mm inside it, more than half the BM's own width (0.07–0.21 mm,
[scala-cross-sections.md](./scala-cross-sections.md)). That reading is our inference. The
model's lateral wall is the fluid boundary; its spiral ligament (0.25 → 0.12 mm, illustrative)
is drawn outside it.

### Basilar membrane (cochlear duct) length

| #   | Claim                                                                                                                                                                                                                                           | Source                             | Verification                   |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- | ------------------------------ |
| B1  | BM length **35.04 ± 2.14 mm** (95 % CI 34.62–35.46; range **30.08–40.44**), n = 100, SR-PCI 9 µm. Male 36.12 ± 1.90, female 34.41 ± 2.03 mm (p < 0.001); left = right. BM turns 2.58 ± 0.11 (2.30–3.04)                                         | Agrawal et al. 2026, §3.2.2        | values-from-full-text          |
| B2  | Partial BM length from the basal tip (Table 3): 180° **14.24 ± 0.72** (12.77–16.08); 360° **21.55 ± 1.10** (19.26–24.23); 540° **26.69 ± 1.40** (23.76–29.95); 720° **30.88 ± 1.72** (27.23–35.11) mm                                           | Agrawal et al. 2026, Table 3       | values-from-full-text          |
| B3  | As % of the whole BM: 40.72 ± 1.86 (37.01–45.53), 61.56 ± 1.76 (57.77–65.50), 76.25 ± 2.12 (71.83–80.91), 88.18 ± 1.78 (84.81–92.53) % at 180/360/540/720°                                                                                      | Agrawal et al. 2026, Table 3       | values-from-full-text          |
| B4  | Hook region length 2.38 ± 0.20 mm (1.86–2.92), ≈6.8 % of the BM                                                                                                                                                                                 | Agrawal et al. 2026                | values-from-full-text          |
| B5  | BM length from the basal tip 34.68 ± 1.72 mm; from the round window's centre 33.03 ± 1.62 mm; n = 10, SR-PCI                                                                                                                                    | Helpard et al. 2021                | values-from-abstract           |
| B6  | BM length **34.6 mm (31.5–36.9)**, n = 10, SR-PCI; BM angular length from the round window's centre **925° (868–1073°)**                                                                                                                        | Li et al. 2021                     | values-from-full-text          |
| B7  | Organ of Corti length, histology: Hardy 1938 31.52 (2.3), n = 68; Bredberg 1968 34.0 (1.3), n = 35; Ulehlova 1987 34.2 (2.9), n = 50; Kawano 1996 (3D) 35.58 (1.4), n = 8; Stakhovskaya 2007 33.13 (2.1), n = 9; Lee 2010 30.8 (2.6), n = 27 mm | Koch et al. 2017, Table 1          | secondary                      |
| B8  | The direct histological method averages 33.79 mm (n = 100), 3D reconstruction 35.04 mm (n = 27) at the organ of Corti. The indirect (2D graphic) method underestimates the organ of Corti's length                                              | Koch et al. 2017, Table 2 and text | values-from-full-text (review) |

Helpard 2021, Li 2021 and Agrawal 2026 come from the same group and imaging method; their
samples may overlap. The histological lengths are measured at the organ of Corti (pillar
cells), which Agrawal argues lies within 20–30 µm of the BM's centre line, and may or may not
include the hook. All of them sit below 37 mm.

### Lateral wall length

| #   | Claim                                                                                                                                                                                                     | Source                       | Verification          |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- | --------------------- |
| W1  | Lateral wall length **41.58 ± 2.19 mm** (37.20–48.14), n = 100; 2.66 ± 0.13 turns (2.33–3.14)                                                                                                             | Agrawal et al. 2026, §3.2.1  | values-from-full-text |
| W2  | Partial lateral wall length from 0° (Table 2): 180° **13.76 ± 0.73** (12.24–16.91); 360° **22.80 ± 1.07** (19.99–26.43); 540° **29.43 ± 1.33** (26.22–33.31); 720° **35.08 ± 1.59** (31.68–40.04) mm      | Agrawal et al. 2026, Table 2 | values-from-full-text |
| W3  | Corrosion casts (73 studied): outer wall length **42.0 mm (38.6–45.6)**; first turn 53 % of it, 20.3–24.3 mm; first-turn tube height 1.6–2.6 mm                                                           | Erixon et al. 2009           | values-from-abstract  |
| W4  | Cone-beam CT, 436 bones: from the "center-distal point of the bony round window along the lateral wall towards the helicotrema" **37.6 ± 1.93 mm** (32–43.5)                                              | Würfel et al. 2014           | values-from-abstract  |
| W5  | Micro-CT, 16 bones, along the ST's lateral wall from the round window's **anterior/inferior edge**: first turn 21.0 ± 0.99 mm; two turns 32.1 ± 1.5 mm (30.1–35.0) in one place, 31.9 ± 1.5 mm in another | Avci et al. 2014             | values-from-full-text |
| W6  | Kawano 1996 (3D histology, n = 8) lateral wall 40.81 (2.0) mm (37.93–43.81); Erixon & Rask-Andersen 2013 (casts, n = 51) 41.2 (1.9); Meng 2016 (CT, n = 310) 35.8 (2.0)                                   | Koch et al. 2017, Table 1    | secondary             |
| W7  | Modiolar wall length from 0° (Table 4): 180° 8.42 ± 0.49 (7.35–10.19); 360° 12.80 ± 0.75 (11.00–15.36); 540° 16.02 ± 0.96 (13.59–19.07); 720° 17.64 ± 1.10 (14.42–21.23) mm                               | Agrawal et al. 2026, Table 4 | values-from-full-text |
| W8  | Distance lateral wall → BM centre (Table 5): **0.63 ± 0.07** (0.47–0.82), **0.48 ± 0.07** (0.35–0.65), **0.51 ± 0.10** (0.34–0.92), **0.44 ± 0.08** (0.20–0.65) mm at 180/360/540/720°                    | Agrawal et al. 2026, Table 5 | values-from-full-text |
| W9  | Distance lateral wall → modiolar wall: 1.91 ± 0.33 (1.30–2.94), 1.27 ± 0.22 (0.82–1.78), 1.55 ± 0.22 (1.04–2.13), 1.46 ± 0.16 (0.99–1.81) mm at 180/360/540/720°                                          | Agrawal et al. 2026, Table 5 | values-from-full-text |
| W10 | Number of turns 2.64 ± 0.17 (949 ± 62°; 859–1024°), n = 16                                                                                                                                                | Avci et al. 2014             | values-from-full-text |

Disagreements: Koch's Table 1 gives Würfel 2014 as 37.9 (2.0), range 30.8–43.2 mm, and Erixon
2009 as n = 58; the abstracts say 37.6 (SD 1.93), 32–43.5 mm and 73 casts. We use the abstracts.
Clinical CT lengths (Würfel, Meng) run 4–6 mm under the casts and SR-PCI; Koch 2017 attributes
part of the spread to resolution and to undefined apical end points.

Derived from W2 (ours, planar, ignoring the axial rise, which adds under 0.5 %): the lateral
wall's **mean radius** over each half-turn is 13.76/π = **4.38**, then **2.88**, **2.11** and
**1.80 mm**; over the last stretch, from 720° to the apical tip (6.50 mm over about 238°), about
**1.57 mm**. The radius shrinks by a factor of 0.66, then 0.73, then 0.85 per half-turn: the
apical turn tightens less than a single logarithmic spiral would. A least-squares log-spiral fit
to the four partial lengths gives **c = 4.96 mm, b = 0.105 /rad** (rms error 0.33 mm), so
R(0°) + R(180°) = 8.52 mm (the manifest's `basalTurnDiameterModel_mm`), not the A-value (9.17 ± 0.39 mm, Agrawal; 9.23 mm, Escudé et al.
2006). The A-value runs from the round window's centre, which lies in the hook and need not be
on the lateral wall's spiral (our inference).

### Cochlear height

| #   | Claim                                                                                                    | Source                       | Verification          |
| --- | -------------------------------------------------------------------------------------------------------- | ---------------------------- | --------------------- |
| H1  | Cochlear height **4.12 ± 0.26 mm** (95 % CI 4.07–4.17; range **3.52–4.62**), n = 100, SR-PCI             | Agrawal et al. 2026, §3.1    | values-from-full-text |
| H2  | Cochlear axis height **4.4 ± 0.3 mm** (3.9–4.8), n = 16, micro-CT (Table 1; definition in a figure only) | Avci et al. 2014             | values-from-full-text |
| H3  | Earlier reports: mean cochlear axis height 3.9 mm (3.1–5.0), as summarised by Avci                       | Avci et al. 2014, discussion | secondary             |
| H4  | Internal height of the cochlear tube in the first turn 1.6–2.6 mm                                        | Erixon et al. 2009           | values-from-abstract  |

### Scala cross-section areas and volumes

| #   | Claim                                                                                                                                                                                                                                                                                                                                                                                  | Source                          | Verification          |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- | --------------------- |
| A1  | ST area 1.35 ± 0.23 (0.90–2.01), 1.01 ± 0.14 (0.72–1.35), 0.73 ± 0.13 (0.43–1.06), 0.68 ± 0.14 (0.34–1.03) mm² at 180/360/540/720°                                                                                                                                                                                                                                                     | Agrawal et al. 2026, Table 7    | values-from-full-text |
| A2  | SV + SM area 1.19 ± 0.22 (0.86–1.95), 1.24 ± 0.25 (0.09–1.75), 1.07 ± 0.21 (0.24–1.48), 0.88 ± 0.17 (0.30–1.35) mm² at 180/360/540/720°                                                                                                                                                                                                                                                | Agrawal et al. 2026, Table 7    | values-from-full-text |
| A3  | Volumes: ST 33.01 ± 5.26 mm³ (21.72–45.53); SV + SM 30.74 ± 4.67 mm³ (21.23–43.75)                                                                                                                                                                                                                                                                                                     | Agrawal et al. 2026             | values-from-full-text |
| A4  | ST area peaks at **2.3 mm²** within the first 20° (from the round window's anterior/inferior edge) and falls to 0.6 mm² by the end of the second turn; between-specimen variability 14–24 %                                                                                                                                                                                            | Avci et al. 2014                | values-from-full-text |
| A5  | **Cochlear duct volume 4.48 ± 0.52 mm³** (per-bone 3.81–5.09), endolymph in the cochlea 4.40 ± 0.49 mm³, bony cochlea 57.08 ± 5.57 mm³, cochlear endolymphatic ratio **7.71 ± 0.58 %** (6.69–8.16). 7 control bones from 5 donors (one without duct data), aged 74.3 ± 12.6 years; celloidin, H&E every 10th section, z voxel 200 µm; shrinkage not corrected (the authors cite ≈10 %) | Kanaris et al. 2026, Table 2    | values-from-full-text |
| A6  | **Cochlear duct volume 7.67 ± 1.66 mm³** (3.45–11.53), upper normal limit 9.77 mm³; 31 normal bones, celloidin, 20 µm sections, every 5th–10th stained                                                                                                                                                                                                                                 | Morita et al. 2009              | values-from-full-text |
| A7  | Buckingham & Valvassori: cochlear duct 7.2 mm³, bony cochlea 83.8 mm³ (casts, sections and earlier reports)                                                                                                                                                                                                                                                                            | Kanaris et al. 2026, discussion | secondary             |
| A8  | Per-angle area of the human scala media, and the scala vestibuli's area on its own                                                                                                                                                                                                                                                                                                     | Not found                       | **unverified**        |

The two duct volumes disagree by 1.7×, beyond either SD. Both are shrunken histology. Kanaris's
200 µm z spacing is coarse for a duct 0.3–0.5 mm tall. Derived (ours): dividing by a duct
length of 33–35 mm gives a **mean duct area of about 0.13 mm² (Kanaris) to 0.22 mm² (Morita)**.

## The model against the published values

Model values, other than the three in the manifest, are ours (generator v0.11.1, functions run
read-only). z = (model − mean) / SD.

| Angle     | BM partial, model (z)                | LW partial, model (z) | MW partial, model (z) | LW–BM distance, model | Canal width, model (Agrawal LW–MW) |
| --------- | ------------------------------------ | --------------------- | --------------------- | --------------------- | ---------------------------------- |
| 180°      | 16.62 (+3.3)                         | 14.46 (+1.0)          | 9.08 (+1.3)           | 0.075 (−7.9)          | 1.70 (1.91 ± 0.33)                 |
| 360°      | 26.79 (+4.8)                         | 24.91 (+2.0)          | 14.39 (+2.1)          | 0.115 (−5.2)          | 1.60 (1.27 ± 0.22)                 |
| 540°      | 33.95 (+5.2)                         | 32.47 (+2.3)          | 17.26 (+1.3)          | 0.140 (−3.7)          | 1.45 (1.55 ± 0.22)                 |
| 720°      | 38.95 (+4.7)                         | 37.95 (+1.8)          | 18.62 (+0.9)          | 0.175 (−3.3)          | 1.17 (1.46 ± 0.16)                 |
| Total     | 42.47 (+3.5)                         | 42.01 to 904° (+0.2)  | —                     | —                     | —                                  |
| BM % at θ | 39.1, 63.1, 80.0, 91.7 (−0.8 → +2.0) |                       |                       |                       |                                    |

Even with the drawn spiral ligament added to the model's gap (0.225, 0.20, 0.17, 0.15 mm at
180–720°, linear from 0.25 to 0.12 mm), the LW–BM distance is 0.30–0.32 mm: under Agrawal's
range at 180°, 360° and 540°.

Scala areas (model, ours): ST 1.354, 1.019, 0.742, 0.696 mm² and SV + SM 1.136, 1.173, 0.992,
0.789 mm² at 180–720°, all within 1 SD of A1–A2. ST at 0° and 20°: 1.37 mm². SM: 0.025 (0°),
0.032 (180°), 0.065 (360°), 0.083 (540°), 0.117 mm² (720°). Volumes from 0° to 899°: ST
35.65 mm³, SV 30.20, SM 2.10 mm³ (SV + SM 32.3); SM share of the three 3.1 %.

Sensitivity (ours, same functions):

- **Placing the BM centre at Agrawal's LW–BM distances** (W8, interpolated; 0.63 mm at 0°,
  0.44 mm beyond 720°), nothing else changed: BM 36.29 mm (+0.6 SD); partials 14.87, 23.58,
  29.61, 33.61 mm (+0.9, +1.8, +2.1, +1.6 SD).
- **Also refitting the spiral to W2** (c = 4.96, b = 0.105, angular length 929°): lateral-wall
  partials 13.36, 22.97, 29.90, 34.89 mm (−0.6, +0.2, +0.3, −0.1 SD), total 38.99 mm (−1.2 SD);
  BM partials 13.77, 21.64, 27.03, 30.56 mm (−0.6, +0.1, +0.2, −0.2 SD), total 32.87 mm
  (−1.0 SD); modiolar wall 7.98, 12.46, 14.72, 15.89 mm (−0.9, −0.5, −1.4, −1.6 SD); apex
  radius 0.90 mm. With 958° (Agrawal's 2.66 turns) and the partition to 933°: BM 33.13 mm
  (−0.9 SD), LW 39.44 mm (−1.0 SD).
- **What no log spiral fixes:** the BM's relative positions beyond 360° stay +2.1 to +2.8 SD
  (65–66 %, 82 %, 92–93 % at 360/540/720°, against 61.6, 76.3, 88.2 %). The modelled apical
  turn is too tight: from 720° to its end the model's BM runs 2.3–2.6 mm, Agrawal's 4.16 mm
  (35.04 − 30.88). Greenwood colouring uses relative length, so this is what the tonotopy
  overlay would show.
- **`reissner_angle`** from 40 → 30° today to 70 → 60°: SM 0.047, 0.060, 0.146, 0.203, 0.304
  mm² at 0–720°. The base stays tiny: the duct's floor there is narrow (BM 0.13 mm wide, with
  Reissner's membrane meeting the limbus close to it). SV + SM stays on its keyframe, so the SV
  shrinks by what the SM gains.

## Draft validation table

| Metric                                          | Model value                       | Published value (source)                                                                                                                                                          | Within range?                                                              |
| ----------------------------------------------- | --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| BM length, hook included                        | 42.47 mm                          | 35.04 ± 2.14 mm, 30.08–40.44, n = 100, SR-PCI (Agrawal 2026); 34.68 ± 1.72, n = 10 (Helpard 2021); 34.6, 31.5–36.9, n = 10 (Li 2021)                                              | **No** (+3.5 SD, above the maximum)                                        |
| BM partial length at 180/360/540/720°           | 16.62 / 26.79 / 33.95 / 38.95 mm  | 14.24 ± 0.72 / 21.55 ± 1.10 / 26.69 ± 1.40 / 30.88 ± 1.72 mm (Agrawal 2026, Table 3)                                                                                              | **No** (+3.3 to +5.2 SD, all above the maxima)                             |
| BM relative position at 180/360/540/720°        | 39.1 / 63.1 / 80.0 / 91.7 %       | 40.72 ± 1.86 / 61.56 ± 1.76 / 76.25 ± 2.12 / 88.18 ± 1.78 % (Agrawal 2026, Table 3)                                                                                               | Yes (−0.8 to +2.0 SD; inside the ranges)                                   |
| Hook length (BM basal to 0°)                    | 2.38 mm (5.6 % of BM)             | 2.38 ± 0.20 mm, 1.86–2.92 (6.8 %) (Agrawal 2026)                                                                                                                                  | Yes (by construction); its share is low because the rest of the BM is long |
| Lateral wall length                             | 42.01 mm (0–904°); 42.46 (0–929°) | 41.58 ± 2.19, 37.20–48.14, to the bony apex (Agrawal 2026); 42.0, 38.6–45.6, casts (Erixon 2009, abstract); 37.6 ± 1.93, 32–43.5, CBCT to the helicotrema (Würfel 2014, abstract) | Yes (+0.2 SD on Agrawal; +2.3 SD on Würfel, inside the range)              |
| Lateral wall partial length at 180/360/540/720° | 14.46 / 24.91 / 32.47 / 37.95 mm  | 13.76 ± 0.73 / 22.80 ± 1.07 / 29.43 ± 1.33 / 35.08 ± 1.59 mm (Agrawal 2026, Table 2)                                                                                              | Yes, inside the ranges, but biased long (+1.0 to +2.3 SD)                  |
| Lateral wall, first turn                        | 24.91 mm                          | 20.3–24.3 mm (Erixon 2009, abstract, start point not stated); 21.0 ± 0.99 mm from the RW's anterior edge (Avci 2014)                                                              | **No** on both, partly a start-point difference                            |
| LW–BM distance at 180/360/540/720°              | 0.075 / 0.115 / 0.14 / 0.175 mm   | 0.63 ± 0.07 / 0.48 ± 0.07 / 0.51 ± 0.10 / 0.44 ± 0.08 mm (Agrawal 2026, Table 5)                                                                                                  | **No** (−3.3 to −7.9 SD); root cause of the long BM                        |
| Modiolar wall partial length, 180–720°          | 9.08 / 14.39 / 17.26 / 18.62 mm   | 8.42 ± 0.49 / 12.80 ± 0.75 / 16.02 ± 0.96 / 17.64 ± 1.10 mm (Agrawal 2026, Table 4)                                                                                               | Yes (+0.9 to +2.1 SD)                                                      |
| Canal radial width, 180–720°                    | 1.70 / 1.60 / 1.45 / 1.17 mm      | LW–MW distance 1.91 ± 0.33 / 1.27 ± 0.22 / 1.55 ± 0.22 / 1.46 ± 0.16 mm (Agrawal 2026, Table 5)                                                                                   | Yes (−1.8 to +1.5 SD)                                                      |
| Model height                                    | 4.57 mm                           | 4.12 ± 0.26 mm, 3.52–4.62, n = 100 (Agrawal 2026); 4.4 ± 0.3, 3.9–4.8, n = 16 (Avci 2014)                                                                                         | Yes (+1.7 SD on Agrawal, near his maximum; +0.6 SD on Avci)                |
| Canal (tube) height, first turn                 | 1.91–1.95 mm                      | 1.6–2.6 mm (Erixon 2009, abstract)                                                                                                                                                | Yes                                                                        |
| ST area at 180/360/540/720°                     | 1.35 / 1.02 / 0.74 / 0.70 mm²     | 1.35 ± 0.23 / 1.01 ± 0.14 / 0.73 ± 0.13 / 0.68 ± 0.14 mm² (Agrawal 2026, Table 7)                                                                                                 | Yes (within 1 SD)                                                          |
| ST area at 0–20°                                | 1.37 mm²                          | peak 2.3 mm² within 20° of the RW's edge, variability 14–24 % (Avci 2014)                                                                                                         | **No** (−40 %); a documented simplification (height budget)                |
| SV + SM area at 180/360/540/720°                | 1.14 / 1.17 / 0.99 / 0.79 mm²     | 1.19 ± 0.22 / 1.24 ± 0.25 / 1.07 ± 0.21 / 0.88 ± 0.17 mm² (Agrawal 2026, Table 7)                                                                                                 | Yes (within 1 SD)                                                          |
| SV area alone                                   | 1.10 / 1.11 / 0.91 / 0.67 mm²     | Not found                                                                                                                                                                         | Not checkable                                                              |
| SM area                                         | 0.025 (0°) → 0.117 mm² (720°)     | Not found per angle; mean ≈0.13–0.22 mm² derived from duct volumes (Kanaris 2026; Morita 2009)                                                                                    | **No** (derived comparison)                                                |
| SM (cochlear duct) volume                       | ≈2.1 mm³ (ours)                   | 4.48 ± 0.52 mm³, n = 6 (Kanaris 2026); 7.67 ± 1.66, 3.45–11.53, n = 31 (Morita 2009)                                                                                              | **No** (below both ranges)                                                 |
| SM share of cochlear volume                     | 3.1 % (ours; of ST + SV + SM)     | 7.71 ± 0.58 %, 6.69–8.16, of the bony cochlea (Kanaris 2026)                                                                                                                      | **No** (denominators differ: see A5)                                       |
| ST volume / SV + SM volume                      | 35.7 / 32.3 mm³ (ours, 0–899°)    | 33.01 ± 5.26 / 30.74 ± 4.67 mm³ (Agrawal 2026)                                                                                                                                    | Yes (+0.5 / +0.3 SD; Agrawal's may include the hook)                       |
| Turns (lateral wall)                            | 2.58 (929°)                       | 2.66 ± 0.13 (Agrawal 2026); 2.64 ± 0.17 (Avci 2014); 2.6 (Erixon 2009)                                                                                                            | Yes                                                                        |

## Parameters to change

The out-of-range metrics are the BM length (and its partials), the lateral wall–BM distance, the
first-turn lateral wall, and the scala media. In order of effect:

1. **Place the BM by a sourced lateral wall–BM distance (new keyframe).** Today no parameter does
   this: `basilar_membrane_midline` puts the BM's centre half its width inside the canal's
   lateral edge (`sec.w − 0.5 · bm_width`, in `canal.py`). Proposed keyframe
   `lateral_wall_to_basilar_membrane`: **0.63, 0.63, 0.48, 0.51, 0.44, 0.44 mm** at
   0/180/360/540/720/929°, `sourced` for 180–720° (Agrawal 2026, Table 5, n = 100), with the 0°
   and apex values `illustrative` (held from the neighbours). Evidence: W8. Effect alone: BM
   42.47 → 36.29 mm (+0.6 SD). How to make room is a design choice, either of:
   - a basilar crest / spiral ligament inside the canal at the partition's level. Then
     `spiral_ligament_thickness_base` / `_apex` (0.25 / 0.12 mm, illustrative) could become
     `qualitative`, derived as the distance minus half the BM's width: about 0.56 mm at 180°
     and 0.27 mm at 720°. This assumes Agrawal's lateral wall is the bone, which is our
     inference;
   - or narrower `canal_width` keyframes for the partition's level only. Not supported:
     Agrawal's lateral-to-modiolar distances (W9) match the current widths.
2. **Fit the spiral to the measured lateral-wall partial lengths, not to the A-value.**
   `basal_turn_diameter` (9.23 mm, sourced, Escudé 2006) is used as R(0°) + R(180°) of the
   lateral wall. The partial lengths (W2) imply **c = 4.96 mm, b = 0.105 /rad**, so
   R(0°) + R(180°) = 8.52 mm and an apex radius of 0.90 mm at 929° (derived, our fit). Either
   parametrise the spiral by c and b (tag `qualitative`: a fit to sourced means), or keep A as
   a reported measurement and drive the fit from Table 2. `apex_lateral_radius` (1.0 mm,
   illustrative) would then follow from the fit. Effect with change 1: all lateral-wall and BM
   partials within ±0.6 SD; totals −1.0 to −1.2 SD (BM 32.9 mm, LW 39.0 mm).
3. **Optional: the apical turn.** To bring the BM's relative positions (B3) and the totals
   closer, the lateral radius would need to tighten less apically than a log spiral does:
   derived mean radii of 4.38, 2.88, 2.11, 1.80 mm per half-turn and about 1.57 mm beyond 720°
   (W2, ours). A keyframed lateral radius would replace the single spiral. The per-angle radius
   itself is only in a plot (Agrawal Fig. 12a), so such keyframes would be `qualitative`. Also
   consider `angular_length` 929° (Erixon 2009, 2.6 turns) → **958°** (Agrawal 2026, 2.66 ±
   0.13 turns, n = 100; Avci 2014 949 ± 62°); both are in range, so this is optional. The
   partition would then end at 933°, close to Li 2021's BM angular length (925°, from the round
   window's centre).
4. **Enlarge the scala media.** Target a mean area of about **0.13–0.22 mm²** and a volume of
   **4.5–7.7 mm³** (A5, A6; derived and sourced). The levers are all `illustrative`:
   `reissner_angle` (40 → 30°), which alone does not reach the target at the base; and where
   Reissner's membrane meets the limbus, set by `limbus_width` (0.35) and the lamina's share of
   the canal (`lamina_min_share`). No human per-angle value exists to pin the shape: keep them
   `illustrative`, add a generator test on the volume range (3.45–11.53 mm³, Morita) or on the
   cochlear endolymphatic ratio, and say in the note that the two volume studies disagree.
5. **Leave as is, documented:** model height (in range; `centerline_rise` 3.0 → about 2.6 mm
   would centre it on Agrawal's mean, if the turns still stack); the ST at 0–20° (held by the
   height budget, already documented); the lateral wall's first turn against Erixon and Avci
   (their start points differ from the round window's centre).

Tests worth adding to `tools/assets/test_generate_cochlea.py` once the changes land: BM length
within Agrawal's range (30.08–40.44 mm; today the bound is 25–45 mm); BM and lateral-wall
partials within ±2 SD of Tables 2–3; LW–BM distance within the Table 5 ranges; SM volume within
Morita's range.

## References

New ones were confirmed on their PubMed records (MEDLINE format), and their DOIs on Crossref
(title, journal, volume and pages matched).

| Id          | Citation                                                                                                                                                                                                                                                                                                | Use                                                                                   | Verified                                            |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | --------------------------------------------------- |
| agrawal2026 | Agrawal SK, Li H, Spedaliere C, Rask-Andersen H, Ladak HM. _The cochlear morphometry compendium: High-resolution synchrotron measurements and normative reference values._ J Anat 2026;249(6):1290–1308. doi:10.1111/joa.70175. PMID 42121315, PMC13398783                                              | BM, lateral and modiolar wall lengths and partials; LW–BM distance; H; areas; volumes | values-from-full-text                               |
| helpard2021 | Helpard L, Li H, Rohani SA, Rask-Andersen H, Ladak HM, Agrawal S. _Three-dimensional modeling and measurement of the human cochlear hook region: considerations for tonotopic mapping._ Otol Neurotol 2021;42(6):e658–e665. doi:10.1097/MAO.0000000000003065. PMID 34111048                             | BM length with and without the hook (n = 10)                                          | values-from-abstract                                |
| li2021      | Li H, Helpard L, Ekeroot J, Rohani SA, Zhu N, Rask-Andersen H, Ladak HM, Agrawal S. _Three-dimensional tonotopic mapping of the human cochlea based on synchrotron radiation phase-contrast imaging._ Sci Rep 2021;11(1):4437. doi:10.1038/s41598-021-83225-w. PMID 33627724, PMC7904830                | BM length 34.6 mm; BM angular length 925° (n = 10)                                    | values-from-full-text                               |
| erixon2009  | Erixon E, Högstorp H, Wadin K, Rask-Andersen H. _Variational anatomy of the human cochlea: implications for cochlear implantation._ Otol Neurotol 2009;30(1):14–22. doi:10.1097/MAO.0b013e31818a08e8. PMID 18833017                                                                                     | Outer wall length; first turn; tube height (casts)                                    | values-from-abstract (author list now checked)      |
| wurfel2014  | Würfel W, Lanfermann H, Lenarz T, Majdani O. _Cochlear length determination using Cone Beam Computed Tomography in a clinical setting._ Hear Res 2014;316:65–72. doi:10.1016/j.heares.2014.07.013. PMID 25124151                                                                                        | Lateral wall length, CBCT, n = 436                                                    | values-from-abstract                                |
| koch2017    | Koch RW, Ladak HM, Elfarnawany M, Agrawal SK. _Measuring cochlear duct length – a historical analysis of methods and results._ J Otolaryngol Head Neck Surg 2017;46(1):19. doi:10.1186/s40463-017-0194-2. PMID 28270200, PMC5341452                                                                     | Table of historical organ of Corti and lateral wall lengths                           | values-from-full-text (review; originals secondary) |
| avci2014    | Avci E, Nauwelaers T, Lenarz T, Hamacher V, Kral A. _Variations in microanatomy of the human cochlea._ J Comp Neurol 2014;522(14):3245–61. doi:10.1002/cne.23594. PMID 24668424, PMC4265794                                                                                                             | Height, turns, ST lateral-wall lengths, ST area peak                                  | values-from-full-text                               |
| kanaris2026 | Kanaris AA, Xiao AY, Biswas E, Lekovic GP, Go JL, Cai SS, Ishii M, House JW, Lopez IA, Ishiyama GP, Ishiyama A. _Temporal bone 3D reconstruction and analysis of endolymph volume in Meniere disease._ Otol Neurotol 2026;47(2):e447–e454. doi:10.1097/MAO.0000000000004689. PMID 41243121, PMC12934200 | Cochlear duct volume; cochlear endolymphatic ratio (controls)                         | values-from-full-text                               |
| morita2009  | Morita N, Kariya S, Farajzadeh Deroee A, Cureoglu S, Nomiya S, Nomiya R, Harada T, Paparella MM. _Membranous labyrinth volumes in normal ears and Ménière disease: a three-dimensional reconstruction study._ Laryngoscope 2009;119(11):2216–20. doi:10.1002/lary.20723. PMID 19806642, PMC2927481      | Cochlear duct volume (n = 31)                                                         | values-from-full-text                               |

Also checked: Stakhovskaya et al. 2007 (PMID 17318276, PMC2394499): abstract only, no length in
it. Koch, Elfarnawany et al. 2017 (Otol Neurotol 38(6):e92–e99, doi:10.1097/MAO.0000000000001410,
PMID 28595256): abstract gives only percentage errors of length equations; not used.

Housekeeping for references.md: the `erixon2009` row can get its DOI, PMID and the author list
(Erixon E, Högstorp H, Wadin K, Rask-Andersen H), confirmed on PubMed.

## Unverified

- **Which surface Agrawal's "lateral wall" follows** (bone or the spiral ligament's face): not
  stated. Reading it as bone is our inference (end point at the bony apex; BM 0.44–0.63 mm
  inside it).
- **Per-angle lateral-wall radius**: only in a plot (Agrawal Fig. 12a). The radii above are
  derived from partial lengths, planar.
- **Original histological lengths** (Hardy 1938, Bredberg 1968, Ulehlova 1987, Kawano 1996,
  Lee 2010, etc.): only through Koch 2017's table. Stakhovskaya 2007's 33.13 mm likewise
  (author manuscript not served by OAI).
- **Scala media area per angle, and the scala vestibuli's area alone**, in humans: not found.
  Duct volumes come from two histological series that disagree by 1.7×.
- **ST area SD at its basal peak** (Avci 2014): only in a figure.
- **Whether Agrawal's scala volumes include the hook**: not stated.
- **Erixon 2009's start point for the "first turn"**: not in the abstract.
