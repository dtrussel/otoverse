# Research: otic capsule

Date: 2026-12-19. Purpose: support adding the otic capsule (the bone around the cochlea) as a
structure in the Cochlea Explorer. Conventions follow [references.md](../references.md) and
[cochlea-model.md](../cochlea-model.md).

## Summary

- **No primary source could be read in this session.** WebFetch failed with DNS resolution
  errors (the host is outside the session's allowed network) for every host tried:
  `pmc.ncbi.nlm.nih.gov`, `www.ajnr.org`, `research.regionh.dk`, `www.cambridge.org`. Only the
  WebSearch tool worked. It returns search-engine summaries of pages, not the pages themselves.
- **No claim below reaches `bibliographic` or `values-from-abstract`.** Every entry is marked
  `search-snippet`: a search result pointed to a plausible primary source, but we did not see the
  title, journal, volume or pages on the publisher's or PubMed's record. **Do not add any of these
  to `src/content/references.ts` until someone confirms them against the primary record.**
- What the snippets suggest, provisionally:
  - The capsule ossifies endochondrally from multiple centres. "As many as fourteen" goes back to
    Bast (1944), as summarised by a reprint archive.
  - The mature capsule has three bone layers: endosteal, endochondral and periosteal.
  - **"Does not remodel after birth" is an overstatement.** The Copenhagen group's
    tetracycline-labelling work describes remodelling as _very low_ rather than absent. It is
    inhibited near the inner ear, probably by osteoprotegerin (OPG) from the inner ear, and
    increases with distance from the perilymphatic space.
  - "Densest bone in the body" shows up in secondary or summary text only. No measured comparison
    was found.
- **No usable dimensions** were found for the thickness of the capsule around the turns, of the
  interscalar septum, or of the outer cochlear "shell". The one value found (≈1.8 mm on clinical
  CT, at one specific site near the oval window/fissula region) is unverified, comes from a
  different site and method, and should not drive the model.
- **Recommendation:** tag all capsule geometry `illustrative`. Tag one or two topology choices
  `qualitative`, once a textbook or primary record confirms them (see below).

## Findings

Verification levels: `bibliographic` and `values-from-abstract` as in references.md;
`search-snippet` = seen only in a search-engine summary, **not verified**.

| #   | Claim                                                                                                                                                                                                                                                                                                         | Candidate source (as named in search results; details unconfirmed)                                                                                                                                                                                                                                              | Verification                                                            |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| 1   | The otic capsule forms by endochondral ossification of a cartilaginous capsule                                                                                                                                                                                                                                | Multiple results, including a fetal human histology paper in J Laryngol Otol (Cambridge, "Early ossification within the human fetal otic capsule: morphological and microanalytical findings", fetuses 16–23 weeks; since identified as Declau et al. 1989, see lateral-wall-and-limbus.md)                     | search-snippet                                                          |
| 2   | "As many as fourteen" ossification centres have been described in the cartilaginous otic capsule                                                                                                                                                                                                              | Bast TH, 1944, "Perichondrial ossification and the fate of the perichondrium with special reference to that of the otic capsule". Seen only as a reprint summary on the UNSW Embryology site (a secondary host, not the journal)                                                                                | search-snippet                                                          |
| 3   | The mature capsule has three bone layers: outer periosteal, middle endochondral (bone formed from cartilage, containing calcified cartilage remnants), inner endosteal                                                                                                                                        | A review indexed on PMC (PMC2865695, title not confirmed) and a Taylor & Francis book chapter (doi 10.1201/9780203755327-12, as shown in the result URL, not confirmed)                                                                                                                                         | search-snippet                                                          |
| 4   | In the fetus, the endosteal and periosteal layers form by early intramembranous-type ossification. The enchondral layer is fibrillar bone laid down around calcified cartilage remnants                                                                                                                       | The fetal J Laryngol Otol paper in row 1                                                                                                                                                                                                                                                                        | search-snippet                                                          |
| 5   | Capsular remodelling is **very low, not zero**. Tetracycline label was found in adult endochondral capsule bone (1975 post-mortem study, 5 patients). Remodelling is "quantum based" (1992, 20 undecalcified bones). Secondary osteons are distributed centrifugally: fewer and smaller towards the inner ear | Copenhagen group (Sørensen, Bretlau, Frisch et al.), Acta Otolaryngol c. 1992–1994 (informahealthcare doi 10.3109/00016489209136840 and 10.3109/00016489409127318 appeared in result URLs, not confirmed)                                                                                                       | search-snippet                                                          |
| 6   | Osteoprotegerin produced in the inner ear may inhibit remodelling of the otic capsule. In Opg-knockout mice the capsule remodels abnormally and hearing is lost                                                                                                                                               | Zehnder AF et al., "Osteoprotegerin in the inner ear may inhibit bone remodeling in the otic capsule", Laryngoscope 2005 (title seen in a library catalogue record). Opg-knockout mouse paper, PubMed 16564235 (title seen: "Resorption of auditory ossicles and hearing loss in mice lacking osteoprotegerin") | search-snippet                                                          |
| 7   | Microdamage (microcracks) accumulates in the human otic capsule throughout life (241 temporal bones), consistent with low repair turnover                                                                                                                                                                     | University of Copenhagen record, "Prevalence, size and distribution of microdamage in the human otic capsule"                                                                                                                                                                                                   | search-snippet                                                          |
| 8   | "Densest bone in the body"                                                                                                                                                                                                                                                                                    | Appears as a sentence in summary-level text (one PMC article in results, not identified). No measured comparison with other bones found. Clinical CT: mean ≈2245 HU in otic capsules without otosclerosis (78 temporal bones; a PMC article, not identified)                                                    | search-snippet. Treat as **unverified**                                 |
| 9   | Capsule thickness on clinical CT, measured from the posterolateral cochlear margin at the junction of the basal and middle turns: mean 1.82 mm in normal-hearing people vs 3.08 mm in otosclerosis                                                                                                            | AJNR 2018;39(12):2350 (from result URL; title and authors not seen)                                                                                                                                                                                                                                             | search-snippet. Different site and method; not a lateral-wall thickness |
| 10  | The interscalar septum is the bony wall between cochlear turns. Its segments are named by the turns they separate. Defects cause "scala communis"                                                                                                                                                             | PMC2948661 (2010, scala communis morphometry; title not confirmed)                                                                                                                                                                                                                                              | search-snippet. **No thickness value found**                            |
| 11  | The modiolus is the conical central bony axis of the cochlea and contains the spiral ganglion and cochlear nerve fibres. The osseous spiral lamina is a bony shelf projecting from it. The cochlear canal winds about 2.5 turns around it                                                                     | Elsevier anatomy resource pages and a 2023 JARO µCT study of the human osseous spiral lamina (doi 10.1007/s10162-023-00904-3 from result URL, not confirmed)                                                                                                                                                    | search-snippet                                                          |
| 12  | Modiolus and osseous spiral lamina are part of the bony labyrinth, i.e. continuous with the capsule                                                                                                                                                                                                           | No source states this verbatim in what we saw. Standard anatomy, but here an **inference**                                                                                                                                                                                                                      | unverified                                                              |

### Q2: dimensions

Nothing usable was found. Specifically:

- **Lateral wall / capsule thickness around the turns:** no human value. A synchrotron study of
  the oim mouse measured capsule thickness, but that is a mouse model.
- **Interscalar septum thickness:** no value. Searches turned up only malformation papers
  (scala communis, incomplete partition type II), which describe the septum qualitatively.
- **Outer shell size relative to the canal:** no value.
- **Osseous spiral lamina thickness and width** have been measured by µCT (JARO 2023, row 11).
  That paper might help later with the existing partition geometry, but we have no numbers from
  it.

### Q3: modiolus, hook and round window

- The modiolus and osseous spiral lamina belong to the bony cochlea (row 11). Treating them as
  continuous with the capsule is standard anatomy, but is not yet backed by a source we read
  (row 12).
- On the basal hook and round window niche, the searches returned nothing specific to the
  capsule. Since the model omits the hook (see cochlea-model.md), the capsule's basal end will
  also be an illustrative cap. Document it as such.

## Suggested parameter tags

| Capsule parameter                                                                               | Suggested tag                                                          | Rationale                                         |
| ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------- |
| Existence of a continuous bony shell enclosing all turns, merging with the modiolus at the core | qualitative (after a textbook confirms row 12), otherwise illustrative | Topology is standard anatomy. Magnitudes are ours |
| Shell wall thickness around the canal (lateral and superior/inferior)                           | illustrative                                                           | No verified human value                           |
| Interscalar septum thickness (bone filling between adjacent turns)                              | illustrative                                                           | No value found                                    |
| Outer envelope shape (e.g. offset of the canal surface, smoothed/convex hull)                   | illustrative                                                           | Purely a modelling choice                         |
| Thickness trend base → apex (if any)                                                            | illustrative                                                           | No source found for a trend                       |
| Basal end / closure near the round window                                                       | illustrative                                                           | Hook and niche not modelled                       |
| Rendering transparency / cutaway                                                                | n/a (rendering)                                                        | Not anatomy                                       |
| `geometry.status` for the structure                                                             | `illustrative`                                                         | Per AGENTS.md                                     |

Nothing should be tagged `sourced` on current evidence.

## Suggested educational description (info panel)

> The otic capsule is the hard, dense bone that encloses the inner ear. The cochlea is a
> spiral-shaped tunnel carved inside it, and its central core (the modiolus) and the thin bony
> shelf that supports the basilar membrane belong to the same bony framework. It forms before
> birth when a cartilage model turns into bone, and unlike most bone in the body it is
> renewed only very slowly afterwards. The shape shown here is a simplified shell; its
> thickness is illustrative, not measured.

The description avoids the unverified "densest bone", "14 centres" and "never remodels" claims.
Add them only after verification. The description could say "three layers" once row 3 is
confirmed.

## Unverified / could not reach

- **Unreachable hosts (DNS failure through the session proxy, one try each):**
  `pmc.ncbi.nlm.nih.gov`, `www.ajnr.org`, `research.regionh.dk`, `www.cambridge.org`. PubMed,
  Crossref, Europe PMC and Wikipedia are also blocked, according to the task brief, and were not
  retried. To verify, allow at least `pubmed.ncbi.nlm.nih.gov` and `pmc.ncbi.nlm.nih.gov` (or
  `api.crossref.org`) in the environment's network settings and re-run this research.
- Every row in Findings needs bibliographic confirmation: authors, title, journal, year, volume,
  pages and DOI.
- The "14 ossification centres" claim (Bast 1944): seen only in a third-party reprint summary.
- "Densest bone in the body": no measured comparison found. Possibly a textbook commonplace.
- "Does not remodel after birth": contradicted in degree by row 5. Use "remodels very slowly"
  instead.
- No human measurements of the capsule's lateral-wall, interscalar-septum or outer-envelope
  thickness.
- 0.13 %/year turnover figure (sometimes quoted for the capsule): not found in any result. Do
  not use.

## Used in the app: since verified

The two statements below were later verified (see
[lateral-wall-and-limbus.md](./lateral-wall-and-limbus.md), "Statements already in the app") and
are cited in the app: the capsule forms by endochondral ossification, before birth and
continuing into childhood (Declau et al. 1989; Sanverdi et al. 2015); otosclerosis is abnormal
bone remodelling in the otic capsule (Babcock & Liu 2018).
