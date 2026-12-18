# ADR-0002: Millimetres and a modiolus-aligned cochlear frame

- Status: accepted (2026-12-18)

## Decision

Scene units are millimetres. Cochlear geometry uses the Otoverse Cochlear Frame (OCF), which
follows the consensus cochlear coordinate system (Verbist et al. 2010): the z-axis runs through
the modiolus towards the apex, and angular position is measured from the round window. OCF z
maps to glTF/three.js +Y. Details: `docs/architecture.md#coordinates`.

## Consequences

- Angular insertion depth, which matters for future electrode work, can be read directly
  from the frame.
- Scenes outside the cochlea need a head-level frame and a documented, tested transform into
  OCF. This is deferred until the second scene.
