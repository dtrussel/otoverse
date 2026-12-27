# Backlog

Actionable tickets derived from the [roadmap](./roadmap.md), in priority order. The source of
truth is GitHub Issues: publish this file once with `python3 tools/github/seed_issues.py`
(idempotent: it skips titles that already exist). After that, edit the issues, not this file.

Format: each `##` heading is one issue, the `Labels:` line sets its labels and the rest is the body.

## Validate cochlea geometry against published morphometry

Labels: roadmap, science, ready-for-human

Compare the generator's derived metrics (`basilarMembraneLength_mm`,
`lateralWallLengthToHelicotrema_mm`, `modelHeight_mm`) and its cross-section areas with published
human ranges, read from full texts. Record each source, value and comparison in
`docs/science/cochlea-model.md`.

**Acceptance:** a validation table with citations. Each parameter whose value changes is
re-tagged, and assets are regenerated.

## Verify references against full texts

Labels: roadmap, science, ready-for-human

Confirm the author lists and the exact values for every entry in `src/content/references.ts`.
Replace PubMed search links with confirmed DOIs or PMIDs, and update the `verified` field and
`docs/science/references.md`.

**Acceptance:** every reference is `full-text` verified or explicitly flagged.

## Model the basal hook and round window orientation

Labels: roadmap, geometry, ready-for-agent

Extend the spiral below 0° with a hook segment and orient the round window membrane according
to the literature (cite it). Keep 0° at the round window as defined in OCF.

**Acceptance:** generator tests cover the hook; the documentation's limitations list is updated;
the Round window view still frames the window.

## Variable scalar cross-sections along the spiral

Labels: roadmap, geometry, ready-for-agent

Replace the constant-aspect ellipse with cross-section profiles that vary with angle, based on
sourced data where available. Keep the partition, Reissner's membrane and the tonotopy `uv.x`
convention.

**Acceptance:** parameter provenance tags updated; signed-volume and anchor tests pass.

## Left/right chirality

Labels: roadmap, geometry, ready-for-agent

Show either ear: the generated model is a right ear (the default), mirrored at runtime with
corrected winding for the left (ADR-0006). Show the side in the UI and keep it in deep links
(`side=left`).

**Acceptance:** both sides are tested and selectable in the app, from one GLB; the default side
is documented with its source.

## Mobile layout with bottom sheet

Labels: roadmap, ux, ready-for-agent

Below 768 px, collapse the structure and information panels into a bottom sheet, and keep the
view bar reachable.

**Acceptance:** a Playwright `mobile` project passes the existing flows.

## Mid-modiolar section view (clipping plane)

Labels: roadmap, ux, ready-for-agent

Add a toggle that clips the model with a plane containing the modiolar axis, to show the classic
cross-section with all three scalae.

**Acceptance:** works with selection and labels; covered by an E2E test.

## Shareable deep links

Labels: roadmap, ux, ready-for-agent

Encode view, selection, display and overlays in the URL (hash) and restore them on load.

**Acceptance:** reducer round-trip unit tests; an E2E test reloads a link.

## Accessibility audit and reduced motion

Labels: roadmap, ux, accessibility, ready-for-agent

Run a WCAG 2.1 AA audit (axe in Playwright). Respect `prefers-reduced-motion` for camera
transitions. Provide text descriptions of each view for screen readers.

**Acceptance:** zero axe violations on the main flows.

## Performance budget and asset compression

Labels: roadmap, performance, ready-for-agent

Code-split three.js, compress the GLB (meshopt or Draco), and add a Lighthouse CI budget.

**Acceptance:** the initial JS payload and the GLB size are documented and enforced in CI.

## Parametric cochlear implant electrode arrays

Labels: roadmap, implants, ready-for-agent

Generate illustrative lateral-wall and perimodiolar arrays in OCF. Show the angular insertion
depth of each contact and its Greenwood frequency. Spec:
[electrode-arrays](./specs/electrode-arrays.md) (#11), split into the four tickets below.

## Electrode arrays: lateral-wall geometry and sources

Labels: roadmap, implants, geometry, science, ready-for-agent

Record the sources in a research note and the references, then generate the lateral-wall array in
the OCF as its own asset with its manifest data: 12 contacts at the published angles, in through
the round window, a short lead outside it. The app does not show it yet.

## Electrode arrays: Implant choice with the lateral-wall array

Labels: roadmap, implants, ux, ready-for-agent

An Implant choice at the top of the structures panel: None (the default) or Lateral wall. Choosing
the array loads it on demand, shows it in the scala tympani, makes the structures that cover it
more see-through and opens its details, with the geometry status Illustrative. It works in the
section, on the left ear and in deep links. The Perimodiolar choice comes with its own ticket.

## Electrode arrays: contact table, angles and place frequencies

Labels: roadmap, implants, ux, accessibility, ready-for-agent

The array's details list every contact, numbered from the apex, with its angular insertion depth and
place frequency. Pointing at or selecting a contact, in the model or the table, highlights it in
both and shows its values beside it. Notes explain the numbering, and that the place frequency is
neither the processor's frequency nor the pitch heard.

## Electrode arrays: perimodiolar array

Labels: roadmap, implants, geometry, science, ready-for-agent

Generate the perimodiolar array, 22 contacts close to the modiolus with the deepest at 381°, and add
it to the Implant choice. Everything the lateral-wall array does by then works for it too.

## Visual detail: look prototype on the current structures

Labels: roadmap, ux, ready-for-agent

Give the cochlea scene a medical-illustration look without changing any geometry: realistic
material response (ivory bone, glassy perilymph, soft tissue) tinted toward each structure's key
colour, with the key colour at full strength on hover and selection; refined studio lighting; and
post-processing with `@react-three/postprocessing` (approved runtime dependency): ambient
occlusion, a selection glow, tone mapping and subtle depth of field. Post-processing is
lazy-loaded, off under `prefers-reduced-motion`, and dropped automatically when the frame rate
falls. No new UI control.

**Acceptance:** the owner accepts the look from desktop and tablet screenshots (Overview,
section, tonotopy on) before the next ticket starts; tinting and emphasis are unit-tested as pure
functions; existing E2E tests pass; the tonotopy overlay stays readable.

## Visual detail: otic capsule

Labels: roadmap, geometry, science, ready-for-agent

Research the otic capsule (`/research`), then generate it as a new structure in a
`Bone & openings` group: a bone solid enclosing the canal and modiolus, cut cleanly at the basal
end (document the missing hook). Content entry with an `illustrative` geometry status; default
display about 15 % opacity; cut by the mid-modiolar section with a section cap; translucent
shells stay pickable-through as today.

**Acceptance:** generator tests show the capsule is closed and clears the fluid spaces; content
contract passes; an E2E test fades the capsule and shows it in section; existing deep links still
restore unchanged; `docs/science/cochlea-model.md` updated.

## Visual detail: lateral wall and spiral limbus

Labels: roadmap, geometry, science, ready-for-agent

Research, then generate the spiral ligament and stria vascularis (new `Lateral wall` group) and
the spiral limbus (`Cochlear partition`), in roughly true proportion to the canal, with a tagged
minimum drawn thickness. Make structure groups collapsible in the structures panel.

**Acceptance:** generator tests for containment and closed meshes; section anchors on the cut
face; collapsible groups unit-tested and keyboard-operable; every new parameter tagged; model
doc updated.

## Visual detail: spiral ganglion and cochlear nerve

Labels: roadmap, geometry, science, ready-for-agent

Research, then generate the spiral ganglion in Rosenthal's canal and the cochlear nerve running
down the modiolus (new `Neural` group). The modiolus must still read as bone around them.

**Acceptance:** generator tests show the ganglion lies inside the modiolus and outside the
scalae; content entries with geometry status and verified references; labels visible in section;
model doc updated.

## Visual detail: organ of Corti, tectorial membrane and Section close-up view

Labels: roadmap, geometry, science, ux, ready-for-agent

Research, then generate the organ of Corti (one sculpted solid with the tunnel of Corti) on the
basilar membrane and the tectorial membrane over it, attached at the spiral limbus. No individual
hair cells. Add a `section-detail` view, "Section close-up", in the view bar: it turns the section
on and frames the middle turn's cut face. The existing `section` view is unchanged.

**Acceptance:** generator containment tests; an E2E test picks "Section close-up", sees the
section on and the micro-structure labels; a deep link to the new view restores after reload;
tonotopy overlay still readable.

## Visual detail: polish and performance budget

Labels: roadmap, performance, ready-for-agent

Compress the GLB with meshopt (decoder from three's examples; any encoder is a dev dependency)
while keeping the committed-asset test deterministic. Check the budget: GLB ≤ 10 MB gzipped,
60 fps on a recent iPad and on a laptop with an integrated GPU, first render ≤ 3 s on broadband.
Final visual polish pass.

**Acceptance:** GLB size enforced in CI; frame rate measured and recorded in the docs; README
screenshots updated.

## Split the cochlea generator into modules

Labels: geometry, ready-for-agent

`tools/assets/generate_cochlea.py` is about 2,600 lines: parameters, canal profiles, meshing,
the modiolus, the neural structures, the capsule and the assembly in one file (code review of
spec #17, B8). Split it into modules along those seams (for example `params.py`, `meshing.py`,
`canal.py`, `core.py`, `capsule.py`, `assemble.py`), keeping `generate_cochlea.py` as the entry
point. The tests reach into many of its names (`gen.p`, `gen.sweep`, `gen.Modiolus`, …): keep
them reachable or update the tests in the same change. Not done during the review because it
touches every line other branches edit and the modules depend on each other (the modiolus on
the canal, the neural structures on the modiolus, the capsule on all of them).

**Acceptance:** the generated GLB and manifest are byte-identical before and after; no module
imports one that imports it; `npm run check` passes.
