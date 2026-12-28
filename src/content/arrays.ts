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
export const ARRAY_IDS = ['lateral-wall-array', 'perimodiolar-array'] as const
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
  /** Structures that cover it besides those round the scala tympani: choosing it fades them. */
  coveredBy?: CochleaStructureId[]
  geometry: { status: GeometryStatus; note: string }
  references: ReferenceId[]
}

/** One colour for the arrays: they are never shown together. */
const BODY_COLOR = '#adb4c0'

export const ARRAYS: Record<ArrayId, ArrayContent> = {
  'lateral-wall-array': {
    id: 'lateral-wall-array',
    name: 'Lateral-wall array',
    choice: 'Lateral wall',
    color: BODY_COLOR,
    summary:
      'The part of a cochlear implant that lies in the cochlea: a slender, flexible carrier with a row of contacts that stimulate the auditory nerve. This type is straight and takes its curve from the outer wall of the scala tympani.',
    details: [
      'It enters through the round window and follows the lateral wall up the scala tympani, below the basilar membrane.',
      'It has 12 contacts: platinum plates on clear silicone, single ones towards the tip and pairs on opposite sides towards the base. A wire in the silicone leads to each. The deepest lies 558° from the round window, a little over one and a half turns.',
      'The cochlea turns further than the array reaches: the apical part of the scala tympani stays free.',
    ],
    narration:
      'A lateral-wall electrode array lies in the scala tympani: it enters through the round window and follows the outer wall for a little over one and a half turns.',
    angles:
      'All 12 angles are measured: means of 48 ears with a 28 mm array (Canfarotta 2020). None is spaced by us, so the gaps between the contacts are not quite even.',
    geometry: {
      status: 'illustrative',
      note: 'A generic array in one fixed position, not a drawing of a product. Taken from measurements: the angles of its contacts, means of 48 ears with a 28 mm array (Canfarotta 2020), its distance from the lateral wall at 90° and 360° and the way its contacts face (Sola 2026), and its length, its cross-section and which contacts are pairs, as published for a 28 mm array (Dhanasingh 2021). The angles are means over cochleae of different sizes, so no single ear has them all. The shape of the contacts and the wavy wires follow the drawings and X-rays of the same paper; the size of the contacts matches the surface published for this maker’s arrays (Sanderson 2018). Drawn by choice: its height in the scala tympani, and the thickness and place of the wires, which are finer in reality. The thicker lead behind the array is left out. The round window membrane is drawn whole, without the opening the array passes through.',
    },
    references: ['canfarotta2020', 'sola2026', 'dhanasingh2021', 'sanderson2018'],
  },
  'perimodiolar-array': {
    id: 'perimodiolar-array',
    name: 'Perimodiolar array',
    choice: 'Perimodiolar',
    color: BODY_COLOR,
    summary:
      'The part of a cochlear implant that lies in the cochlea: a slender, flexible carrier with a row of contacts that stimulate the auditory nerve. This type is made curved, and curls around the modiolus, the bony core that houses the spiral ganglion.',
    details: [
      'It enters through the round window, crosses to the inner side of the scala tympani in the basal turn and follows the modiolus, below the osseous spiral lamina.',
      'It has 22 contacts: platinum half bands on clear silicone, on the side towards the modiolus. A wire in the silicone leads to each. The deepest lies 381° from the round window, a little over one turn.',
      'On the inner side of the scala the way round is shorter than along the outer wall, so an array of the same length turns further.',
    ],
    narration:
      'A perimodiolar electrode array lies in the scala tympani: it enters through the round window and follows the modiolus for a little over one turn.',
    angles:
      'Only the deepest angle, 381°, is measured: a mean of 44 ears (Landsberger 2015). The other 21 contacts are spaced evenly by us, so their angles and place frequencies are illustrative.',
    coveredBy: ['osseous-spiral-lamina', 'spiral-limbus'],
    geometry: {
      status: 'illustrative',
      note: 'A generic array in one fixed position, not a drawing of a product. The number of contacts, their half-band shape and the taper from 0.8 to 0.5 mm are published for one device (Rau 2015), and the depth was measured with the same one (Landsberger 2015). Of the angles, only that of its deepest contact is measured, a mean of 44 ears; studies of the same device give means from 348° to 469°. The other 21 contacts are spaced evenly by us, so their angles are not measurements. Its course is ours too, chosen so that its contacts lie on average about as far from the modiolus as published for precurved arrays: 0.50 mm against 0.47 mm (Davis 2016). Also drawn by choice: the length of the contacts, that they face the modiolus exactly, its height in the scala tympani, the lead, and the thickness and place of the wires, which are finer in reality. The round window membrane is drawn whole, without the opening the array passes through.',
    },
    references: ['landsberger2015', 'rau2015', 'walia2024', 'davis2016'],
  },
}

/** Anything that can be selected: a structure or the array shown. */
export type PartId = CochleaStructureId | ArrayId

/** What every panel and label needs of a part. */
export const partContent = (id: PartId): { name: string; color: string } =>
  isArrayId(id) ? ARRAYS[id] : COCHLEA_STRUCTURES[id]
