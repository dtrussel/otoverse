# 3D asset pipeline

Assets are generated offline, committed, and loaded by the app as static files.

## Requirements

- Python ≥ 3.12 and `numpy` (pinned in `tools/assets/requirements.txt`). No Blender needed for
  the cochlea. Blender stays an option for future hand-authored or remeshed assets. Any
  Blender step must be scripted (`blender --background --python …`) and committed.

```sh
python3 -m pip install -r tools/assets/requirements.txt
npm run assets        # writes public/models/*.glb and src/content/generated/*-manifest.json
npm run assets:test   # geometry + glTF validity + "committed asset is up to date" + size budget
```

`npm run assets` runs two steps for each asset (ADR-0005): the Python generator writes a plain GLB, then
`tools/assets/compress_glb.mjs` (Node, dev dependency `meshoptimizer`) rewrites it in place with
meshopt compression. The asset tests need `node` on the path for the second step.

## Generator layout

`tools/assets/generate_cochlea.py` is the entry point (command line and `build()`). The model
lives in the `tools/assets/cochlea/` package, one module per seam. Each module imports only
those above it in this list (`test_cochlea_package.py` checks it, so there are no import
cycles):

| Module            | Holds                                                                                                                   |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `params.py`       | `PARAMETERS` and `KEYFRAMES`, each tagged sourced / qualitative / illustrative; `p`, `kf`                               |
| `spiral.py`       | `Spiral`, the lateral-wall spiral                                                                                       |
| `canal.py`        | cross-sections of the canal and its walls: scalae, partition, ligament, stria, limbus                                   |
| `meshing.py`      | `Geometry`, `sweep`, `sweep_from_hook`, triangulation, merging, surface relief                                          |
| `organ.py`        | organ of Corti, tectorial membrane and the scala media that wraps round them                                            |
| `core.py`         | the modiolus, the spiral ganglion and the cochlear nerve (the modiolus houses them)                                     |
| `capsule.py`      | the otic capsule                                                                                                        |
| `assemble.py`     | `GENERATOR_VERSION`, `build()`: every structure, colours, labels, section, GLB, manifest                                |
| `array_params.py` | the electrode arrays' parameters, one table per array, tagged like the others                                           |
| `array.py`        | `ARRAY_GENERATOR_VERSION`, `build_array()`: each electrode array's centre line, body and contacts, its GLB and manifest |

`tools/assets/glb.py` writes and reads the GLB container.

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
  set on three's `GLTFLoader` in `scene/modelScenes.ts`.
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
- **Checked:** the tests verify the model against published human morphometry
  (`MorphometryTest`, `MorphometryBuildTest` in `test_generate_cochlea.py`: the spiral is the
  least-squares fit to the measured lateral-wall lengths, the partial lengths of the lateral wall
  and the basilar membrane lie within one SD of the measured means, the membrane's relative
  positions lie in the measured ranges and the canal's width at 720° within two SD, the membrane lies at the
  measured distance from the lateral wall, and its length, the lateral wall's, the model's
  height and the scala media's volume lie in the measured ranges), that the canal never crosses the axis, that every mesh is closed with outward winding (positive signed volume),
  that attributes are consistent and finite, and that label anchors lie on their structure.

## glTF conventions

- One node and one mesh per anatomical structure. The node/mesh **name is the structure id**
  used by the app.
- Attributes: `POSITION` (mm, Y-up), `NORMAL`, `TEXCOORD_0`. `uv.x` is the relative position
  along the structure from its basal end (0) to its apical end (1), by the length of the
  canal's centre line. The basilar membrane and the organ of Corti, which carry the tonotopic
  map, use the length along the middle of the basilar membrane instead (`uv_span`), so both read
  the same fraction of it at each angle. `uv.y` runs around the cross-section.
- Materials in the file are neutral defaults for third-party viewers. The app replaces them.

## Adding a structure

1. Add a profile or builder in the module it belongs to (see
   [Generator layout](#generator-layout)), then add it to `build()` in `cochlea/assemble.py`
   with a new id, an anchor and a section anchor. If the section cuts it, add it to `SECTIONED`.
2. Add a colour in `STRUCTURE_COLORS`, also in `assemble.py` (the fallback material for
   third-party viewers; the app uses the content colour), and the id to `EXPECTED` in
   `test_generate_cochlea.py`.
3. Add the id to `COCHLEA_STRUCTURE_IDS` and a content entry in
   `src/content/cochleaStructures.ts`: `geometry.status`, `tissue`, `cutPattern`, and any of
   `cutFaceAs`, `solidCutFace`, `micro`, `tonotopic`.
4. Add its draw order to `RENDER_ORDER` in `src/scene/parts.ts`, and the id to
   `ENCLOSING` there if it encloses other structures.
5. `npm run assets && npm run check`.

The full list, with what each fact does, is in
[architecture.md](./architecture.md#data-flow-for-a-structure).

## Electrode arrays

`tools/assets/generate_arrays.py` writes each electrode array to files of its own,
`public/models/<id>.glb` and `src/content/generated/<id>-manifest.json`, so the app can load one
when it is chosen and the cochlea's files stay as they are. The arrays use the OCF and lie in the
generated scala tympani. Their manifest is not part of the cochlea's: neither are their parameters.

- **Meshes:** the body with its lead, named after the array's id, and one closed band per contact,
  `contact-1` (the deepest) to `contact-n`. None touch, so each can be picked, clipped and capped
  on its own.
- **Manifest:** `contacts` gives each contact's `number`, `meshName`, `angle_deg`, `position` (on the
  array's centre line, glTF axes) and `basilarMembraneFraction` (0 at the membrane's basal end, 1 at
  its apical one, like the membrane's `uv.x`), from which the app computes the place frequency
  (`frequencyFromBase`). `anchor`, `sectionAnchor` (on the cut face) and `bounds` are the whole
  array's; `parameters` and `derived` are as in the cochlea's manifest, except that a parameter
  with one value per contact or angle has `values`.
- **Tests:** `test_generate_arrays.py` checks the array against the committed cochlea and the
  published angles, distances and length.

To add an array: a parameter table in `cochlea/array_params.py`, a function in `cochlea/array.py`
that gives its centre line in the section at each angle, and an entry in `ARRAYS`. The `assets` script
compresses every `public/models/*-array.glb`. Its contacts lie at the angles in `contact_angles`, or, if only
the end ones are known, evenly spaced between them (`deepest_contact_angle`, `most_basal_contact_angle`,
`contact_count`).

## Changing the generator

Bump `GENERATOR_VERSION` (in `tools/assets/cochlea/assemble.py`) when the output changes and
summarise the change in the commit message. Regenerate and commit the GLB and the manifest
together, or `assets:test` fails. New parameters go in `cochlea/params.py`, tagged like the
others.

The cochlea's version is written into its GLB. A change that only touches the arrays bumps
`ARRAY_GENERATOR_VERSION` (in `cochlea/array.py`) instead, and leaves the cochlea's files unchanged. Adding an array does not
bump it: the version is written into every array's GLB, and the others' output stays the same.
