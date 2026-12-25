import type { BufferGeometry } from 'three'

/**
 * The geometry's mirror image across the plane z = 0 (`onSide`), for the other ear: a copy with
 * its positions and normals mirrored and its triangles rewound, so it stays closed and facing
 * outwards. A negative scale on the scene would do for drawing, but the section's stencil passes
 * and cut faces use the bare geometry. The rest, such as the frequency map in uv.x, is the same.
 */
export function mirrorGeometry(source: BufferGeometry): BufferGeometry {
  const g = source.clone()
  for (const name of ['position', 'normal']) {
    const attribute = g.getAttribute(name)
    for (let i = 0; i < attribute.count; i++) attribute.setZ(i, 0 - attribute.getZ(i))
  }
  const index = g.getIndex()
  if (!index) throw new Error('mirrorGeometry needs an indexed geometry')
  for (let i = 0; i < index.count; i += 3) {
    const b = index.getX(i + 1)
    index.setX(i + 1, index.getX(i + 2))
    index.setX(i + 2, b)
  }
  g.boundingBox = null
  g.boundingSphere = null
  return g
}
