# ADR-0001: Generate anatomy offline as committed GLB, not at runtime

- Status: accepted (2026-12-18); amended by [ADR-0005](./0005-meshopt-compressed-glb.md)

## Context

The cochlea could be built at runtime in TypeScript (three.js `BufferGeometry`) or offline
(Python/Blender) and shipped as glTF. The brief asks for glTF assets and a reproducible
generation workflow. Later milestones will need non-procedural anatomy (segmented scans,
hand-modelled instruments).

## Decision

Generate geometry offline with a dependency-light Python script (numpy and a small GLB writer),
commit the GLB and a JSON manifest, and keep the app geometry-agnostic. Mesh names are the
contract between assets and content.

## Consequences

- The app has one asset path for procedural and scanned anatomy alike. Third-party glTF viewers
  can inspect the models (since ADR-0005, those that support `EXT_meshopt_compression`).
- Changing parameters needs a regeneration step. A test catches stale assets.
- No live parameter tweaking in the browser. If that becomes a teaching goal (e.g. showing
  inter-individual variability), port the spiral model to `src/domain/` and keep the Python
  version as the reference (see roadmap).
