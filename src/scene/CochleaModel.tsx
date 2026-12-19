import { useGLTF } from '@react-three/drei'
import { useThree, type ThreeEvent } from '@react-three/fiber'
import { useEffect, useMemo, useState } from 'react'
import {
  BufferAttribute,
  DoubleSide,
  FrontSide,
  Mesh,
  MeshPhysicalMaterial,
  Plane,
  Vector3,
  type Intersection,
  type Object3D,
} from 'three'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import {
  COCHLEA_STRUCTURES,
  isCochleaStructureId,
  type CochleaStructureId,
} from '../content/cochleaStructures'
import { cochleaManifest } from '../content/manifest'
import { isKeptBySection, SECTION_PLANE } from '../content/section'
import { formatFrequency, frequencyFromBase } from '../domain/greenwood'
import { FrequencyProbe } from './FrequencyProbe'
import { SectionCaps } from './SectionCaps'
import { surfaceColor, TISSUE_MATERIAL } from './structureLook'
import { emphasis, hasCutFace, isDrawn, isEmphasised, PICK_MIN_OPACITY } from './structureStyle'
import { cutFaceAt } from './sectionPick'
import { tonotopicColors } from './tonotopy'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'

export const MODEL_URL = `${import.meta.env.BASE_URL}${cochleaManifest.asset.path}`

// The GLB is meshopt-compressed (tools/assets/compress_glb.mjs). Use three's own decoder
// (instead of the three-stdlib one drei would pick), so no extra runtime dependency decodes it.
const withMeshopt: NonNullable<Parameters<typeof useGLTF>[3]> = (loader) => {
  loader.setMeshoptDecoder(MeshoptDecoder)
}

/** Requires `gl.localClippingEnabled` (set in Viewer). */
const SECTION = new Plane(new Vector3(...SECTION_PLANE.normal), SECTION_PLANE.constant)
const SECTION_CLIP = [SECTION]
const NO_CLIP: Plane[] = []

interface StructureMesh {
  id: CochleaStructureId
  mesh: Mesh
  material: MeshPhysicalMaterial
}

/** Draw order: inner, opaque structures first, translucent shells last. */
const RENDER_ORDER: Record<CochleaStructureId, number> = {
  modiolus: 0,
  'osseous-spiral-lamina': 1,
  'basilar-membrane': 1,
  'spiral-limbus': 1,
  'organ-of-corti': 1,
  'spiral-ganglion': 1,
  'cochlear-nerve': 1,
  'stria-vascularis': 2,
  'tectorial-membrane': 2,
  'round-window': 2,
  'scala-media': 3,
  helicotrema: 4,
  'scala-tympani': 5,
  'scala-vestibuli': 6,
  'spiral-ligament': 6,
  'otic-capsule': 7,
}

/**
 * Shells that enclose other structures draw their front faces only: the walls of their
 * cavities face the camera behind what they hold, instead of adding a second veil in front.
 * The other translucent shells read better from inside, so they draw both sides.
 */
const ENCLOSING: ReadonlySet<CochleaStructureId> = new Set(['otic-capsule'])

/**
 * Structures that carry the tonotopic map: the basilar membrane and the organ of Corti on it
 * (its uv.x runs along the same stretch of the partition, from 3° on: within half a percent).
 */
const TONOTOPIC: ReadonlySet<CochleaStructureId> = new Set(['basilar-membrane', 'organ-of-corti'])

function prepareMeshes(scene: Object3D): StructureMesh[] {
  const out: StructureMesh[] = []
  scene.traverse((obj) => {
    if (!(obj instanceof Mesh) || !isCochleaStructureId(obj.name)) return
    const id = obj.name
    const content = COCHLEA_STRUCTURES[id]
    const material = new MeshPhysicalMaterial({
      color: content.color,
      ...TISSUE_MATERIAL[content.tissue],
      side: ENCLOSING.has(id) ? FrontSide : DoubleSide,
    })
    if (TONOTOPIC.has(id)) {
      const uv = obj.geometry.getAttribute('uv')
      const xs = Array.from({ length: uv.count }, (_, i) => uv.getX(i))
      obj.geometry.setAttribute('color', new BufferAttribute(tonotopicColors(xs), 3))
    }
    obj.material = material
    obj.renderOrder = RENDER_ORDER[id]
    obj.castShadow = true
    obj.receiveShadow = true
    out.push({ id, mesh: obj, material })
  })
  return out
}

export function CochleaModel() {
  const { scene } = useGLTF(MODEL_URL, false, false, withMeshopt)
  const structures = useMemo(() => prepareMeshes(scene), [scene])
  const { display, selected, hovered, showTonotopy, showSection } = useExplorer()
  const dispatch = useExplorerDispatch()
  const invalidate = useThree((s) => s.invalidate)
  const [probe, setProbe] = useState<{ point: [number, number, number]; text: string } | null>(null)

  useEffect(() => {
    for (const { id, mesh, material } of structures) {
      const d = display[id]
      mesh.visible = isDrawn(d)
      const transparent = d.opacity < 0.999
      if (material.transparent !== transparent) material.needsUpdate = true
      material.transparent = transparent
      material.opacity = d.opacity
      material.depthWrite = !transparent
      // Self-shadowing on translucent shells causes acne; only opaque parts receive.
      mesh.receiveShadow = !transparent
      mesh.castShadow = d.opacity > 0.5
      const tonotopic = showTonotopy && TONOTOPIC.has(id)
      if (material.vertexColors !== tonotopic) material.needsUpdate = true
      material.vertexColors = tonotopic
      const content = COCHLEA_STRUCTURES[id]
      const emphasised = isEmphasised(id, { selected, hovered })
      material.color.set(tonotopic ? '#ffffff' : surfaceColor(content, emphasised))
      // A glow would wash out the frequency map, so the tonotopic structures get none.
      material.emissive.set(content.color)
      material.emissiveIntensity = tonotopic
        ? 0
        : emphasis(id, { selected, hovered }, { selected: 0.22, hovered: 0.1 })
      const clipping = showSection ? SECTION_CLIP : NO_CLIP
      if (material.clippingPlanes !== clipping) material.needsUpdate = true
      material.clippingPlanes = clipping
      material.clipShadows = true
    }
    // Materials were mutated outside React: request a frame (frameloop="demand").
    invalidate()
  }, [structures, display, selected, hovered, showTonotopy, showSection, invalidate])

  /**
   * The nearest thing the user can see under the pointer. Faint shells are passed through, and
   * so, while the section is shown, is geometry on the clipped side (raycasting ignores clipping
   * planes); a solid cut face in front of the rest wins.
   */
  const pick = (
    e: ThreeEvent<PointerEvent | MouseEvent>,
  ): { id: CochleaStructureId; hit: Intersection } | null => {
    let nearest: { id: CochleaStructureId; hit: Intersection } | null = null
    for (const hit of e.intersections) {
      const id = hit.object.name
      if (!isCochleaStructureId(id) || display[id].opacity < PICK_MIN_OPACITY) continue
      if (showSection && !isKeptBySection(hit.point.toArray())) continue
      nearest = { id, hit }
      break
    }
    if (!showSection) return nearest
    // Later caps are drawn over earlier ones on the shared plane: test them first.
    const capped = structures
      .filter((s) => hasCutFace(display[s.id], COCHLEA_STRUCTURES[s.id]))
      .reverse()
    const cut = cutFaceAt(e.ray, SECTION, capped)
    if (cut && (!nearest || cut.distance < nearest.hit.distance)) {
      return { id: cut.id, hit: { distance: cut.distance, point: cut.point, object: cut.mesh } }
    }
    return nearest
  }

  return (
    <group>
      <primitive
        object={scene}
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          // Intersections are sorted by distance; handle them once, at the nearest object.
          if (e.object !== e.intersections[0]?.object) return
          const picked = pick(e)
          dispatch({ type: 'hover', id: picked?.id ?? null })
          document.body.style.cursor = picked ? 'pointer' : ''
          const uv = picked?.hit.uv
          if (showTonotopy && picked?.id === 'basilar-membrane' && uv) {
            const hz = frequencyFromBase(uv.x)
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
          dispatch({ type: 'select', id: pick(e)?.id ?? null })
        }}
      />
      {showSection && <SectionCaps structures={structures} plane={SECTION} />}
      {showTonotopy && probe && <FrequencyProbe point={probe.point} text={probe.text} />}
    </group>
  )
}

useGLTF.preload(MODEL_URL, false, false, withMeshopt)
