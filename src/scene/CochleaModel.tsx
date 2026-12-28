import { useThree, type ThreeEvent } from '@react-three/fiber'
import { useEffect, useMemo, useState } from 'react'
import { Plane, Vector3, type Intersection } from 'three'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { isArrayId, type PartId } from '../content/arrays'
import { isKeptBySection, sectionPlane } from '../content/section'
import { DEFAULT_EAR_SIDE, EAR_SIDES, type EarSide } from '../domain/earSide'
import { formatFrequency } from '../domain/greenwood'
import { ArrayMask } from './ArrayMask'
import { ContactTags } from './ContactTags'
import { FrequencyProbe } from './FrequencyProbe'
import { HiddenContact } from './HiddenContact'
import { useArrayScene, useCochleaScene } from './modelScenes'
import { arrayParts, cochleaParts, type Part } from './parts'
import { SectionCaps } from './SectionCaps'
import { SINGLED_OUT_COLOR, surfaceColor } from './structureLook'
import {
  displayOf,
  emphasis,
  emphasisOnPart,
  hasCutFace,
  isDrawn,
  isEmphasised,
  isSingledOut,
} from './structureStyle'
import { cutFaceAt } from './sectionPick'
import { probeFrequency } from './tonotopy'
import { visibleHit } from './visibleHit'

/** Requires `gl.localClippingEnabled` (set in Viewer). */
const SECTIONS = Object.fromEntries(
  EAR_SIDES.map((side) => {
    const { normal, constant } = sectionPlane(side)
    return [side, [new Plane(new Vector3(...normal), constant)]]
  }),
) as Record<EarSide, [Plane]>
const NO_CLIP: Plane[] = []

/** Off the GPU when the parts go; three uploads them again when they return. */
function useDisposal(parts: readonly Part[], geometries: boolean) {
  useEffect(
    () => () => {
      for (const { mesh, material } of parts) {
        material.dispose()
        if (geometries) mesh.geometry.dispose()
      }
    },
    [parts, geometries],
  )
}

/** One ear, with the electrode array shown in it. Mounted anew for the other side (its `key` in Viewer). */
export function CochleaModel({ side }: { side: EarSide }) {
  const scene = useCochleaScene(side)
  const { display, array, selected, contact, hovered, hoveredContact, showTonotopy, showSection } =
    useExplorer()
  const arrayScene = useArrayScene(side)
  const structures = useMemo(() => cochleaParts(scene), [scene])
  const implant = useMemo(
    () => (array && arrayScene ? arrayParts(array, arrayScene) : []),
    [array, arrayScene],
  )
  // The array last: its cut face lies within the scala's, and is drawn over it.
  const parts = useMemo(() => [...structures, ...implant], [structures, implant])
  const dispatch = useExplorerDispatch()
  const clip = SECTIONS[side]
  const [plane] = clip
  const invalidate = useThree((s) => s.invalidate)
  const gl = useThree((s) => s.gl)
  const [probe, setProbe] = useState<{ point: [number, number, number]; text: string } | null>(null)

  useEffect(() => {
    for (const part of parts) {
      const { id, mesh, material, look } = part
      const d = displayOf(display, id)
      mesh.visible = isDrawn(d)
      const opacity = d.opacity * part.opacity
      const translucent = opacity < 0.999
      // An array is drawn with the transparent parts: after the shells.
      const transparent = translucent || isArrayId(id)
      if (material.transparent !== transparent) material.needsUpdate = true
      material.transparent = transparent
      material.opacity = opacity
      material.depthWrite = !translucent
      // Self-shadowing on translucent shells causes acne; only opaque parts receive.
      mesh.receiveShadow = !translucent
      mesh.castShadow = opacity > 0.5
      const tonotopic = showTonotopy && look.tonotopic === true
      if (material.vertexColors !== tonotopic) material.needsUpdate = true
      material.vertexColors = tonotopic
      const state = { selected, contact, hovered, hoveredContact }
      const on = emphasisOnPart(part, state)
      const singledOut = isSingledOut(part, state)
      const emphasised = isEmphasised(id, on)
      material.color.set(
        tonotopic ? '#ffffff' : singledOut ? SINGLED_OUT_COLOR : surfaceColor(look, emphasised),
      )
      // A glow would wash out the frequency map, so the tonotopic structures get none.
      material.emissive.set(singledOut ? SINGLED_OUT_COLOR : look.color)
      material.emissiveIntensity = tonotopic
        ? 0
        : emphasis(
            id,
            on,
            singledOut ? { selected: 0.5, hovered: 0.25 } : { selected: 0.22, hovered: 0.1 },
          )
      const clipping = showSection ? clip : NO_CLIP
      if (material.clippingPlanes !== clipping) material.needsUpdate = true
      material.clippingPlanes = clipping
      material.clipShadows = true
    }
    // What casts the shadows may have changed (the shadow map is not redrawn every frame, see
    // Viewer).
    gl.shadowMap.needsUpdate = true
    // Materials were mutated outside React: request a frame (frameloop="demand").
    invalidate()
  }, [
    parts,
    display,
    selected,
    contact,
    hovered,
    hoveredContact,
    showTonotopy,
    showSection,
    clip,
    gl,
    invalidate,
  ])

  useDisposal(structures, side !== DEFAULT_EAR_SIDE)
  useDisposal(implant, true)

  /**
   * What the user can see under the pointer (`visibleHit`). While the section is shown, geometry
   * on the clipped side is passed through too (raycasting ignores clipping planes), and a solid
   * cut face in front of the rest wins.
   */
  const pick = (
    e: ThreeEvent<PointerEvent | MouseEvent>,
  ): { id: PartId; contact: number | null; hit: Intersection } | null => {
    const nearest = visibleHit(
      e.intersections.flatMap((hit) => {
        const part = parts.find((p) => p.mesh === hit.object)
        if (!part || (showSection && !isKeptBySection(hit.point.toArray(), side))) return []
        const { id, contact } = part
        return {
          id,
          contact,
          hit,
          distance: hit.distance,
          display: displayOf(display, id),
          array: isArrayId(id),
        }
      }),
    )
    if (!showSection) return nearest
    // Later caps are drawn over earlier ones on the shared plane: test them first.
    const capped = parts.filter((p) => hasCutFace(displayOf(display, p.id), p.look)).reverse()
    const cut = cutFaceAt(e.ray, plane, capped)
    if (cut && (!nearest || cut.distance < nearest.hit.distance)) {
      const contact = capped.find((p) => p.mesh === cut.mesh)?.contact ?? null
      return {
        id: cut.id,
        contact,
        hit: { distance: cut.distance, point: cut.point, object: cut.mesh },
      }
    }
    return nearest
  }

  return (
    <group>
      <group
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          // Intersections are sorted by distance; handle them once, at the nearest object.
          if (e.object !== e.intersections[0]?.object) return
          const picked = pick(e)
          dispatch({ type: 'hover', id: picked?.id ?? null, contact: picked?.contact ?? null })
          document.body.style.cursor = picked ? 'pointer' : ''
          const uv = picked?.hit.uv
          const hz = showTonotopy && picked && uv ? probeFrequency(picked.id, uv.x) : null
          if (picked && hz !== null) {
            setProbe({ point: picked.hit.point.toArray(), text: `≈ ${formatFrequency(hz)}` })
          } else setProbe(null)
        }}
        onPointerLeave={() => {
          dispatch({ type: 'hover', id: null })
          document.body.style.cursor = ''
          setProbe(null)
        }}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          if (e.object !== e.intersections[0]?.object) return
          const picked = pick(e)
          dispatch({ type: 'select', id: picked?.id ?? null, contact: picked?.contact ?? null })
        }}
      >
        <primitive object={scene} />
        {arrayScene && <primitive key={arrayScene.uuid} object={arrayScene} />}
      </group>
      {arrayScene && <ArrayMask structures={structures} clip={showSection ? clip : NO_CLIP} />}
      <HiddenContact implant={implant} clip={showSection ? clip : NO_CLIP} />
      {showSection && <SectionCaps parts={parts} plane={plane} />}
      <ContactTags />
      {showTonotopy && probe && <FrequencyProbe point={probe.point} text={probe.text} />}
    </group>
  )
}
