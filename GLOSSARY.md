# Glossary

Terms used in code, issues and docs. Anatomical terms follow standard usage; these are the
project-specific meanings.

- **Structure**: one selectable anatomical part of a scene (e.g. `scala-tympani`). It has an
  id, a mesh of the same name, a manifest entry and a content entry.
- **Structure group**: the anatomical category a structure is listed under in the structures
  panel (Fluid spaces, Cochlear partition, Lateral wall, Neural, Bone & openings).
- **Scene**: a set of structures shown together with its own views (first scene: the cochlea).
- **Manifest**: generated JSON next to an asset. It holds anchors, bounds, parameters with
  provenance, derived metrics and the asset hash.
- **Anchor**: the point where a part's label is attached, in scene coordinates. A
  _section anchor_ is used instead while the section is shown; it lies on the cut face.
- **Display**: the per-structure visibility and opacity state.
- **View**: a predefined camera position and target (Overview, Apical, …).
- **Deep link**: a URL whose hash encodes the shareable explorer state (view, selection,
  display, overlays, ear side, array, contact). Only differences from the defaults are written. See ADR-0004.
- **OCF (Otoverse Cochlear Frame)**: the millimetre frame aligned to the modiolus. See ADR-0002.
- **Ear side**: right (the default, as generated) or left (its mirror image). See ADR-0006.
- **Parameter status**: `sourced`, `qualitative` or `illustrative`. Describes where a
  generator value comes from; defined in `docs/science/cochlea-model.md` (Parameters).
- **Geometry status**: `research-informed` or `illustrative`. Shown to users for each structure.
- **Tonotopy overlay**: basilar membrane colouring from the Greenwood frequency-position function.
- **Mid-modiolar section** (or _section_): the model clipped by a plane that contains the
  modiolar axis, showing the three scalae in cross-section on every turn. The cut faces are
  drawn solid (_caps_). The plane comes from the generator's manifest.
- **Electrode array** (or _array_): the part of a cochlear implant that lies in the scala tympani
  and carries the contacts. Shown as a generic device in its final position, never as a product.
- **Lateral-wall array**: a straight array that follows the outer wall of the scala tympani.
- **Perimodiolar array**: a precurved array that lies close to the modiolus.
- **Contact**: one stimulating surface of an array. Avoid _electrode_, which can mean either the
  contact or the whole array.
- **Implant choice**: the control at the top of the structures panel that shows one array, or none.
- **Part**: anything in the scene that can be selected: a structure or the array shown.
- **Angular insertion depth**: the angle of a contact in the OCF, from the round window (0°). An
  array's own depth is that of its most apical contact.
- **Place frequency**: the Greenwood frequency at a contact's angle: what that place responds to in
  a hearing ear. Not the frequency an implant's processor assigns to the contact, nor the pitch heard.
