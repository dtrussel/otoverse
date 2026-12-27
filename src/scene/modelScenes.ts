import { useLoader } from '@react-three/fiber'
import { useEffect } from 'react'
import { Mesh, type Object3D } from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import type { ArrayId } from '../content/arrays'
import { arrayManifest, cochleaManifest } from '../content/manifest'
import { DEFAULT_EAR_SIDE, type EarSide } from '../domain/earSide'
import { mirrorGeometry } from './mirrorGeometry'

const assetUrl = ({ asset }: { asset: { path: string } }) =>
  `${import.meta.env.BASE_URL}${asset.path}`

const MODEL_URL = assetUrl(cochleaManifest)

// The GLBs are meshopt-compressed (tools/assets/compress_glb.mjs); three brings the decoder.
const withMeshopt = (loader: GLTFLoader) => void loader.setMeshoptDecoder(MeshoptDecoder)

const mirrored = new WeakMap<Object3D, Object3D>()

/** The model as generated, or its one copy with every mesh mirrored for the other ear. */
function sceneOnSide(source: Object3D, side: EarSide): Object3D {
  if (side === DEFAULT_EAR_SIDE) return source
  let copy = mirrored.get(source)
  if (!copy) {
    copy = source.clone(true)
    for (const mesh of meshesIn(copy)) mesh.geometry = mirrorGeometry(mesh.geometry)
    mirrored.set(source, copy)
  }
  return copy
}

export function meshesIn(scene: Object3D): Mesh[] {
  const out: Mesh[] = []
  scene.traverse((obj) => {
    if (obj instanceof Mesh) out.push(obj)
  })
  return out
}

/**
 * One ear's meshes, named by structure id: the same objects for every caller. Suspends until the
 * model has loaded.
 */
export function useCochleaScene(side: EarSide): Object3D {
  return sceneOnSide(useLoader(GLTFLoader, MODEL_URL, withMeshopt).scene, side)
}

useLoader.preload(GLTFLoader, MODEL_URL, withMeshopt)

/** The arrays loaded so far. One that failed is not in here, so it can be tried again. */
const arrays = new Map<ArrayId, Object3D>()

async function loadArray(id: ArrayId): Promise<void> {
  if (arrays.has(id)) return
  const loader = new GLTFLoader()
  withMeshopt(loader)
  arrays.set(id, (await loader.loadAsync(assetUrl(arrayManifest(id)))).scene)
}

/**
 * Loads the chosen array when the state says it is wanted, and reports how that went. It never
 * suspends or throws: the cochlea stays on screen whatever happens to the array.
 */
export function useArrayLoader() {
  const { array, arrayLoad } = useExplorer()
  const dispatch = useExplorerDispatch()
  const wanted = arrayLoad === 'loading' ? array : null
  useEffect(() => {
    if (wanted === null) return
    let current = true
    const report = (status: 'ready' | 'failed') => () => {
      if (current) dispatch({ type: 'arrayLoad', array: wanted, status })
    }
    loadArray(wanted).then(report('ready'), report('failed'))
    return () => {
      current = false
    }
  }, [wanted, dispatch])
}

/** The meshes of the array shown, on the given ear; null while there is none to show. */
export function useArrayScene(side: EarSide): Object3D | null {
  const { array, arrayLoad } = useExplorer()
  const source = array && arrayLoad === 'ready' ? arrays.get(array) : undefined
  return source ? sceneOnSide(source, side) : null
}
