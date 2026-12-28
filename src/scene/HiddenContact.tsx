import { useEffect, useMemo } from 'react'
import { GreaterDepth, MeshBasicMaterial, type Plane } from 'three'
import { useExplorer } from '../app/explorerStore'
import { ARRAY_RENDER_ORDER, type Part } from './parts'
import { SINGLED_OUT_COLOR } from './structureLook'
import { isSingledOut } from './structureStyle'

/**
 * Shows the contact selected or pointed at through whatever hides it (bone, or a dense shell): it
 * is drawn once more, faintly, only where something lies in front of it. The section still cuts it
 * away.
 */
export function HiddenContact({ implant, clip }: { implant: readonly Part[]; clip: Plane[] }) {
  const state = useExplorer()
  const material = useMemo(
    () =>
      new MeshBasicMaterial({
        color: SINGLED_OUT_COLOR,
        transparent: true,
        opacity: 0.45,
        depthFunc: GreaterDepth,
        depthWrite: false,
        clippingPlanes: clip,
      }),
    [clip],
  )
  useEffect(() => () => material.dispose(), [material])
  return implant
    .filter((part) => isSingledOut(part, state))
    .map(({ mesh }) => (
      <mesh
        key={mesh.name}
        geometry={mesh.geometry}
        material={material}
        // Once everything that can hide it has written its depth.
        renderOrder={ARRAY_RENDER_ORDER + 2}
        // Not an object of its own to the pointer.
        raycast={() => null}
        // The geometry belongs to the array.
        dispose={null}
      />
    ))
}
