import { useThree } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import {
  AlwaysStencilFunc,
  BackSide,
  DecrementWrapStencilOp,
  DoubleSide,
  FrontSide,
  IncrementWrapStencilOp,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  NotEqualStencilFunc,
  type Plane,
  PlaneGeometry,
  ReplaceStencilOp,
  type BufferGeometry,
  Quaternion,
  Vector3,
} from 'three'
import { useExplorer } from '../app/explorerStore'
import { COCHLEA_STRUCTURES, type CochleaStructureId } from '../content/cochleaStructures'
import { cutPattern } from './cutPattern'
import { applyCutPattern } from './cutPatternShader'
import { surfaceColor } from './structureLook'
import { emphasis, hasCutFace, isEmphasised } from './structureStyle'

/** Drawn after every structure, two passes per structure: stencil, then cap. */
const BASE_ORDER = 100
/** Wide enough to cover the model; the stencil trims it to each cut face. */
const CAP_SIZE = 40

interface Cap {
  id: CochleaStructureId
  stencil: Mesh[]
  cap: Mesh<PlaneGeometry, MeshStandardMaterial>
}

/**
 * Orientation of a cap: in the plane, with local +Y along the modiolar axis (world +Y) where the
 * plane contains it, so nerve fibres in the texture run along the modiolus.
 */
function capOrientation(plane: Plane): Quaternion {
  const normal = plane.normal.clone().normalize()
  const up = new Vector3(0, 1, 0).projectOnPlane(normal)
  if (up.lengthSq() < 1e-6) return new Quaternion().setFromUnitVectors(new Vector3(0, 0, 1), normal)
  up.normalize()
  const side = new Vector3().crossVectors(up, normal)
  return new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(side, up, normal))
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
        const cap = new Mesh(new PlaneGeometry(CAP_SIZE, CAP_SIZE), material)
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
      cap.material.color.set(surfaceColor(content, isEmphasised(id, { selected, hovered })))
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
