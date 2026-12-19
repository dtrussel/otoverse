# Research: spiral ligament, stria vascularis and spiral limbus

Date: 2026-12-19. Purpose: support adding the spiral ligament and stria vascularis (lateral wall
of the cochlear duct) and the spiral limbus to the Cochlea Explorer. Conventions follow
[references.md](../references.md) and [cochlea-model.md](../cochlea-model.md). Parameter names
match the ones already in `tools/assets/generate_cochlea.py`.

## Summary

- **Access.** PubMed was reachable with `curl` (search pages in MEDLINE format), but it
  rate-limits with a reCAPTCHA page. PMC article pages return a browser check. Full texts could
  only be read through the PMC OAI-PMH service, and only for open-access articles. Crossref
  worked for bibliographic look-ups. The WebFetch tool could not resolve any of these hosts. Every
  claim below records which of these routes was used.
- **Stria vascularis has human numbers.**
  - **Cross-sectional area.** In elderly controls with no recorded hearing loss (aged 67–94),
    the mean area per turn on mid-modiolar sections was **6535–9105 µm²**, largest at the base
    (Kurata et al. 2016, abstract).
  - **Volume.** Total strial volume was **0.56 ± 0.054 mm³** (5 cochleae, mean age 51), about
    60 % of it in the basal turn (Pillutla et al. 2019, full text).
  - **Derived thickness.** Dividing the area by the stria's vertical extent in our model gives a
    radial thickness of roughly **0.02–0.04 mm**. The current placeholder of 0.03 mm is consistent
    with that.
- **Spiral ligament: no human thickness or extent was found** in any abstract or full text we
  could open. Its cell types and K⁺-recycling role are well documented, but mostly in the
  gerbil. The trend that it is more cellular at the base is also from the gerbil, and it concerns
  cell abundance, not thickness. **Keep its geometry `illustrative`.**
- **Spiral limbus: no human dimension was found.** Its role is documented: the tectorial
  membrane attaches to it through interdental cells (mouse). In humans, the attachment between
  the tectorial membrane and the limbus lies above a moving soft-tissue "bridge", not above
  stationary bone (Raufer et al. 2019). **Keep its geometry `illustrative`.**
- **Both statements already used in the app are now verified** (see
  [Statements already in the app](#statements-already-in-the-app)):
  - The otic capsule ossifies endochondrally (Declau et al. 1989; Sanverdi et al. 2015).
  - Otosclerosis involves "abnormal bone remodeling in the otic capsule" (Babcock & Liu 2018).
- **Correction to [otic-capsule.md](./otic-capsule.md).** The J Laryngol Otol fetal histology
  paper is from **1989**, not "c. 2007": Declau F et al., 103(12):1113–21.

## Verification levels used here

- `bibliographic`: title, journal, year, volume and pages confirmed on the PubMed record or by
  Crossref.
- `values-from-abstract`: in addition, the value or statement was read in the abstract on the
  PubMed record.
- `values-from-full-text`: the value or statement was read in the open-access full text, served
  by PMC's OAI-PMH service. This is stronger than `values-from-abstract`, but it is not one of
  the two levels in references.md. Record it as `values-from-abstract` with a note, or add it
  as a third level.
- `unverified`: standard anatomy or a commonplace that we did not find in a source we opened.

## Findings

### Spiral ligament

| #   | Claim                                                                                                                                                                                                                                                                                                                                                                                      | Source                                                                                                                                                                  | Verification                     |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| L1  | The lateral-wall fibrocytes are classed into types by their ion-transport enzymes and position: type I under the stria; type II under the outer sulcus and spiral prominence; type III next to bone in the inferior ligament; type IV more superficial in the inferior ligament. There are also suprastrial fibrocytes. **Gerbil.**                                                        | Spicer & Schulte 1991                                                                                                                                                   | values-from-abstract             |
| L2  | Spiral ligament fibrocytes become less abundant from base to apex. Suprastrial and limbal fibrocytes do not. **Gerbil**, and this is about cell abundance, not tissue thickness                                                                                                                                                                                                            | Spicer & Schulte 1991                                                                                                                                                   | values-from-abstract             |
| L3  | K⁺ recycling: type II, IV and V fibrocytes take up K⁺ from perilymph and from outer sulcus cells. They pass it through gap junctions to type I fibrocytes and the strial basal cells. Type I and IIb fibrocytes are more numerous towards the base, consistent with a larger K⁺ flux there. The ligament reaches into the scala tympani perilymph ("inferior spiral ligament"). **Gerbil** | Spicer & Schulte 1996                                                                                                                                                   | values-from-abstract             |
| L4  | In the **human** lateral wall, Claudin-11-expressing cells wall off the stria. The wall extends from the **suprastrial region** to the superior epithelium of the **spiral prominence**. Type V fibrocytes of the suprastrial region face the **scala vestibuli**. The spiral prominence contains capillaries                                                                              | Liu et al. 2017 (human cochleae removed at meningioma surgery)                                                                                                          | values-from-full-text            |
| L5  | **Human**: Na,K-ATPase α1 is found in the stria vascularis and in type I, II and IV fibrocytes of the spiral ligament                                                                                                                                                                                                                                                                      | Stephenson et al. 2021                                                                                                                                                  | values-from-abstract             |
| L6  | **Human**: in cochlear otosclerosis, the spiral ligament can hyalinize. This correlated with strial atrophy, most often in the posterior basal turn (88 %). The authors measured "spiral ligament width", but **no value is given in the abstract**                                                                                                                                        | Doherty & Linthicum 2004                                                                                                                                                | values-from-abstract (no number) |
| L7  | **Human**: fibrocyte loss in the spiral ligament increases with age. "Degeneration of stria vascularis due to aging appears to be slower than spiral ligament"                                                                                                                                                                                                                             | Kusunoki et al. 2004                                                                                                                                                    | values-from-abstract             |
| L8  | Radial thickness of the human spiral ligament, its vertical extent above Reissner's membrane and below the basilar membrane, and how these change from base to apex                                                                                                                                                                                                                        | Not found. Pau et al. 2007 (10 human temporal bones) say only that the lateral soft-tissue layer is "sufficiently thick" to act as a barrier for an endosteal electrode | **unverified (no value)**        |
| L9  | The basilar membrane attaches laterally to the spiral ligament at the **basilar crest** (crista basilaris)                                                                                                                                                                                                                                                                                 | Standard anatomy. No source we opened names it                                                                                                                          | **unverified**                   |

### Stria vascularis

| #   | Claim                                                                                                                                                                                                                                                                                                            | Source                                                            | Verification                                                   |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- | -------------------------------------------------------------- |
| S1  | The stria vascularis is a highly vascularized tissue lining the lateral wall. It maintains cochlear fluid homeostasis, generates the endocochlear potential and acts as a blood–labyrinth barrier                                                                                                                | Thulasiram et al. 2022 (review)                                   | values-from-abstract                                           |
| S2  | It has three cell layers. Marginal cells face the endolymph and secrete K⁺ into it. The intermediate layer contains melanocyte-like cells, pericytes and capillaries. Basal cells are coupled to the spiral ligament fibrocytes                                                                                  | Thulasiram et al. 2022                                            | values-from-full-text                                          |
| S3  | **Human**: a stratified epithelium in the lateral wall of the scala media, with three layers (marginal, intermediate, basal) and capillaries among the cells. The spiral prominence lies below it                                                                                                                | Pillutla et al. 2019                                              | values-from-full-text                                          |
| S4  | Endolymph is about 157 mM K⁺ and 1.3 mM Na⁺. Perilymph is about 4.2–6.0 mM K⁺ and 141–148 mM Na⁺. The endocochlear potential is **+80 to +100 mV**                                                                                                                                                               | Thulasiram et al. 2022, citing primary work                       | values-from-full-text (a review, not a measurement)            |
| S5  | Cochlear fluid homeostasis and the endocochlear potential, reviewed (K⁺ secretion and cycling, gap junctions)                                                                                                                                                                                                    | Wangemann 2006                                                    | bibliographic (the abstract gives no mV value)                 |
| S6  | **Human, sourced numbers**: mean (SD) strial cross-sectional area in **controls** aged 67–94. Lower basal 8790 (1893), upper basal 9105 (2700), lower middle 7269 (2181), upper middle 7206 (2258), apical 6535 (2454) µm². People with presbycusis had significantly less: 6614, 6387, 5140, 5583 and 4286 µm²  | Kurata et al. 2016                                                | values-from-abstract                                           |
| S7  | **Human, sourced numbers**: total strial volume **0.56 ± 0.054 mm³** (Cavalieri estimator; 5 cochleae, aged 31–72, mean 51). The volume falls from base to apex. In the 31-year-old: basal 0.33, middle 0.16, apical 0.09 mm³; similar in the others (basal 0.30–0.41 mm³). Strial capillaries total 289 ± 73 mm | Pillutla et al. 2019                                              | values-from-abstract (total); values-from-full-text (per turn) |
| S8  | Infants have a significantly larger strial area than the elderly                                                                                                                                                                                                                                                 | Kusunoki et al. 2004                                              | values-from-abstract                                           |
| S9  | Loss of strial cross-sectional area correlated directly with hearing loss in ears where strial atrophy was the main lesion                                                                                                                                                                                       | Pauler et al. 1988                                                | values-from-abstract                                           |
| S10 | Schuknecht's four types of presbycusis are sensory, neural, strial and cochlear conductive. A **flat audiogram** indicates strial presbycusis                                                                                                                                                                    | Schuknecht & Gacek 1993                                           | values-from-abstract                                           |
| S11 | **Counterpoint**: in 120 human ears, hair-cell loss predicted the degree of age-related hearing loss. Adding strial damage did not improve the prediction, and audiogram slope was not diagnostic of strial degeneration                                                                                         | Wu et al. 2020                                                    | values-from-abstract                                           |
| S12 | The endocochlear potential is larger in the base, possibly because more K⁺ flows through the basal spiral ligament. **Gerbil**                                                                                                                                                                                   | Spicer & Schulte 1996                                             | values-from-abstract                                           |
| S13 | The stria's radial thickness in µm, and its vertical extent as a fraction of the scala media's lateral wall                                                                                                                                                                                                      | Not found directly. See the derivation under Suggested parameters | **unverified (no direct value)**                               |

### Spiral limbus

| #   | Claim                                                                                                                                                                                                                                                                                                                                | Source                                                                                                                                                                                                     | Verification                                        |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| M1  | The tectorial membrane is acellular, made mostly of type II collagen and α- and β-tectorin. Medially it is attached to the spiral limbus through a dense thin matrix rich in tectorins, probably bound to the membranes of the **interdental cells**. **Mouse**                                                                      | Andrade et al. 2016                                                                                                                                                                                        | values-from-abstract                                |
| M2  | **Human**: in the classic view, the tectorial membrane attaches to the limbus above a stationary osseous spiral lamina. At the human cochlear base, the attachment instead lies above a soft-tissue "bridge" between the lamina and the basilar membrane, which moves. The lamina itself moves like a plate hinged near the modiolus | Raufer et al. 2019                                                                                                                                                                                         | values-from-abstract                                |
| M3  | Limbal fibrocytes are a separate population. They show ion-transport enzymes, and unlike spiral ligament fibrocytes they do not become fewer towards the apex. **Gerbil**                                                                                                                                                            | Spicer & Schulte 1991                                                                                                                                                                                      | values-from-abstract                                |
| M4  | Reissner's membrane attaches medially on the spiral limbus. The limbus overhangs the **inner (spiral) sulcus**, the groove between the limbus and the organ of Corti                                                                                                                                                                 | Standard anatomy, not confirmed in a source we opened. Raftenberg 1990 (J Acoust Soc Am 87:2606–2620, found via Crossref) models endolymph flow "in the inner spiral sulcus", which confirms only the term | **unverified** (term only: bibliographic, Crossref) |
| M5  | Size of the human spiral limbus (radial width, height) and how it changes from base to apex                                                                                                                                                                                                                                          | Not found                                                                                                                                                                                                  | **unverified (no value)**                           |

## Suggested parameters

Model geometry at the base → apex: half-width _w_ = 0.95 → 0.45 mm, upper half-height
0.85·_w_. Reissner's membrane meets the lateral wall at 0.55 of the upper half-height, i.e.
0.44 → 0.21 mm above the partition. With `stria_lower_end` = 0.25, the stria spans 75 % of that:
**≈0.33 mm at the base and ≈0.16 mm at the apex.**

| Parameter                                                  | Value                    | Tag          | Note                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------------------------------------------------- | ------------------------ | ------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `stria_thickness`                                          | 0.03 mm (keep)           | qualitative  | Derived as area ÷ drawn height. Kurata 2016 control areas (6535–9105 µm², elderly) give ≈0.026 mm at the base (8790 µm² ÷ 0.33 mm) and ≈0.04 mm at the apex (6535 µm² ÷ 0.16 mm). Pillutla 2019's volume (0.56 mm³) spread over a ≈38 mm lateral wall gives ≈0.015 mm², i.e. ≈0.045 mm at the base. Real values lie in this range, so 0.03 mm is "roughly true", but it comes out of our illustrative height. A constant value is fine; any base→apex variation lies inside the scatter. |
| Strial cross-sectional area (check, not a generator input) | 0.0065–0.0091 mm²        | sourced      | Kurata et al. 2016, controls aged 67–94. Elderly ears: younger and infant ears are larger (Kusunoki 2004). A generator test could assert that the drawn strial area per section falls within ≈0.005–0.02 mm², the range covered by Kurata 2016 and Pillutla 2019.                                                                                                                                                                                                                        |
| `stria_lower_end`                                          | 0.25 (keep)              | illustrative | The spiral prominence lies below the stria (L4, S3), but no proportion was found.                                                                                                                                                                                                                                                                                                                                                                                                        |
| Stria upper end                                            | at Reissner's attachment | qualitative  | The stria lines the scala media and the suprastrial region lies above it (L4). The stria does not continue into the scala vestibuli.                                                                                                                                                                                                                                                                                                                                                     |
| `spiral_ligament_thickness_base` / `_apex`                 | 0.25 / 0.12 mm (keep)    | illustrative | No human value. That it is thicker at the base is plausible but **unverified**: the gerbil data are about cell abundance (L2, L3), not thickness. Keep the ligament clearly thicker than the stria so the two read as separate layers. Remove "PLACEHOLDER" from the notes and say "no measured human value; chosen for legibility".                                                                                                                                                     |
| `spiral_ligament_extent`                                   | 70° (keep)               | illustrative | Topology: the ligament reaches above Reissner's attachment (suprastrial region, facing the scala vestibuli: L4, human) and below the basilar membrane into the scala tympani (L3, gerbil). The angle is ours. It must exceed the angle of Reissner's lateral attachment so that a suprastrial part exists.                                                                                                                                                                               |
| `spiral_ligament_taper`                                    | 0.3 (keep)               | illustrative | Crescent shape, thickest near the partition. No source for the profile.                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `limbus_width`, `limbus_height`                            | 0.35, 0.08 mm (keep)     | illustrative | No human dimension found (M5). Topology (qualitative): it sits on the upper surface of the lamina at the medial end of the scala media, carries the tectorial membrane's attachment (M1, M2), and Reissner's membrane meets it medially (M4, unverified). Remove "PLACEHOLDER" from the notes.                                                                                                                                                                                           |
| `min_drawn_thickness`                                      | 0.03 mm (keep)           | illustrative | Rendering. It roughly equals the derived strial thickness, so the stria is drawn near true scale. Reissner's membrane and the tectorial attachment are far thinner in reality.                                                                                                                                                                                                                                                                                                           |
| `geometry.status` for all three structures                 | `illustrative`           | —            | The stria's thickness is research-informed, but its height, the ligament and the limbus are not. Revisit `research-informed` for the stria only if its height also gets a source.                                                                                                                                                                                                                                                                                                        |

## Suggested info-panel text

**Spiral ligament**

> The spiral ligament is a band of fibrous connective tissue that lines the bony outer wall of
> the cochlear canal. It runs above and below the cochlear duct. Its cells (fibrocytes) take
> potassium back up from the fluid bathing the hair cells and pass it towards the stria
> vascularis, so it can be reused. The basilar membrane is anchored to it. Its thickness here is
> illustrative, not measured.

Clinical sentence (well supported, human): _In cochlear otosclerosis the spiral ligament can
become scarred (hyalinized), and this goes with atrophy of the stria vascularis and sensorineural
hearing loss (Doherty & Linthicum 2004)._

**Stria vascularis**

> The stria vascularis is a thin, blood-vessel-rich layer of three cell types on the outer wall
> of the cochlear duct. It pumps potassium into the endolymph and creates the endocochlear
> potential, about +80 to +100 mV, which is the "battery" that drives the hair cells. It is drawn
> at roughly true thickness, a few hundredths of a millimetre.

Clinical sentence (human): _With age the stria can shrink ("strial presbycusis"), classically
linked to a flat hearing loss, although a large autopsy study found that loss of hair cells
explains most age-related hearing loss (Schuknecht & Gacek 1993; Wu et al. 2020)._

**Spiral limbus**

> The spiral limbus is a thickened pad of connective tissue on the bony shelf (osseous spiral
> lamina), at the inner edge of the cochlear duct. The tectorial membrane, the gel layer that
> lies over the hair cells, is anchored to it by its surface cells (interdental cells). Its size
> here is illustrative.

(Add "Reissner's membrane attaches at its inner edge" only once M4 is verified. No clinical
sentence is suggested: none was found well supported.)

## References worth adding to `src/content/references.ts`

All confirmed on the PubMed record (MEDLINE format: authors, title, journal, year, volume, issue,
pages, DOI, PMID, PMCID).

| Id             | Citation                                                                                                                                                                                                                                                                    | Use                                                     | Verified                                             |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- | ---------------------------------------------------- |
| kurata2016     | Kurata N, Schachern PA, Paparella MM, Cureoglu S. _Histopathologic evaluation of vascular findings in the cochlea in patients with presbycusis._ JAMA Otolaryngol Head Neck Surg 2016;142(2):173–8. doi:10.1001/jamaoto.2015.3163. PMID 26747711                            | Strial area 6535–9105 µm² (controls)                    | values-from-abstract                                 |
| pillutla2019   | Poorna Pillutla SV, Kaur C, Roy TS, Jacob TG. _Estimation of volume of stria vascularis and the length of its capillaries in the human cochlea._ J Microsc Ultrastruct 2019;7(3):117–123. doi:10.4103/JMAU.JMAU_12_19. PMID 31548922, PMC6753699                            | Strial volume 0.56 mm³; three layers                    | values-from-abstract; per-turn values from full text |
| thulasiram2022 | Thulasiram MR, Ogier JM, Dabdoub A. _Hearing function, degeneration, and disease: spotlight on the stria vascularis._ Front Cell Dev Biol 2022;10:841708. doi:10.3389/fcell.2022.841708. PMID 35309932, PMC8931286                                                          | Function, three layers, EP +80–100 mV                   | values-from-full-text                                |
| liu2017        | Liu W, Schrott-Fischer A, Glueckert R, Benav H, Rask-Andersen H. _The human "cochlear battery" – Claudin-11 barrier and ion transport proteins in the lateral wall of the cochlea._ Front Mol Neurosci 2017;10:239. doi:10.3389/fnmol.2017.00239. PMID 28848383, PMC5554435 | Human lateral-wall topology                             | values-from-full-text                                |
| spicer1996     | Spicer SS, Schulte BA. _The fine structure of spiral ligament cells relates to ion return to the stria and varies with place-frequency._ Hear Res 1996;100(1–2):80–100. doi:10.1016/0378-5955(96)00106-2. PMID 8922982                                                      | K⁺ recycling, fibrocyte types (gerbil)                  | values-from-abstract                                 |
| doherty2004    | Doherty JK, Linthicum FH Jr. _Spiral ligament and stria vascularis changes in cochlear otosclerosis: effect on hearing level._ Otol Neurotol 2004;25(4):457–64. doi:10.1097/00129492-200407000-00010. PMID 15241221                                                         | Clinical sentence, spiral ligament                      | values-from-abstract                                 |
| schuknecht1993 | Schuknecht HF, Gacek MR. _Cochlear pathology in presbycusis._ Ann Otol Rhinol Laryngol 1993;102(1 Pt 2):1–16. doi:10.1177/00034894931020S101. PMID 8420477                                                                                                                  | Strial presbycusis                                      | values-from-abstract                                 |
| wu2020         | Wu PZ, O'Malley JT, de Gruttola V, Liberman MC. _Age-related hearing loss is dominated by damage to inner ear sensory cells, not the cellular battery that powers them._ J Neurosci 2020;40(33):6357–6366. doi:10.1523/JNEUROSCI.0937-20.2020. PMID 32690619, PMC7424870    | Counterpoint on strial presbycusis                      | values-from-abstract                                 |
| andrade2016    | Andrade LR, Salles FT, Grati M, Manor U, Kachar B. _Tectorins crosslink type II collagen fibrils and connect the tectorial membrane to the spiral limbus._ J Struct Biol 2016;194(2):139–46. doi:10.1016/j.jsb.2016.01.006. PMID 26806019                                   | Tectorial membrane–limbus attachment (mouse)            | values-from-abstract                                 |
| raufer2019     | Raufer S, Guinan JJ Jr, Nakajima HH. _Cochlear partition anatomy and motion in humans differ from the classic view of mammals._ Proc Natl Acad Sci U S A 2019;116(28):13977–13982. doi:10.1073/pnas.1900787116. PMID 31235601                                               | Human limbus/tectorial attachment context               | values-from-abstract                                 |
| declau1989     | Declau F, Jacob W, Dorrine W, Appel B, Marquet J. _Early ossification within the human fetal otic capsule: morphological and microanalytical findings._ J Laryngol Otol 1989;103(12):1113–21. doi:10.1017/s0022215100111156. PMID 2614225                                   | Otic capsule: endochondral layer                        | values-from-abstract                                 |
| babcock2018    | Babcock TA, Liu XZ. _Otosclerosis: from genetics to molecular biology._ Otolaryngol Clin North Am 2018;51(2):305–318. doi:10.1016/j.otc.2017.11.002. PMID 29502723                                                                                                          | Otosclerosis = abnormal remodelling of the otic capsule | values-from-abstract                                 |

Optional extras, also confirmed on PubMed:

- Kusunoki T, Cureoglu S, Schachern PA, Baba K, Kariya S, Paparella MM. Otolaryngol Head Neck
  Surg 2004;131(6):897–903. doi:10.1016/j.otohns.2004.05.022. PMID 15577787.
- Pauler M, Schuknecht HF, White JA. Laryngoscope 1988;98(7):754–9.
  doi:10.1288/00005537-198807000-00014. PMID 3386381.
- Spicer SS, Schulte BA. Hear Res 1991;56(1–2):53–64. doi:10.1016/0378-5955(91)90153-z.
  PMID 1663106.
- Wangemann P. J Physiol 2006;576(Pt 1):11–21. doi:10.1113/jphysiol.2006.112888. PMID 16857713.
- Sanverdi SE, Ozgen B, Dolgun A, Sarac S. AJNR Am J Neuroradiol 2015;36(1):171–5.
  doi:10.3174/ajnr.A4128. PMID 25234034.
- Stephenson R et al. Hear Res 2021;400:108113. doi:10.1016/j.heares.2020.108113.
  PMID 33221698.

## Statements already in the app

- **(a) The otic capsule forms by endochondral ossification: verified.**
  - Declau et al. 1989 (values-from-abstract) studied the human fetal capsule at 16–23 weeks.
    The endosteal and periosteal layers form by intramembranous ossification. The "enchondral
    layer is made up of fibrillar bone, laid down around the calcified cartilage remnants".
  - Sanverdi et al. 2015 (values-from-abstract): "Endochondral ossification of the otic capsule
    is a process that continues postnatally". On CT, incomplete ossification is a normal finding
    in children.
  - Precise wording for the app: _the bulk (middle layer) of the capsule forms by endochondral
    ossification, before birth and continuing into childhood._ "Before birth" alone is slightly
    too strong.
- **(b) Otosclerosis is a disorder of bone remodelling in the otic capsule: verified.**
  - Babcock & Liu 2018 (values-from-abstract): "a complex disease with a variety of potential
    pathways contributing to the development of abnormal bone remodeling in the otic capsule".
  - Rudic et al. 2015, Hear Res 330(Pt A):51–6, PMID 26276418 (bibliographic): "a complex
    disease of the human otic capsule".

## Unverified

- **No human value** for the spiral ligament's radial thickness, its vertical extent (suprastrial
  and infrastrial reach), or how it changes from base to apex. Doherty & Linthicum 2004 measured
  ligament width; the numbers may be in the full text, which we could not open. Kurata 2016,
  Kusunoki 2004 and Pauler 1988 may report more in their full texts, which were not available.
- **The stria's radial thickness and vertical extent** were not measured directly. The ≈0.02–0.04
  mm range is our derivation from sourced areas and our own illustrative height.
- **Spiral limbus size, and the inner sulcus's size**: nothing found. That Reissner's membrane
  attaches medially on the limbus is standard anatomy, not verified in a source we opened.
- **"Basilar crest"** as the lateral attachment of the basilar membrane is standard anatomy, not
  verified.
- **The size of the human spiral prominence**: nothing found. Its existence and vessels are
  verified (Liu 2017).
- **Raufer et al. 2019** probably has dimensions of the human "bridge" and limbus region in its
  full text or SI appendix. PMC's OAI did not serve it (not in the open-access subset).
- **Access limits**: PubMed throttled repeated requests with reCAPTCHA, and PMC article pages
  are behind a browser check. Only open-access full texts (via OAI) were read. Reaching more full
  texts would need `www.ncbi.nlm.nih.gov` or `www.ebi.ac.uk` (Europe PMC), which this session's
  network does not allow.
