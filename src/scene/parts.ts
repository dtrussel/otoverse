import {
  BufferAttribute,
  DoubleSide,
  FrontSide,
  MeshPhysicalMaterial,
  type Mesh,
  type Object3D,
} from 'three'
import { ARRAYS, type ArrayId, type PartId } from '../content/arrays'
import {
  COCHLEA_STRUCTURES,
  isCochleaStructureId,
  type CochleaStructureId,
} from '../content/cochleaStructures'
import { CONTACT_COLOR } from '../content/contacts'
import { PLAIN } from '../content/cutPatterns'
import { arrayManifest } from '../content/manifest'
import { meshesIn } from './modelScenes'
import { TISSUE_MATERIAL, type PartLook } from './structureLook'
import { tonotopicColors } from './tonotopy'

/**
 * A mesh of the scene, and what it belongs to. A structure is one part; an array is several of
 * the same id, its body and each contact.
 */
export interface Part {
  id: PartId
  /** Its number, for a contact of an array. */
  contact: number | null
  mesh: Mesh
  material: MeshPhysicalMaterial
  look: PartLook
}

/** Draw order: inner, opaque structures first, translucent shells last. */
const RENDER_ORDER: Record<CochleaStructureId, number> = {
  modiolus: 0,
  'osseous-spiral-lamina': 1,
  'basilar-membrane': 1,
  'spiral-limbus': 1,
  'organ-of-corti': 1,
  'spiral-ganglion': 1,
  'cochlear-nerve': 1,
  'stria-vascularis': 2,
  'tectorial-membrane': 2,
  'round-window': 2,
  'scala-media': 3,
  helicotrema: 4,
  'scala-tympani': 5,
  'scala-vestibuli': 6,
  'spiral-ligament': 6,
  'otic-capsule': 7,
}
/** After the see-through shells around it, which would veil it (`hidesArray`, ArrayMask). */
export const ARRAY_RENDER_ORDER = 8

/**
 * Shells that enclose other structures draw their front faces only: the walls of their
 * cavities face the camera behind what they hold, instead of adding a second veil in front.
 * The other translucent shells read better from inside, so they draw both sides.
 */
const ENCLOSING: ReadonlySet<CochleaStructureId> = new Set(['otic-capsule'])

function part(
  id: PartId,
  mesh: Mesh,
  look: PartLook,
  {
    renderOrder,
    contact = null,
    enclosing = false,
  }: { renderOrder: number; contact?: number | null; enclosing?: boolean },
): Part {
  const material = new MeshPhysicalMaterial({
    color: look.color,
    ...TISSUE_MATERIAL[look.tissue],
    side: enclosing ? FrontSide : DoubleSide,
  })
  mesh.material = material
  mesh.renderOrder = renderOrder
  mesh.castShadow = true
  mesh.receiveShadow = true
  return { id, contact, mesh, material, look }
}

/** Gives the meshes of the cochlea their materials. */
export function cochleaParts(scene: Object3D): Part[] {
  return meshesIn(scene).flatMap((mesh) => {
    const id = mesh.name
    if (!isCochleaStructureId(id)) return []
    const look = COCHLEA_STRUCTURES[id]
    if (look.tonotopic) {
      const uv = mesh.geometry.getAttribute('uv')
      const xs = Array.from({ length: uv.count }, (_, i) => uv.getX(i))
      mesh.geometry.setAttribute('color', new BufferAttribute(tonotopicColors(xs), 3))
    }
    return part(id, mesh, look, { renderOrder: RENDER_ORDER[id], enclosing: ENCLOSING.has(id) })
  })
}

/** Gives the meshes of an array their materials. */
export function arrayParts(id: ArrayId, scene: Object3D): Part[] {
  const { contacts } = arrayManifest(id)
  return meshesIn(scene).map((mesh) => {
    const contact = contacts.find((c) => c.meshName === mesh.name)?.number ?? null
    const look: PartLook =
      contact !== null
        ? { color: CONTACT_COLOR, tissue: 'metal', cutPattern: PLAIN }
        : { color: ARRAYS[id].color, tissue: 'silicone', cutPattern: PLAIN }
    return part(id, mesh, look, { renderOrder: ARRAY_RENDER_ORDER, contact })
  })
}
