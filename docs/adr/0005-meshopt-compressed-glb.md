# ADR-0005: Ship the GLB meshopt-compressed, written by a Node post-step

- Status: accepted (2026-12-19)
- Amends: [ADR-0001](./0001-offline-procedural-assets.md)

## Context

ADR-0001 chose a dependency-light Python generator that writes a plain GLB, which any glTF
viewer can open. With the detail of spec #17 (organ of Corti, grooved nerve, surface relief)
the plain GLB grew to about 10 MB, near the 10 MB gzip budget of the spec. Ticket #23 asked
for compression. The options were:

- Draco: lossy by default, a large decoder, and its encoder is a native or WebAssembly build
  that Python cannot call without a new dependency.
- Quantizing in Python (`KHR_mesh_quantization`): lossy, and the deterministic snapping the
  generator relies on would need to be redone per attribute.
- `EXT_meshopt_compression`: lossless when used without filters, a small decoder that three.js
  already ships, and a deterministic WebAssembly encoder (`meshoptimizer` on npm).

## Decision

Keep the Python generator as it is, writing a plain GLB, and add a Node post-step,
`tools/assets/compress_glb.mjs`, that rewrites it in place with lossless
`EXT_meshopt_compression` (listed in `extensionsRequired`). `npm run assets` runs both steps.
`meshoptimizer` is a dev dependency, pinned exactly. The app decodes with three's own
`MeshoptDecoder`, so no runtime dependency is added. Details: `docs/asset-pipeline.md`.

## Consequences

- The committed GLB is about half the size of the plain one (5.07 MB against 10.15 MB raw;
  3.26 MB gzipped).
- Regenerating the asset needs Node and `npm ci` as well as Python and numpy; the asset tests
  call the post-step too.
- The committed GLB requires `EXT_meshopt_compression`: viewers without it cannot open it.
  three.js supports it (the app relies on it); support in other viewers varies. For those,
  `node tools/assets/compress_glb.mjs --decompress in.glb out.glb` restores the plain GLB, or
  the generator alone writes one.
- The manifest's hash describes the generator's plain output, so the CPU-independence test
  stays in Python. `test_compress_glb.py` checks that compression is lossless and that the
  committed file matches a fresh build.
- Changing the encoder version can change the bytes: regenerate and commit the GLB with it.
