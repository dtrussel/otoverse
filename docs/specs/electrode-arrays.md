# Spec: Cochlear implant electrode arrays (#11)

Agreed through `/grill-with-docs` on 2026-12-27. Parent issue: #11, tickets #41–#44. This file is
the reference copy of the parent spec issue.

## Problem Statement

The Cochlea Explorer names cochlear implants in its texts, but shows none. A learner cannot see
where an electrode array lies, how far it reaches, how a lateral-wall array differs from a
perimodiolar one, or which frequencies belong to the places its contacts reach.

## Solution

An **Implant** choice at the top of the structures panel: None (the default), Lateral wall or
Perimodiolar. The chosen generic array appears in its final position in the scala tympani,
entering through the round window. Its details list every contact with its angular insertion depth
and place frequency. Pointing at a contact, or selecting it, in the model or in the table,
highlights it in both and shows its values beside it.

## User Stories

1. As a student, I want to add an array to the cochlea, so that I see where an implant lies.
2. As a student, I want to switch between a lateral-wall and a perimodiolar array, so that I can
   compare their course and depth.
3. As a student, I want no array by default, so that the anatomy stays uncluttered.
4. As a student, I want to see the array enter through the round window, so that I understand the
   route.
5. As a student, I want each contact's angular insertion depth, so that I can relate it to the
   cochlea's turns.
6. As a student, I want each contact's place frequency, so that I can relate the array to tonotopy.
7. As a student, I want to be told that this is neither the processor's frequency nor the pitch
   heard, so that I don't draw the wrong conclusion.
8. As a student, I want the array in the mid-modiolar section, so that I see its place in the scala
   tympani.
9. As a student, I want the array in the left ear too, so that both ears work alike.
10. As a teacher, I want a link that opens one array with one contact selected, so that I can point
    a class to it.
11. As a keyboard or screen reader user, I want every contact and its values in a real table with
    real buttons, so that I miss nothing shown in 3D.
12. As a phone user, I want the choice and the table in the existing bottom sheet, so that they fit
    a narrow screen.
13. As a critical reader, I want to see which values are measured and which are drawn by choice, so
    that I don't take the model for a device drawing.
14. As a visitor who doesn't want an implant, I want the first load to stay as fast as it is.

## Scientific basis

Checked on 2026-12-27 on PubMed or PMC. At implementation, each reference that is used gets its
entry in `docs/science/references.md`, and a research note records the full tables.

| Fact                                                                                                                        | Source                                                       | Read as   | Use                                                    |
| --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ | --------- | ------------------------------------------------------ |
| Mean angle of each of 12 contacts, Flex28, 48 ears, from the apex: 558, 478, 409, 355, 308, 261, 208, 160, 118, 81, 49, 21° | Canfarotta et al. 2020, Table 3 (PMID 32205726, PMC8407755)  | full text | Lateral-wall contact angles: `sourced`                 |
| Most apical contact of Contour Advance: mean 381° (SD 51, range 267–494), 44 ears                                           | Landsberger et al. 2015, Table 1 (PMID 25860624, PMC4549170) | full text | Perimodiolar deepest contact: `sourced`                |
| Other studies of the same array: means 348–469°                                                                             | the same table                                               | full text | Stated as the spread between studies                   |
| A slim perimodiolar array has 22 contacts                                                                                   | PMID 38880958                                                | abstract  | Perimodiolar contact count: `sourced`                  |
| Lateral wall to array, radially: 0.69 mm at 90°, falling to 0.34 mm at 360° (lateral-wall array)                            | PMID 41592188                                                | abstract  | Lateral-wall array's course: `sourced` at those angles |
| Mean distance from contact to modiolus: 0.47 mm (precurved), 1.15 mm (straight), 137 ears                                   | Davis et al. 2016 (PMID 26649603, PMC4675044)                | abstract  | Perimodiolar course; plausibility check of the other   |
| Active lengths of 23.1–26.4 mm for FLEX28 and STANDARD arrays                                                               | Berg et al. 2021 (PMID 33940865, PMC8062138)                 | abstract  | Plausibility check of the lateral-wall array's length  |

**Changed on 2026-12-28**, at the owner's wish: the arrays look like real ones, with sourced cross-sections, single, paired
and half-band contacts, wires, clear silicone and platinum. The sources are in the
[research note](../science/research/electrode-arrays.md#shape). Where this spec says otherwise, that holds.

**Not found, so `illustrative`:** the angles of the other 21 perimodiolar contacts, the height of the arrays in the scala
tympani, and the lead.

**Limits to state in the documentation.** The angles are means over ears of different sizes, so no
single ear has them all. The studies define 0° on images of patients, close to but not identical
with our round window centre. The perimodiolar count and depth are of one device (Rau 2015, Landsberger 2015).

**Checked against the model.** Between 21° and 558°, a line 0.5 mm inside the lateral wall is
23.7 mm long. The model's place frequencies lie within about 7 % of those Canfarotta et al. derive
from the spiral ganglion map (280 against 296 Hz at 558°).

## Implementation Decisions

Points marked _(clarified)_ were made precise during implementation.

**Geometry**

- Two generic arrays, no product names in the interface. References name the devices measured.
- The Python generator builds them offline in the OCF (ADR-0001), from tagged parameters. One
  fixed insertion each; no depth slider.
- 12 contacts on the lateral-wall array, at the published angles, and 22 on the perimodiolar one. Only
  the latter are evenly spaced along the array, between the deepest contact and the most basal one,
  whose angle is illustrative _(clarified)_.
- The array passes through the round window, with a short lead ending just outside. The window is
  shown as it is, without an opening.
- Both arrays lie wholly inside the scala tympani from the window on, and touch neither the
  partition nor the modiolus. If a sourced distance does not fit the model's scala, the array stays
  inside and the deviation is documented.
- Each array has its own asset file, loaded when it is first chosen, and its own manifest data, which
  is part of the initial bundle _(clarified)_. The cochlea's GLB stays byte-identical. The place frequency is computed in the app from each contact's
  position along the basilar membrane, which the manifest holds, so there is one Greenwood function.

**Behaviour**

- The state gains the chosen array (none by default) and the selected contact. One array at a time.
- Choosing an array opens its details and makes the structures that cover it more see-through, as
  Tonotopy does. The camera stays where it is. Choosing None removes the array and its
  selection; opacities stay until Reset, as with Tonotopy.
- On a phone, choosing keeps the list open, so that the arrays can be tried in a row; the details are
  one tap away _(clarified)_.
- A selected contact that something hides shows faintly through it _(clarified)_.
- Selecting a structure while an array is shown shows the structure's details and keeps the array.
  Clicking the array, or its entry in the panel, brings its details back.
- Changing the array clears the selected contact: contact 5 of one is not contact 5 of
  the other.
- Isolate and Show all act on the cochlea's structures only, so a single structure
  can be seen together with the array.
- Contacts are numbered from the apex: 1 is the deepest. A note says manufacturers differ.
- The section clips and caps the array like a structure. Contacts on the clipped side cannot be
  picked in the model, but stay in the table. Selecting one there does not turn the section off.
- The left ear mirrors the array at runtime (ADR-0006); angles and frequencies are the same.
- If the array's file fails to load, the panel says so and offers to try again; the cochlea keeps
  working.
- Deep links gain the array and the contact, written only when set (ADR-0004). Existing links keep
  their meaning; unknown arrays and contacts are ignored.

**Content**

- Both arrays show the geometry status **Illustrative**. The details say which angles are measured
  and which are spaced by us, and define place frequency with its two caveats. The text also
  mentions that the spiral ganglion follows its own map (Stakhovskaya et al. 2007).
- No statement about which array is better, and no device or fitting advice.

## Testing Decisions

Existing seams only, testing what a user or a consumer of the asset can see:

- **Generator** (`unittest`): contact counts and angles; each array watertight and inside the scala
  tympani; distances and length against the sourced values; reproducible output; cochlea unchanged.
- **Domain** (Vitest, test first): choosing an array and a contact, links there and back, links from
  before the change, malformed links.
- **Content**: manifest and texts agree; every parameter is tagged; references exist.
- **Panels** (Testing Library): the choice, the table, selecting a contact, the notes.
- **End to end** (Playwright, desktop, tablet and mobile): choose an array, select a contact in the
  table and in the model, open a link, switch ears, show the section, with the axe audit.
- **Budgets**: initial JS stays within 110 kB gzipped; no array file is fetched before it is chosen.

## Out of Scope

- The insertion animation (roadmap item 12) and any depth slider.
- Mid-scala arrays, cochleostomy, and real products.
- The implant's receiver, processor, processor frequencies, and simulated sound or stimulation.
- Insertion trauma, scalar translocation and tip fold-over.
- The middle ear and the course of the lead beyond the window.

## Further Notes

Tickets, in order (the last needs only the second):

1. Research note, references, and the lateral-wall array from the generator, with its tests.
2. The Implant choice, on-demand loading, section, mirroring and links, with the lateral-wall array.
3. The contact table, highlighting and values beside the contact.
4. The perimodiolar array.
