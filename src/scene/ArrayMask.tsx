import { useEffect, useMemo } from 'react'
import { DoubleSide, MeshBasicMaterial, type Plane } from 'three'
import { useExplorer } from '../app/explorerStore'
import { ARRAY_RENDER_ORDER, type Part } from './parts'
import { displayOf, hidesArray, isDrawn } from './structureStyle'

/**
 * Lets the dense but not opaque structures (the stria vascularis) hide the array behind them. The
 * array is drawn after every shell, and they write no depth themselves: writing it earlier would
 * also cut the shells behind them. So their depth alone is drawn once more, right before the
 * array, and the structures look the same with and without it.
 */
export function ArrayMask({ structures, clip }: { structures: readonly Part[]; clip: Plane[] }) {
  const { display } = useExplorer()
  const material = useMemo(
    () =>
      new MeshBasicMaterial({
        // Three draws all opaque objects first, whatever their order.
        transparent: true,
        colorWrite: false,
        side: DoubleSide,
        clippingPlanes: clip,
      }),
    [clip],
  )
  useEffect(() => () => material.dispose(), [material])
  return structures
    .filter(({ id }) => {
      const d = displayOf(display, id)
      return isDrawn(d) && hidesArray(d) && d.opacity < 0.999
    })
    .map(({ id, mesh }) => (
      <mesh
        key={id}
        geometry={mesh.geometry}
        material={material}
        renderOrder={ARRAY_RENDER_ORDER - 0.5}
        // Not an object of its own to the pointer.
        raycast={() => null}
        // The geometry belongs to the structure.
        dispose={null}
      />
    ))
}
