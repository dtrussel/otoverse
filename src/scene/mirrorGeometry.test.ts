import { BoxGeometry, Triangle, Vector3 } from 'three'
import { describe, expect, it } from 'vitest'
import { mirrorGeometry } from './mirrorGeometry'

/** Signed volume of a closed mesh: positive when its triangles face outwards. */
function volume(g: BoxGeometry | ReturnType<typeof mirrorGeometry>) {
  const p = g.getAttribute('position')
  const index = g.getIndex()!
  const [a, b, c] = [new Vector3(), new Vector3(), new Vector3()]
  let v = 0
  for (let i = 0; i < index.count; i += 3) {
    a.fromBufferAttribute(p, index.getX(i))
    b.fromBufferAttribute(p, index.getX(i + 1))
    c.fromBufferAttribute(p, index.getX(i + 2))
    v += a.dot(b.cross(c)) / 6
  }
  return v
}

describe('the mirrored mesh', () => {
  const source = new BoxGeometry(1, 2, 3).translate(1, 0, 5)
  const mirrored = mirrorGeometry(source)

  it('lies on the other side of the plane through the axis and the round window', () => {
    mirrored.computeBoundingBox()
    expect(mirrored.boundingBox!.min.toArray()).toEqual([0.5, -1, -6.5])
    expect(mirrored.boundingBox!.max.toArray()).toEqual([1.5, 1, -3.5])
  })

  it('still faces outwards: winding and normals agree', () => {
    expect(volume(source)).toBeCloseTo(6)
    expect(volume(mirrored)).toBeCloseTo(6)
    const p = mirrored.getAttribute('position')
    const n = mirrored.getAttribute('normal')
    const index = mirrored.getIndex()!
    const t = new Triangle()
    for (let i = 0; i < index.count; i += 3) {
      const [a, b, c] = [index.getX(i), index.getX(i + 1), index.getX(i + 2)]
      t.setFromAttributeAndIndices(p, a, b, c)
      expect(t.getNormal(new Vector3()).dot(new Vector3().fromBufferAttribute(n, a))).toBeCloseTo(1)
    }
  })

  it('leaves the source and the frequency map alone', () => {
    source.computeBoundingBox()
    expect(source.boundingBox!.min.z).toBe(3.5)
    expect(mirrored.getAttribute('uv').array).toEqual(source.getAttribute('uv').array)
  })
})
