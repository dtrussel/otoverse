import { useGLTF } from '@react-three/drei'
import type { Object3D } from 'three'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { cochleaManifest } from '../content/manifest'

const MODEL_URL = `${import.meta.env.BASE_URL}${cochleaManifest.asset.path}`

// The GLB is meshopt-compressed (tools/assets/compress_glb.mjs). Use three's own decoder
// (instead of the three-stdlib one drei would pick), so no extra runtime dependency decodes it.
const withMeshopt: NonNullable<Parameters<typeof useGLTF>[3]> = (loader) => {
  loader.setMeshoptDecoder(MeshoptDecoder)
}

/** The model's meshes, named by structure id. Suspends until the model has loaded. */
export const useCochleaScene = (): Object3D => useGLTF(MODEL_URL, false, false, withMeshopt).scene

useGLTF.preload(MODEL_URL, false, false, withMeshopt)
