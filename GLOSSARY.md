# Glossary

Terms used in code, issues and docs. Anatomical terms follow standard usage; these are the
project-specific meanings.

- **Structure**: one selectable anatomical part of a scene (e.g. `scala-tympani`). It has an
  id, a mesh of the same name, a manifest entry and a content entry.
- **Scene**: a set of structures shown together with its own views (first scene: the cochlea).
- **Manifest**: generated JSON next to an asset. It holds anchors, bounds, parameters with
  provenance, derived metrics and the asset hash.
- **Anchor**: the point where a structure's label is attached, in scene coordinates.
- **Display**: the per-structure visibility and opacity state.
- **View**: a predefined camera position and target (Overview, Apical, …).
- **OCF (Otoverse Cochlear Frame)**: the millimetre frame aligned to the modiolus. See ADR-0002.
- **Parameter status**: `sourced`, `qualitative` or `illustrative`. Describes where a
  generator value comes from.
- **Geometry status**: `research-informed` or `illustrative`. Shown to users for each structure.
- **Tonotopy overlay**: basilar membrane colouring from the Greenwood frequency-position function.
