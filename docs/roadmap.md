# Roadmap

Prioritised. Each item becomes a GitHub issue (label `roadmap`); see the [backlog](./backlog.md). Milestone 1 is done.

## M1: Cochlea Explorer prototype ✅

Procedural cochlea; orbit/pan/zoom/reset; selection; visibility and opacity; labels; views;
information panel; tonotopy overlay; tests; CI; Pages deployment.

## M2: Scientific hardening (next)

1. ✅ **Validate geometry against morphometric data** (#1). Compare the model outputs (basilar
   membrane length, lateral wall length, height, scala areas) with published ranges from
   full-text sources, and record the results in `docs/science`. The apical
   turn no longer tightens too fast: the basilar membrane's relative positions and the canal's
   width at 720° lie in the published ranges (#36).
2. ✅ **Verify references in full text** (#2). Confirm author lists and exact values, and replace
   PubMed search links with DOIs.
3. ✅ **Basal hook and round window orientation** (#3). Model the hook region and a realistic window
   orientation. The void under the hook is filled (#32); it tapers to a small blunt end
   (#35, illustrative).
4. ✅ **Variable cross-sections** (#24). Vary the scala tympani and scala vestibuli sections along the
   spiral, using literature profiles.
5. ✅ **Left and right ear**, with a switch that shows the side (#5): mirrored at runtime
   (ADR-0006).

## M2b: Visual detail ✅

More anatomical detail and a more impressive render for the cochlea scene. Spec:
[cochlea-visual-detail](./specs/cochlea-visual-detail.md).

1. Look prototype: materials, lighting and post-processing on the current structures.
2. Otic capsule.
3. Lateral wall (spiral ligament, stria vascularis) and spiral limbus.
4. Spiral ganglion and cochlear nerve.
5. Organ of Corti, tectorial membrane and the "Section close-up" view.
6. Polish and performance budget (meshopt compression brought forward from item 10).

## M3: Explorer UX polish

6. Mobile layout: collapsible bottom sheet for panels on narrow screens (#6). ✅
7. Cross-section clipping plane ("mid-modiolar section" view). ✅
8. Deep links (URL state for view, selection, display). ✅
9. Accessibility audit (WCAG 2.1 AA), reduced-motion support, screen-reader descriptions of views (#9). ✅
10. Performance budget: code-split three.js, initial JS and Lighthouse budgets in CI (#10),
    meshopt compression (#23). ✅ Frame rate and first render of the model on real devices are still to be measured.

## M4: Cochlear implants

Spec for the arrays: [electrode-arrays](./specs/electrode-arrays.md).

11. ✅ **Parametric electrode arrays** (#11) (lateral wall and perimodiolar, illustrative), with the
    angular insertion depth in OCF and the place frequency of every contact.
12. Insertion animation along the scala tympani, with the electrode-to-frequency (Greenwood) map.

## M5: Beyond the cochlea

13. Head-level frame and transform into OCF; temporal bone context.
14. Middle ear ossicles and windows; vestibular labyrinth.
15. Surgical instruments and procedure walkthroughs (in the spirit of a surgical atlas).

## Unresolved questions

- Licensing of open µCT datasets for derived meshes (needed for M2.1 and M5).
- Whether live, in-browser parameter changes (inter-individual variability) are a teaching
  goal. If they are, see ADR-0001, Consequences.
- Product licence for the repository (currently `UNLICENSED`, private project).
