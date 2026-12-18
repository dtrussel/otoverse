import { useGLTF } from '@react-three/drei'
import { useThree, type ThreeEvent } from '@react-three/fiber'
import { useEffect, useMemo, useState } from 'react'
import { BufferAttribute, Color, Mesh, MeshPhysicalMaterial, type Object3D } from 'three'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import {
  COCHLEA_STRUCTURES,
  isCochleaStructureId,
  type CochleaStructureId,
} from '../content/cochleaStructures'
import { cochleaManifest } from '../content/manifest'
import { formatFrequency, frequencyFromBase } from '../domain/greenwood'
import { FrequencyProbe } from './FrequencyProbe'
import { tonotopicColors } from './tonotopy'

export const MODEL_URL = `${import.meta.env.BASE_URL}${cochleaManifest.asset.path}`

const HIGHLIGHT = new Color('#ffffff')
/** Shells fainter than this do not capture hover or clicks. */
const PICK_MIN_OPACITY = 0.2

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
  'round-window': 2,
  'scala-media': 3,
  helicotrema: 4,
  'scala-tympani': 5,
  'scala-vestibuli': 6,
}

function prepareMeshes(scene: Object3D): StructureMesh[] {
  const out: StructureMesh[] = []
  scene.traverse((obj) => {
    if (!(obj instanceof Mesh) || !isCochleaStructureId(obj.name)) return
    const id = obj.name
    const content = COCHLEA_STRUCTURES[id]
    const material = new MeshPhysicalMaterial({
      color: content.color,
      roughness: id === 'modiolus' || id === 'osseous-spiral-lamina' ? 0.75 : 0.45,
      clearcoat: content.fluid ? 0.6 : 0.1,
      clearcoatRoughness: 0.35,
      sheen: content.fluid ? 0.25 : 0,
      side: 2, // DoubleSide: translucent shells read better from inside
    })
    if (id === 'basilar-membrane') {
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
  const { scene } = useGLTF(MODEL_URL, false)
  const structures = useMemo(() => prepareMeshes(scene), [scene])
  const { display, selected, hovered, showTonotopy } = useExplorer()
  const dispatch = useExplorerDispatch()
  const invalidate = useThree((s) => s.invalidate)
  const [probe, setProbe] = useState<{ point: [number, number, number]; text: string } | null>(null)

  useEffect(() => {
    for (const { id, mesh, material } of structures) {
      const d = display[id]
      mesh.visible = d.visible && d.opacity > 0.001
      const transparent = d.opacity < 0.999
      if (material.transparent !== transparent) material.needsUpdate = true
      material.transparent = transparent
      material.opacity = d.opacity
      material.depthWrite = !transparent
      // Self-shadowing on translucent shells causes acne; only opaque parts receive.
      mesh.receiveShadow = !transparent
      mesh.castShadow = d.opacity > 0.5
      const tonotopic = showTonotopy && id === 'basilar-membrane'
      if (material.vertexColors !== tonotopic) material.needsUpdate = true
      material.vertexColors = tonotopic
      material.color.set(tonotopic ? '#ffffff' : COCHLEA_STRUCTURES[id].color)
      // A white glow would wash out the frequency map, so the tonotopic membrane gets none.
      const emphasis = tonotopic ? 0 : id === selected ? 0.28 : id === hovered ? 0.12 : 0
      material.emissive.copy(HIGHLIGHT)
      material.emissiveIntensity = emphasis
    }
    // Materials were mutated outside React: request a frame (frameloop="demand").
    invalidate()
  }, [structures, display, selected, hovered, showTonotopy, invalidate])

  /** Hit structure, or null for faint shells the pointer should pass through. */
  const idOf = (e: ThreeEvent<PointerEvent | MouseEvent>): CochleaStructureId | null => {
    const name = e.object.name
    if (!isCochleaStructureId(name)) return null
    return display[name].opacity >= PICK_MIN_OPACITY ? name : null
  }

  return (
    <group>
      <primitive
        object={scene}
        onPointerOver={(e: ThreeEvent<PointerEvent>) => {
          const id = idOf(e)
          if (!id) return
          e.stopPropagation()
          dispatch({ type: 'hover', id })
          document.body.style.cursor = 'pointer'
        }}
        onPointerOut={() => {
          dispatch({ type: 'hover', id: null })
          document.body.style.cursor = ''
          setProbe(null)
        }}
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          if (!showTonotopy || idOf(e) !== 'basilar-membrane' || !e.uv) return
          e.stopPropagation()
          const hz = frequencyFromBase(e.uv.x)
          setProbe({ point: e.point.toArray(), text: `≈ ${formatFrequency(hz)}` })
        }}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          const id = idOf(e)
          if (!id) return
          e.stopPropagation()
          dispatch({ type: 'select', id })
        }}
      />
      {showTonotopy && probe && <FrequencyProbe point={probe.point} text={probe.text} />}
    </group>
  )
}

useGLTF.preload(MODEL_URL, false)
