// Meshopt post-step of `npm run assets`: rewrites a GLB from the generator so that every
// buffer view is stored with EXT_meshopt_compression.
//
//   node tools/assets/compress_glb.mjs IN.glb OUT.glb               compress (IN may equal OUT)
//   node tools/assets/compress_glb.mjs --decompress IN.glb OUT.glb  inverse, for tests
//
// Lossless: no quantization and no filters, so decoded bytes equal the generator's bytes
// (checked on every run before writing). Deterministic: the encoder is WebAssembly with a
// pinned version (package.json), so the same input gives the same bytes on any CPU, and the
// JSON chunk is written with sorted keys. Nodes, meshes and materials are copied unchanged,
// so structure names (the picking and content contract) survive.
import { readFileSync, writeFileSync } from 'node:fs'
import { MeshoptDecoder } from 'meshoptimizer/decoder'
import { MeshoptEncoder } from 'meshoptimizer/encoder'

const EXT = 'EXT_meshopt_compression'
const ARRAY_BUFFER = 34962
const ELEMENT_ARRAY_BUFFER = 34963
const COMPONENT_BYTES = { 5121: 1, 5123: 2, 5125: 4, 5126: 4 }
const TYPE_WIDTH = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }

function readGlb(bytes) {
  const data = Buffer.from(bytes)
  if (data.toString('latin1', 0, 4) !== 'glTF' || data.readUInt32LE(4) !== 2) {
    throw new Error('not a glTF 2.0 binary')
  }
  const jsonLength = data.readUInt32LE(12)
  const doc = JSON.parse(data.toString('utf8', 20, 20 + jsonLength))
  const binStart = 20 + jsonLength
  const binLength = data.readUInt32LE(binStart)
  const bin = new Uint8Array(data.subarray(binStart + 8, binStart + 8 + binLength))
  return { doc, bin }
}

function sortKeys(value) {
  if (Array.isArray(value)) return value.map(sortKeys)
  if (value && typeof value === 'object') {
    return Object.fromEntries(
      Object.keys(value)
        .sort()
        .map((k) => [k, sortKeys(value[k])]),
    )
  }
  return value
}

const pad4 = (n) => (4 - (n % 4)) % 4

function writeGlb(doc, bin) {
  const json = Buffer.from(JSON.stringify(sortKeys(doc)), 'utf8')
  const jsonChunk = Buffer.concat([json, Buffer.alloc(pad4(json.length), 0x20)])
  const binChunk = Buffer.concat([Buffer.from(bin), Buffer.alloc(pad4(bin.length))])
  const header = Buffer.alloc(12)
  header.write('glTF', 0, 'latin1')
  header.writeUInt32LE(2, 4)
  header.writeUInt32LE(12 + 8 + jsonChunk.length + 8 + binChunk.length, 8)
  const chunkHeader = (length, type) => {
    const h = Buffer.alloc(8)
    h.writeUInt32LE(length, 0)
    h.write(type, 4, 'latin1')
    return h
  }
  return Buffer.concat([
    header,
    chunkHeader(jsonChunk.length, 'JSON'),
    jsonChunk,
    chunkHeader(binChunk.length, 'BIN\0'),
    binChunk,
  ])
}

/** Element size and meshopt mode of a buffer view, from the accessor that reads it. */
function layout(doc, viewIndex) {
  const view = doc.bufferViews[viewIndex]
  const users = doc.accessors.filter((a) => a.bufferView === viewIndex)
  if (users.length !== 1 || (users[0].byteOffset ?? 0) !== 0) {
    throw new Error(`buffer view ${viewIndex}: expected exactly one tightly packed accessor`)
  }
  const acc = users[0]
  const component = COMPONENT_BYTES[acc.componentType]
  const width = TYPE_WIDTH[acc.type]
  if (component === undefined || width === undefined) {
    throw new Error(`buffer view ${viewIndex}: unsupported accessor layout`)
  }
  if (view.target === ELEMENT_ARRAY_BUFFER) {
    if (component !== 4 && component !== 2) throw new Error('indices must be 16 or 32 bit')
    // INDICES keeps the index order byte for byte; TRIANGLES may rotate a triangle's
    // corners and gains only ~0.1 % after gzip on this model.
    return { mode: 'INDICES', size: component, count: acc.count }
  }
  if (view.target === ARRAY_BUFFER) {
    const size = component * width
    if (size % 4 !== 0)
      throw new Error(`buffer view ${viewIndex}: vertex size must be a multiple of 4`)
    return { mode: 'ATTRIBUTES', size, count: acc.count }
  }
  throw new Error(`buffer view ${viewIndex}: no target`)
}

function compress({ doc, bin }) {
  if (doc.buffers.length !== 1 || doc.extensionsRequired?.length) {
    throw new Error('expected a plain single-buffer GLB from the generator')
  }
  const chunks = []
  let offset = 0
  doc.bufferViews = doc.bufferViews.map((view, i) => {
    const { mode, size, count } = layout(doc, i)
    const source = bin.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength)
    if (count * size !== view.byteLength) throw new Error(`buffer view ${i}: length mismatch`)
    const encoded = MeshoptEncoder.encodeGltfBuffer(source, count, size, mode, 0)
    const check = new Uint8Array(view.byteLength)
    MeshoptDecoder.decodeGltfBuffer(check, count, size, encoded, mode, 'NONE')
    if (!Buffer.from(check).equals(Buffer.from(source)))
      throw new Error(`buffer view ${i}: round trip failed`)
    // byteStride is required by the extension for every mode (the element size).
    const ext = {
      buffer: 0,
      byteOffset: offset,
      byteLength: encoded.length,
      byteStride: size,
      count,
      mode,
    }
    chunks.push(encoded, new Uint8Array(pad4(encoded.length)))
    offset += encoded.length + pad4(encoded.length)
    const out = { ...view, buffer: 1, extensions: { [EXT]: ext } }
    if (mode === 'ATTRIBUTES') out.byteStride = size
    return out
  })
  doc.buffers = [
    { byteLength: offset },
    { byteLength: bin.length, extensions: { [EXT]: { fallback: true } } },
  ]
  doc.extensionsUsed = [EXT]
  doc.extensionsRequired = [EXT]
  return { doc, bin: Buffer.concat(chunks) }
}

function decompress({ doc, bin }) {
  const fallback = doc.buffers[1]
  if (doc.buffers.length !== 2 || !fallback?.extensions?.[EXT]?.fallback) {
    throw new Error('expected a GLB written by this script')
  }
  const raw = new Uint8Array(fallback.byteLength)
  doc.bufferViews = doc.bufferViews.map((view) => {
    const { byteOffset, byteLength, count, byteStride, mode } = view.extensions[EXT]
    const size = byteStride
    const target = raw.subarray(view.byteOffset, view.byteOffset + view.byteLength)
    MeshoptDecoder.decodeGltfBuffer(
      target,
      count,
      size,
      bin.subarray(byteOffset, byteOffset + byteLength),
      mode,
      'NONE',
    )
    const out = { ...view, buffer: 0 }
    delete out.extensions
    delete out.byteStride
    return out
  })
  doc.buffers = [{ byteLength: raw.length }]
  delete doc.extensionsUsed
  delete doc.extensionsRequired
  return { doc, bin: raw }
}

const args = process.argv.slice(2)
const inverse = args[0] === '--decompress'
const [input, output] = inverse ? args.slice(1) : args
if (!input || !output) {
  console.error('usage: node tools/assets/compress_glb.mjs [--decompress] IN.glb OUT.glb')
  process.exit(2)
}
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready])
const before = readFileSync(input)
const result = writeGlb(...Object.values((inverse ? decompress : compress)(readGlb(before))))
writeFileSync(output, result)
console.log(
  `${inverse ? 'decompressed' : 'compressed'} ${input} (${before.length} B) → ${output} (${result.length} B)`,
)
