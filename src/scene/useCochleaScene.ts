import { useGLTF } from '@react-three/drei'
import { Mesh, type Object3D } from 'three'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { cochleaManifest } from '../content/manifest'
import { DEFAULT_EAR_SIDE, type EarSide } from '../domain/earSide'
import { mirrorGeometry } from './mirrorGeometry'

const MODEL_URL = `${import.meta.env.BASE_URL}${cochleaManifest.asset.path}`

// The GLB is meshopt-compressed (tools/assets/compress_glb.mjs). Use three's own decoder
// (instead of the three-stdlib one drei would pick), so no extra runtime dependency decodes it.
const withMeshopt: NonNullable<Parameters<typeof useGLTF>[3]> = (loader) => {
  loader.setMeshoptDecoder(MeshoptDecoder)
}

const mirrored = new WeakMap<Object3D, Object3D>()

/** The model as generated, or its one copy with every mesh mirrored for the other ear. */
function sceneOnSide(source: Object3D, side: EarSide): Object3D {
  if (side === DEFAULT_EAR_SIDE) return source
  let copy = mirrored.get(source)
  if (!copy) {
    copy = source.clone(true)
    copy.traverse((obj) => {
      if (obj instanceof Mesh) obj.geometry = mirrorGeometry(obj.geometry)
    })
    mirrored.set(source, copy)
  }
  return copy
}

/**
 * One ear's meshes, named by structure id: the same objects for every caller. Suspends until the
 * model has loaded.
 */
export function useCochleaScene(side: EarSide): Object3D {
  return sceneOnSide(useGLTF(MODEL_URL, false, false, withMeshopt).scene, side)
}

useGLTF.preload(MODEL_URL, false, false, withMeshopt)
