# 3D asset pipeline

Assets are generated offline, committed, and loaded by the app as static files.

## Requirements

- Python ≥ 3.12 and `numpy` (pinned in `tools/assets/requirements.txt`). No Blender needed for
  the cochlea. Blender stays an option for future hand-authored or remeshed assets. Any
  Blender step must be scripted (`blender --background --python …`) and committed.

```sh
python3 -m pip install -r tools/assets/requirements.txt
npm run assets        # writes public/models/cochlea.glb and src/content/generated/cochlea-manifest.json
npm run assets:test   # geometry + glTF validity + "committed asset is up to date"
```

## Guarantees

- **Deterministic:** the same parameters always produce byte-identical output on any CPU
  (tested). numpy picks SIMD kernels per CPU (AVX-512 vs AVX2), and their trig results differ in
  the last bit, so vertex data is snapped to a fixed grid before writing: 0.1 µm for positions,
  1e-5 for normals and 1e-6 for UVs, with `-0.0` normalised to `0.0`. A test regenerates the
  asset with AVX-512 disabled and compares hashes.
- **Traceable:** the manifest records the generator version, every parameter with its
  provenance status and the SHA-256 of the GLB.
- **Checked:** the tests verify that the spiral fit reproduces _A_, that the canal never
  crosses the axis, that every mesh is closed with outward winding (positive signed volume),
  that attributes are consistent and finite, and that label anchors lie on their structure.

## glTF conventions

- One node and one mesh per anatomical structure. The node/mesh **name is the structure id**
  used by the app.
- Attributes: `POSITION` (mm, Y-up), `NORMAL`, `TEXCOORD_0`. `uv.x` is the relative position
  along the structure from its basal end (0) to its apical end (1). `uv.y` runs around the cross-section.
- Materials in the file are neutral defaults for third-party viewers. The app replaces them.

## Adding a structure

1. Add a profile or builder in the generator, then add it to `build()` with a new id and an anchor.
2. Add a colour in `STRUCTURE_COLORS` and a test expectation.
3. Add a content entry in `src/content/cochleaStructures.ts` (including `geometry.status`).
4. `npm run assets && npm run check`.

## Changing the generator

Bump `GENERATOR_VERSION` when the output changes and summarise the change in the commit
message. Regenerate and commit the GLB and the manifest together, or `assets:test` fails.
