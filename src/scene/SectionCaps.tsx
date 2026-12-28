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
import { capGeometry, capOrientation } from './capGeometry'
import { applyCutPattern } from './cutPatternShader'
import type { Part } from './parts'
import { cutFaceColor, SINGLED_OUT_COLOR } from './structureLook'
import {
  displayOf,
  emphasis,
  emphasisOnPart,
  hasCutFace,
  isEmphasised,
  isSingledOut,
} from './structureStyle'

/** Drawn after every part, two passes per part: stencil, then cap. */
const BASE_ORDER = 100
/** Around each structure's bounds, so the cap surely covers its cut face (mm). */
const CAP_MARGIN = 0.1

interface Cap {
  part: Part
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
export function SectionCaps({ parts, plane }: { parts: readonly Part[]; plane: Plane }) {
  const { display, selected, contact, hovered, hoveredContact } = useExplorer()
  const invalidate = useThree((s) => s.invalidate)

  const caps = useMemo<Cap[]>(
    () =>
      parts.flatMap((part, i) => {
        const { look, mesh } = part
        const { geometry } = mesh
        if (!geometry.boundingBox) geometry.computeBoundingBox()
        const bounds = geometry.boundingBox ?? new Box3()
        // Most contacts of an array lie clear of the plane.
        if (!plane.intersectsBox(bounds)) return []
        const order = BASE_ORDER + 2 * i
        const material = new MeshStandardMaterial({
          color: look.color,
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
        applyCutPattern(material, look.cutPattern)
        const cap = new Mesh(capGeometry(bounds, plane, CAP_MARGIN), material)
        cap.renderOrder = order + 1
        cap.quaternion.copy(capOrientation(plane))
        plane.coplanarPoint(cap.position)
        return {
          part,
          stencil: [
            stencilPass(geometry, plane, true, order),
            stencilPass(geometry, plane, false, order),
          ],
          cap,
        }
      }),
    [parts, plane],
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
    for (const { part, stencil, cap } of caps) {
      const { id, look } = part
      const visible = hasCutFace(displayOf(display, id), look)
      for (const m of stencil) m.visible = visible
      cap.visible = visible
      const state = { selected, contact, hovered, hoveredContact }
      const emphasised = emphasisOnPart(part, state)
      const singledOut = isSingledOut(part, state)
      cap.material.color.set(
        singledOut ? SINGLED_OUT_COLOR : cutFaceColor(look, isEmphasised(id, emphasised)),
      )
      cap.material.emissive.set(singledOut ? SINGLED_OUT_COLOR : look.color)
      // Gentler than on the shells: an opaque, matte face saturates quickly.
      cap.material.emissiveIntensity = emphasis(id, emphasised, { selected: 0.12, hovered: 0.05 })
    }
    invalidate()
  }, [caps, display, selected, contact, hovered, hoveredContact, invalidate])

  return (
    <group>
      {caps.map(({ part, stencil, cap }) => (
        <group key={part.mesh.name}>
          {stencil.map((m, i) => (
            <primitive key={i} object={m} />
          ))}
          <primitive object={cap} />
        </group>
      ))}
    </group>
  )
}
