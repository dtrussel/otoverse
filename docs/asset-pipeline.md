# 3D asset pipeline

Assets are generated offline, committed, and loaded by the app as static files.

## Requirements

- Python ≥ 3.12 and `numpy` (pinned in `tools/assets/requirements.txt`). No Blender needed for
  the cochlea. Blender stays an option for future hand-authored or remeshed assets. Any
  Blender step must be scripted (`blender --background --python …`) and committed.

```sh
python3 -m pip install -r tools/assets/requirements.txt
npm run assets        # writes public/models/cochlea.glb and src/content/generated/cochlea-manifest.json
npm run assets:test   # geometry + glTF validity + "committed asset is up to date" + size budget
```

`npm run assets` runs two steps: the Python generator writes a plain GLB, then
`tools/assets/compress_glb.mjs` (Node, dev dependency `meshoptimizer`) rewrites it in place with
meshopt compression. The asset tests need `node` on the path for the second step.

## Compression (meshopt)

- Every buffer view is stored with `EXT_meshopt_compression` (listed in `extensionsRequired`),
  with a fallback buffer that has no data. Attributes use the `ATTRIBUTES` codec, indices the
  `INDICES` codec, which keeps the index order.
- **Lossless:** no quantization and no filters, so the decoded bytes equal the generator's
  bytes. The script decodes each view and compares before writing, and
  `test_compress_glb.py` decompresses a fresh build (`--decompress`) and compares every
  attribute of every mesh.
- **Deterministic:** the encoder is WebAssembly, so it gives the same bytes on any CPU, and its
  version is pinned exactly in `package.json`. The JSON chunk is written with sorted keys.
  Changing the encoder version can change the bytes: regenerate and commit the GLB with it.
- Nodes, meshes and materials are copied unchanged, so the structure names survive.
- The app decodes with three's own decoder (`three/examples/jsm/libs/meshopt_decoder.module.js`),
  passed to drei's `useGLTF` in `scene/CochleaModel.tsx`.
- The manifest's `asset.sha256` and `asset.bytes` describe the generator's uncompressed output
  (before the post-step), which is also what the CPU-independence test hashes.

## Guarantees

- **Deterministic:** the same parameters always produce byte-identical output on any CPU
  (tested). numpy picks SIMD kernels per CPU (AVX-512 vs AVX2), and their trig results differ in
  the last bit, so vertex data is snapped to a fixed grid before writing: 0.1 µm for positions,
  1e-5 for normals and 1e-6 for UVs, with `-0.0` normalised to `0.0`. A test regenerates the
  asset with AVX-512 disabled and compares hashes.
- **Traceable:** the manifest records the generator version, every parameter with its
  provenance status and the SHA-256 of the uncompressed GLB.
- **Up to date:** `test_compress_glb.py` builds the model, runs the meshopt post-step and
  requires the committed `public/models/cochlea.glb` to be byte-identical to the result.
- **Within budget:** the same file checks that the committed GLB is at most 10 MB after gzip
  (level 9), the performance budget of spec #17. CI runs it as part of `npm run check`.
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
