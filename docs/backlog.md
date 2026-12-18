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

Add a generator option for the ear side (a mirror transform with corrected winding). Show the
side in the UI. Decide which side is the default and document it.

**Acceptance:** both GLBs are generated, tested and selectable in the app.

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

Labels: roadmap, implants, needs-triage

Generate illustrative lateral-wall and perimodiolar arrays in OCF. Show the angular insertion
depth of each contact and its Greenwood frequency.

**Acceptance:** a spec agreed via `/grill-with-docs` before implementation.
