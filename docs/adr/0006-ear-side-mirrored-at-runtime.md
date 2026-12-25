# ADR-0006: The left ear is the model mirrored at runtime

- Status: accepted (2026-12-25)

## Context

The atlas should show either ear (#5). The generated model is a right ear
(`docs/science/research/ear-side.md`). The issue first asked for a second GLB.

## Decision

- **Default: right**, the side the generator already made. The deep-link key `side=left` is
  written only for the other side (ADR-0004), so older links show what they always did.
- **One asset.** `scene/mirrorGeometry.ts` mirrors positions and normals across z = 0 (glTF) and
  rewinds the triangles when the left ear is first shown. That plane holds the modiolar axis and
  the round window, so angles keep their origin.
- `domain/earSide.ts` (`onSide`) mirrors every place taken from the manifest: anchors, bounds, the
  section plane, the camera views. The lights are mirrored too, so both ears look alike.
- Switching mirrors the camera as well: the user keeps looking at the same part of the model.

## Consequences

- No second 6 MB download, generator run or set of generator tests, and the two sides cannot
  drift apart.
- Code that takes a position from the manifest must pass it through `onSide` (`structureOnSide`,
  `labelAnchor`, `sectionPlane`, `cameraPose`).
- Differences between the ears of one person cannot be shown this way.
