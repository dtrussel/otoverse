import { onSide, type EarSide } from '../domain/earSide'
import { VIEW_IDS, type ViewId } from '../domain/views'
import { cochleaManifest, manifestStructure, type Vec3 } from './manifest'

export interface CameraView {
  id: ViewId
  label: string
  /** Short: the view button's tooltip. */
  description: string
  /**
   * What can be seen from the view, in a few sentences: announced to screen readers when the
   * view is chosen and describing the canvas meanwhile. Qualitative only, like the model.
   */
  narration: string
  /** Where the camera stands and looks, on the generated side: see `cameraPose`. */
  position: Vec3
  target: Vec3
}

/** Scene units are millimetres; +Y is the modiolar axis (base → apex). */
const CENTER: Vec3 = [0, 1.6, 0]
const rw = manifestStructure('round-window').anchor
// The membrane faces down and towards the hook. The view looks at it from that side, turned a
// little towards the default camera's side (+x, +z) so the basal turn stays in sight.
const RW_DISTANCE = 10
const [rnx, rny, rnz] = cochleaManifest.roundWindow.normal
const rwDir: Vec3 = [rnx + 0.3, rny + 0.4, rnz + 0.3]
const rwScale = RW_DISTANCE / Math.hypot(...rwDir)
const rwEye: Vec3 = [
  rw[0] + rwScale * rwDir[0],
  rw[1] + rwScale * rwDir[1],
  rw[2] + rwScale * rwDir[2],
]
/** Facing the cut face: on the clipped side of the section plane, looking along its normal. */
const [snx, sny, snz] = cochleaManifest.section.normal
// Aimed 1 mm towards the 185° cut (normal × +Y, the in-plane horizontal), where the labels
// point outwards: it leaves them room beside the info panel on narrower screens.
const sectionTarget: Vec3 = [CENTER[0] - snz, CENTER[1], CENTER[2] + snx]
const sectionEye: Vec3 = [
  sectionTarget[0] - 20 * snx,
  sectionTarget[1] - 20 * sny,
  sectionTarget[2] - 20 * snz,
]

// The close-up looks at the middle turn's cut face (545°), between the organ of Corti and the
// middle of the scala media, from close enough to tell the micro-structures apart.
const organ = manifestStructure('organ-of-corti').sectionAnchor
const duct = manifestStructure('scala-media').sectionAnchor
const detailTarget: Vec3 = [
  (organ[0] + duct[0]) / 2,
  (organ[1] + duct[1]) / 2,
  (organ[2] + duct[2]) / 2,
]
const DETAIL_DISTANCE = 2.2
const detailEye: Vec3 = [
  detailTarget[0] - DETAIL_DISTANCE * snx,
  detailTarget[1] - DETAIL_DISTANCE * sny,
  detailTarget[2] - DETAIL_DISTANCE * snz,
]

export const CAMERA_VIEWS: Record<ViewId, CameraView> = {
  overview: {
    id: 'overview',
    label: 'Overview',
    description: 'Three-quarter view of the whole cochlea',
    narration:
      'The whole cochlea from above and to one side. The canal coils about two and a half turns around the modiolus, its central bony core, widest at the base at the bottom and narrowing towards the apex at the top. The round window lies at the start of the basal turn.',
    position: [13, 11, 15],
    target: CENTER,
  },
  apical: {
    id: 'apical',
    label: 'Apical',
    description: 'Looking down the modiolar axis from the apex',
    narration:
      'Looking down the modiolar axis from above the apex. The turns appear as a spiral around the modiolus, the apical turn in the middle and the basal turn on the outside.',
    position: [0.01, 21, 0.01],
    target: CENTER,
  },
  basal: {
    id: 'basal',
    label: 'Basal',
    description: 'Looking up the modiolar axis from the base',
    narration:
      'Looking up the modiolar axis from below the base. The basal turn and the basal hook are closest; the cochlear nerve leaves the modiolus in the middle, and the apical turns lie beyond.',
    position: [0.01, -18, 0.01],
    target: CENTER,
  },
  profile: {
    id: 'profile',
    label: 'Profile',
    description: 'Side view, perpendicular to the modiolar axis',
    narration:
      'A side view, square to the modiolar axis. The turns are stacked from the base at the bottom to the apex at the top, so the height of the coil and the tapering of the canal can be compared.',
    position: [-20, 1.6, 0.01],
    target: CENTER,
  },
  'round-window': {
    id: 'round-window',
    label: 'Round window',
    description: 'Facing the round window, where the scala tympani ends',
    narration:
      'Facing the round window membrane from the middle-ear side. The scala tympani ends at this opening at the start of the basal turn, and the basal hook curves away beside it.',
    position: rwEye,
    target: rw,
  },
  section: {
    id: 'section',
    label: 'Section',
    description: 'Facing the cut face of the mid-modiolar section',
    narration:
      'The mid-modiolar section: the model cut by a plane through the modiolar axis, facing the cut face. On every turn the canal shows its three chambers, the scala vestibuli above, the scala media in between and the scala tympani below, with the modiolus, spiral ganglion and cochlear nerve in the centre.',
    position: sectionEye,
    target: sectionTarget,
  },
  'section-detail': {
    id: 'section-detail',
    label: 'Section close-up',
    description: 'The section, close up on the cochlear duct of the middle turn',
    narration:
      'The section, close up on the cut face of the cochlear duct in the middle turn. The basilar membrane carries the organ of Corti, covered by the tectorial membrane, with the stria vascularis and spiral ligament on the outer wall and the spiral limbus on the inner side.',
    position: detailEye,
    target: detailTarget,
  },
}

/** A view's camera on the given ear: mirrored with the model, so both sides look alike. */
export function cameraPose(id: ViewId, side: EarSide): { position: Vec3; target: Vec3 } {
  const { position, target } = CAMERA_VIEWS[id]
  return { position: onSide(position, side), target: onSide(target, side) }
}

/** View bar order. The section view is reached with the Section toggle instead. */
export const VIEW_ORDER: readonly ViewId[] = VIEW_IDS.filter((id) => id !== 'section')
