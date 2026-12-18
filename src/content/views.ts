import type { ViewId } from '../domain/viewerState'
import { manifestStructure, type Vec3 } from './manifest'

export interface CameraView {
  id: ViewId
  label: string
  description: string
  position: Vec3
  target: Vec3
}

/** Scene units are millimetres; +Y is the modiolar axis (base → apex). */
const CENTER: Vec3 = [0, 1.6, 0]
const rw = manifestStructure('round-window').anchor

export const CAMERA_VIEWS: Record<ViewId, CameraView> = {
  overview: {
    id: 'overview',
    label: 'Overview',
    description: 'Three-quarter view of the whole cochlea',
    position: [13, 11, 15],
    target: CENTER,
  },
  apical: {
    id: 'apical',
    label: 'Apical',
    description: 'Looking down the modiolar axis from the apex',
    position: [0.01, 21, 0.01],
    target: CENTER,
  },
  basal: {
    id: 'basal',
    label: 'Basal',
    description: 'Looking up the modiolar axis from the base',
    position: [0.01, -18, 0.01],
    target: CENTER,
  },
  profile: {
    id: 'profile',
    label: 'Profile',
    description: 'Side view, perpendicular to the modiolar axis',
    position: [-20, 1.6, 0.01],
    target: CENTER,
  },
  'round-window': {
    id: 'round-window',
    label: 'Round window',
    description: 'Facing the round window at the basal end of the scala tympani',
    position: [rw[0] + 3, rw[1] + 2.5, rw[2] + 9],
    target: rw,
  },
}

export const VIEW_ORDER: ViewId[] = ['overview', 'apical', 'basal', 'profile', 'round-window']
