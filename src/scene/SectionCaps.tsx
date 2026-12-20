import { useThree } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import {
  AlwaysStencilFunc,
  Box3,
  BackSide,
  DecrementWrapStencilOp,
  DoubleSide,
  FrontSide,
  IncrementWrapStencilOp,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  NotEqualStencilFunc,
  type Plane,
  PlaneGeometry,
  ReplaceStencilOp,
  type BufferGeometry,
} from 'three'
import { useExplorer } from '../app/explorerStore'
import { COCHLEA_STRUCTURES, type CochleaStructureId } from '../content/cochleaStructures'
import { capGeometry, capOrientation } from './capGeometry'
import { cutPattern } from './cutPattern'
import { applyCutPattern } from './cutPatternShader'
import { cutFaceColor } from './structureLook'
import { emphasis, hasCutFace, isEmphasised } from './structureStyle'

/** Drawn after every structure, two passes per structure: stencil, then cap. */
const BASE_ORDER = 100
/** Around each structure's bounds, so the cap surely covers its cut face (mm). */
const CAP_MARGIN = 0.1

interface Cap {
  id: CochleaStructureId
  stencil: Mesh[]
  cap: Mesh<PlaneGeometry, MeshStandardMaterial>
}

function stencilPass(geometry: BufferGeometry, plane: Plane, back: boolean, order: number): Mesh {
  const material = new MeshBasicMaterial({
    side: back ? BackSide : FrontSide,
    clippingPlanes: [plane],
    depthWrite: false,
    depthTest: false,
    colorWrite: false,
    stencilWrite: true,
    stencilFunc: AlwaysStencilFunc,
    // Inside a closed surface, a ray crosses one more back face than front faces.
    stencilZPass: back ? IncrementWrapStencilOp : DecrementWrapStencilOp,
    stencilFail: back ? IncrementWrapStencilOp : DecrementWrapStencilOp,
    stencilZFail: back ? IncrementWrapStencilOp : DecrementWrapStencilOp,
  })
  const mesh = new Mesh(geometry, material)
  mesh.renderOrder = order
  return mesh
}

/**
 * Solid cut faces for the mid-modiolar section: without them the clipped scalae read as open,
 * translucent shells. Classic stencil capping (three.js `webgl_clipping_stencil`): each closed
 * mesh marks the pixels where the plane lies inside it, and a plane in the structure's colour
 * fills them, with a procedural texture of its tissue (`cutPattern`). Requires a stencil buffer (`gl.stencil`) and closed, consistently wound meshes,
 * which the generator tests.
 */
export function SectionCaps({
  structures,
  plane,
}: {
  structures: readonly { id: CochleaStructureId; mesh: { geometry: BufferGeometry } }[]
  plane: Plane
}) {
  const { display, selected, hovered } = useExplorer()
  const invalidate = useThree((s) => s.invalidate)

  const caps = useMemo<Cap[]>(
    () =>
      structures.map(({ id, mesh: { geometry } }, i) => {
        const order = BASE_ORDER + 2 * i
        const material = new MeshStandardMaterial({
          color: COCHLEA_STRUCTURES[id].color,
          roughness: 0.9,
          side: DoubleSide,
          stencilWrite: true,
          stencilRef: 0,
          stencilFunc: NotEqualStencilFunc,
          // Resets the stencil wherever the cap is drawn, ready for the next structure.
          stencilFail: ReplaceStencilOp,
          stencilZFail: ReplaceStencilOp,
          stencilZPass: ReplaceStencilOp,
        })
        applyCutPattern(material, cutPattern(id))
        if (!geometry.boundingBox) geometry.computeBoundingBox()
        const bounds = geometry.boundingBox ?? new Box3()
        const cap = new Mesh(capGeometry(bounds, plane, CAP_MARGIN), material)
        cap.renderOrder = order + 1
        cap.quaternion.copy(capOrientation(plane))
        plane.coplanarPoint(cap.position)
        return {
          id,
          stencil: [
            stencilPass(geometry, plane, true, order),
            stencilPass(geometry, plane, false, order),
          ],
          cap,
        }
      }),
    [structures, plane],
  )

  useEffect(
    () => () => {
      for (const { stencil, cap } of caps) {
        for (const m of stencil) (m.material as MeshBasicMaterial).dispose()
        cap.geometry.dispose()
        cap.material.dispose()
      }
    },
    [caps],
  )

  useEffect(() => {
    for (const { id, stencil, cap } of caps) {
      const content = COCHLEA_STRUCTURES[id]
      const visible = hasCutFace(display[id], content)
      for (const m of stencil) m.visible = visible
      cap.visible = visible
      cap.material.color.set(cutFaceColor(id, isEmphasised(id, { selected, hovered })))
      cap.material.emissive.set(content.color)
      // Gentler than on the shells: an opaque, matte face saturates quickly.
      cap.material.emissiveIntensity = emphasis(
        id,
        { selected, hovered },
        { selected: 0.12, hovered: 0.05 },
      )
    }
    invalidate()
  }, [caps, display, selected, hovered, invalidate])

  return (
    <group>
      {caps.map(({ id, stencil, cap }) => (
        <group key={id}>
          {stencil.map((m, i) => (
            <primitive key={i} object={m} />
          ))}
          <primitive object={cap} />
        </group>
      ))}
    </group>
  )
}
