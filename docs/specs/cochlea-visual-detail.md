# Spec: Cochlea visual detail (M2b)

Agreed through `/grill-with-docs` on 2026-12-18. Parent issue: #17, tickets #18–#23. This
file is the reference copy of the parent spec issue.

## Problem Statement

The Cochlea Explorer shows eight Structures made from idealised elliptical canal sections with
flat colours. It teaches the spiral and the three scalae, but it looks schematic: a learner who
zooms in or opens the mid-modiolar section finds empty canals with no bone around them, no
lateral wall tissue, no organ of Corti and no nerve. The model neither impresses at first sight
nor rewards closer inspection, and the sensory and neural structures that explain how hearing
(and later, cochlear implants) works are missing.

## Solution

Make the cochlea scene more detailed and more visually impressive without giving up the
project's honesty rules:

- Add eight Structures, each with a mesh, a manifest entry, a content entry, a label, a Display
  slider and a Geometry status: otic capsule, spiral ligament, stria vascularis, spiral limbus,
  organ of Corti, tectorial membrane, spiral ganglion, cochlear nerve.
- Give the scene a medical-illustration look: realistic material response (ivory bone, glassy
  perilymph, soft tissue) tinted toward each Structure's key colour, studio lighting and
  post-processing (ambient occlusion, selection glow, tone mapping, subtle depth of field).
- Add a "Section close-up" View that turns the mid-modiolar section on and frames the middle
  turn's cut face, where the micro-structures are legible.

The default first impression is unchanged (Overview View, section off); the otic capsule appears
at low opacity so the scalae stay visible.

## User Stories

1. As a student, I want the cochlea to sit inside translucent bone, so that I understand it is
   a cavity in the temporal bone, not a free-floating tube.
2. As a student, I want to fade the otic capsule in and out with its Display slider, so that I
   can choose between context and a clear view of the scalae.
3. As a student, I want the otic capsule to be cut by the mid-modiolar section, so that I see
   the canals as tunnels in bone, as in a histological section.
4. As a student, I want to select the otic capsule and read what it is, so that I learn its
   name, its role and that its geometry is illustrative.
5. As a student, I want to see the spiral ligament and stria vascularis on the lateral wall of
   the scala media, so that I know where endolymph is produced.
6. As a student, I want to see the spiral limbus on the osseous spiral lamina, so that I
   understand where Reissner's membrane and the tectorial membrane attach medially.
7. As a student, I want to see the organ of Corti on the basilar membrane, with the tunnel of
   Corti, so that I know where the sensory cells sit.
8. As a student, I want to see the tectorial membrane over the organ of Corti, so that I can
   picture the shearing motion that deflects the hair bundles.
9. As a student, I want to see the spiral ganglion in Rosenthal's canal and the cochlear nerve
   running down the modiolus, so that I understand how the signal leaves the cochlea.
10. As a student preparing for cochlear implant topics, I want the spiral ganglion visible
    relative to the scala tympani, so that I see what an electrode array stimulates.
11. As a student, I want a "Section close-up" View in the view bar, so that I reach the
    micro-structures in one click instead of hunting with zoom.
12. As a student, I want choosing "Section close-up" to switch the section on, so that the View
    is never pointed at closed geometry.
13. As a student, I want new Structures listed under clear Structure groups (Lateral wall,
    Neural, plus the existing groups), so that the longer structures panel stays navigable.
14. As a student, I want each Structure group to be collapsible, so that I can focus on one part
    of the anatomy.
15. As a student, I want every new Structure to show its Geometry status badge, so that I never
    mistake illustrative geometry for measured anatomy.
16. As a teacher, I want the micro-structures drawn in roughly true proportion to the canal, so
    that I do not have to correct a misleading picture in class.
17. As a teacher, I want the materials to read as bone, fluid and soft tissue while keeping each
    Structure's key colour, so that the panel's colour dots still match the model.
18. As a teacher, I want the key colour shown at full strength on hover and selection, so that
    pointing at a Structure in class is unambiguous.
19. As a teacher, I want existing deep links to keep showing what they showed before, so that
    links in my course material stay valid.
20. As a teacher, I want deep links to capture the new Structures' Display and the new View, so
    that I can share a close-up of the organ of Corti.
21. As a user on a tablet, I want the detailed model to stay smooth, so that I can rotate it
    without stutter.
22. As a user on a weak GPU, I want effects to drop automatically when the frame rate falls, so
    that the explorer stays usable without a settings menu.
23. As a user who prefers reduced motion, I want post-processing off, so that the scene is calm
    and cheap to render.
24. As a user on a slow connection, I want the model to load within the performance budget, so
    that the added detail does not make me wait.
25. As a keyboard or screen-reader user, I want the new Structures, groups and View to be real,
    named controls, so that I can reach everything without a mouse.
26. As a user who has the tonotopy overlay on, I want the frequency colours on the basilar
    membrane to stay readable beside the organ of Corti, so that the overlay keeps its meaning.
27. As a maintainer, I want every new generator parameter tagged `sourced`, `qualitative` or
    `illustrative` with a note, so that provenance stays auditable.
28. As a maintainer, I want each new Structure researched with `/research` before it is
    modelled, so that shapes and relative proportions follow primary sources.
29. As a maintainer, I want the simplifications documented in the cochlea model doc, so that
    reviewers can see what is idealised.
30. As the project owner, I want to approve the visual direction from a screenshot before any
    geometry is tuned to it, so that effort is not spent on a look I would reject.

## Implementation Decisions

- **Scope.** Anatomical detail and rendering only. The basal hook (roadmap M2.3) is out of
  scope. Cross-sections that vary along the spiral (M2.4) were brought in by the addendum
  below.
- **Geometry stays procedural** (ADR-0001): new meshes come from the Python generator, are
  committed in the GLB, and are described in the Manifest. No hand-modelled or µCT meshes.
- **Every addition is a full Structure.** No "context geometry" category: the mesh name ↔
  content id contract stays the only contract.
- **Structure groups.** The group union gains `Lateral wall` and `Neural`:
  - Bone & openings: + otic capsule
  - Cochlear partition: + organ of Corti, tectorial membrane, spiral limbus
  - Lateral wall: spiral ligament, stria vascularis
  - Neural: spiral ganglion, cochlear nerve
    Groups become collapsible in the structures panel.
- **Proportions.** Micro-structures keep roughly true proportions relative to the canal. A
  minimum drawn thickness is allowed, as a parameter tagged `illustrative`.
- **Organ of Corti level of detail.** One sculpted solid (with the tunnel of Corti) plus a
  separate tectorial membrane. No instanced hair cells.
- **Otic capsule.** A bone solid enclosing the canal and modiolus, cut cleanly at the basal end
  (the missing hook is documented, not hidden). It must not intersect the fluid spaces, must be
  cut by the mid-modiolar section and get a section cap, and defaults to about 15 % opacity.
- **Look.** Medical-illustration realism. Materials keep their key colour as a tint; hover and
  selection show the key colour at full strength. No colour-mode toggle.
- **Post-processing.** `@react-three/postprocessing` is an approved runtime dependency, with its
  required peer `postprocessing` (added in implementation). It is
  lazy-loaded, off when `prefers-reduced-motion` is set, off on software rasterizers
  (SwiftShader, llvmpipe and the like; with MSAA, a deliberate plainer look there, not a
  stopgap), and dropped automatically when the frame rate during continuous rendering falls.
  No quality control in the UI. (drei's
  `PerformanceMonitor` was the first choice; it misreads the idle gaps of on-demand rendering
  as a low frame rate, so a small frame-budget monitor that judges only continuous frames
  replaces it.)
- **Views.** A new View `section-detail`, labelled "Section close-up", appears in the view bar,
  frames the middle turn's cut face and turns the section on. The existing `section` View is
  unchanged.
- **Defaults and deep links** (ADR-0004). Default View, section state and existing Structures'
  Display stay as they are, so existing deep links keep their meaning. New Structures get
  default Display entries; links only encode differences from them.
- **Render order and picking.** New Structures join the render-order table; the faint-shell
  pick-through rule applies to the capsule like other translucent shells. Exception (added in
  implementation): the capsule's cut face is solid and pickable at any opacity while the
  section is shown, so the bone reads as bone in the slice (`solidCutFace`).
- **Performance budget.** GLB ≤ 10 MB gzipped (raised from 3 MB on 2026-12-19 for the added detail; meshopt compression, brought forward from roadmap
  item 10), 60 fps on a recent iPad and on a laptop with an integrated GPU, first render ≤ 3 s
  on broadband. A compression tool, if needed, is a dev dependency; the committed-asset
  staleness test must stay deterministic.
- **Research.** Each new Structure is preceded by a `/research` note on its shape, position
  and relative size from primary sources; references are recorded with how they were verified.

## Testing Decisions

- Tests check external behaviour: the generated asset's invariants, the content contract and
  user flows in the browser, not material internals.
- **Generator** (`unittest`, extends the existing suite): one mesh per Structure; meshes closed
  and consistently wound; new Structures lie inside the otic capsule and do not intersect the
  fluid spaces they border; the capsule clears the canal; Anchors and section Anchors lie on or
  near their Structure; output stays deterministic and the committed asset matches.
- **Content contract** (Vitest, existing): the mesh ↔ content test covers new ids
  automatically; every new Structure declares a Geometry status and cites existing references.
- **Scene and UI** (Vitest): material tinting and emphasis as pure functions next to the
  existing structure style tests; collapsible groups in the structures panel.
- **User flows** (Playwright, desktop and tablet): the model renders with the new Structures;
  "Section close-up" turns the section on and shows the micro-structures' labels; a deep link
  with a new Structure's Display and the new View restores after reload; old deep links still
  restore unchanged.
- **Performance:** GLB size checked in CI; frame rate checked manually against the budget and
  recorded.

## Out of Scope

- Basal hook and round window orientation (roadmap M2.3). Variable cross-sections (M2.4) were
  brought into scope by the addendum below.
- Vestibule, oval window, semicircular canals, ossicles (M5).
- Individual hair cells and other cellular detail (a possible later micro-anatomy scene).
- µCT-derived or hand-modelled meshes (licensing unresolved).
- A user-facing quality setting or colour-mode toggle.

## Further Notes

Work order (one ticket each, linear):

1. Look prototype on the current eight Structures; the owner accepts or vetoes a screenshot.
2. Otic capsule.
3. Lateral wall (spiral ligament, stria vascularis) and spiral limbus.
4. Spiral ganglion and cochlear nerve.
5. Organ of Corti, tectorial membrane and the Section close-up View.
6. Polish and performance check against the budget.

## Addendum: anatomical shape (2026-12-19)

After #21 the owner judged the model "a bit too geometrical and not so anatomical", especially
in the cross-section view. Reference images: a medical-illustration cochlea render, an
illustrated mid-modiolar section with textured tissues, and a segmented µCT inner ear. The
owner chose all four improvements below, to be done **before** the organ of Corti (#22), so it
is built once on the final cross-section.

### Decisions

- **Anatomical canal cross-sections.** The scalae get research-informed outlines that vary
  along the spiral instead of a constant ellipse split in half: a rounded-triangular scala
  vestibuli, a scala tympani with a flatter floor, a slanted Reissner's membrane, and sizes
  that change from base to apex, from measured human data where it exists (e.g. Wysocki 1999;
  Avci et al. 2014). The limbus, stria, ligament, modiolus and bone cavities follow the new
  outlines. Parameters stay tagged; shapes without a source are `illustrative`.
- **One continuous bone.** The modiolus follows the canal walls with curves rather than steps,
  the capsule's outer surface bulges over each turn like a snail shell rather than a straight
  hull, and in the section the capsule and modiolus read as one bone face, without seams.
  The capsule and the modiolus stay separate Structures (the mesh ↔ content contract holds).
- **Tissue textures on cut faces.** Section caps get procedural, tissue-specific patterns
  (bone grain, fibrous ligament, cellular stria, nerve fibres), in the spirit of a
  histological illustration. Shader only: no texture files, no model size.
- **Organic surface detail.** Outer surfaces get subtle irregularity and softer shading, so
  shells stop looking machine-smooth, while staying deterministic and watertight.
- Defaults, deep links and the performance budget rules above still apply. Changed shapes
  are documented in `docs/science/cochlea-model.md`.

### Work order (added)

A. Anatomical canal cross-sections (no blockers).
B. One continuous bone (after A).
C. Tissue textures on cut faces (no blockers).
D. Organic surface detail (after A and B).

Then the organ of Corti, tectorial membrane and Section close-up View (after A and B), and the
polish and performance check last.
