import {
  COCHLEA_STRUCTURES,
  type CochleaStructureId,
  type GeometryStatus,
} from './cochleaStructures'
import type { ReferenceId } from './references'

/**
 * The electrode arrays the explorer can show, each a generic device with an asset and a manifest
 * of its own (`arrayManifest`). Ids match the generated ones (enforced by arrays.test.ts). The
 * interface, the scene and the deep links follow this registry: an array listed here is offered.
 */
export const ARRAY_IDS = ['lateral-wall-array'] as const
export type ArrayId = (typeof ARRAY_IDS)[number]

export const isArrayId = (id: string): id is ArrayId =>
  (ARRAY_IDS as readonly string[]).includes(id)

export interface ArrayContent {
  id: ArrayId
  name: string
  /** Its entry in the Implant choice. */
  choice: string
  /** Colour of the body, and of its dot in the panels and on its label. */
  color: string
  summary: string
  details: string[]
  /** Added to the description of the 3D view for screen readers. */
  narration: string
  /** Which angles of its contacts are measured, and which are spaced by us. */
  angles: string
  geometry: { status: GeometryStatus; note: string }
  references: ReferenceId[]
}

export const ARRAYS: Record<ArrayId, ArrayContent> = {
  'lateral-wall-array': {
    id: 'lateral-wall-array',
    name: 'Lateral-wall array',
    choice: 'Lateral wall',
    color: '#a9c4ff',
    summary:
      'The part of a cochlear implant that lies in the cochlea: a slender, flexible carrier with a row of contacts that stimulate the auditory nerve. This type is straight and takes its curve from the outer wall of the scala tympani.',
    details: [
      'It enters through the round window and follows the lateral wall up the scala tympani, below the basilar membrane.',
      'It has 12 contacts, drawn as metal bands. The deepest lies 558° from the round window, a little over one and a half turns.',
      'The cochlea turns further than the array reaches: the apical part of the scala tympani stays free.',
    ],
    narration:
      'A lateral-wall electrode array lies in the scala tympani: it enters through the round window and follows the outer wall for a little over one and a half turns.',
    angles:
      'All 12 angles are measured: means of 48 ears with a 28 mm array (Canfarotta 2020). None is spaced by us, so the gaps between the contacts are not quite even.',
    geometry: {
      status: 'illustrative',
      note: 'A generic array in one fixed position, not a drawing of a product. Taken from measurements: the angles of its contacts, means of 48 ears with a 28 mm array (Canfarotta 2020), and its distance from the lateral wall at 90° and 360° (Sola 2026). The angles are means over cochleae of different sizes, so no single ear has them all. Drawn by choice, as no verifiable values were found: its thickness and taper, the size of the contacts, its height in the scala tympani and the lead. Real contacts face one way, not all round. The round window membrane is drawn whole, without the opening the array passes through.',
    },
    references: ['canfarotta2020', 'sola2026'],
  },
}

/** Anything that can be selected: a structure or the array shown. */
export type PartId = CochleaStructureId | ArrayId

/** What every panel and label needs of a part. */
export const partContent = (id: PartId): { name: string; color: string } =>
  isArrayId(id) ? ARRAYS[id] : COCHLEA_STRUCTURES[id]
