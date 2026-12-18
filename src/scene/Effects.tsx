import type { CameraControls } from '@react-three/drei'
import { useFrame, useThree } from '@react-three/fiber'
import {
  DepthOfField,
  EffectComposer,
  N8AO,
  Outline,
  SMAA,
  ToneMapping,
} from '@react-three/postprocessing'
import { ToneMappingMode, type DepthOfFieldEffect } from 'postprocessing'
import { useEffect, useMemo, useRef } from 'react'
import { CanvasTexture, SRGBColorSpace, Vector3 } from 'three'
import { useExplorer } from '../app/explorerStore'
import { COCHLEA_STRUCTURES } from '../content/cochleaStructures'

/**
 * The page's radial gradient (see App), drawn inside the canvas: the composer's output is
 * opaque, so the CSS background behind the canvas no longer shows through.
 */
function backdrop(): CanvasTexture {
  const canvas = document.createElement('canvas')
  canvas.width = 512
  canvas.height = 512
  const ctx = canvas.getContext('2d')
  if (ctx) {
    const g = ctx.createRadialGradient(256, 179, 0, 256, 179, 0.7 * 362)
    g.addColorStop(0, '#1b2536')
    g.addColorStop(1, '#0b0f17')
    ctx.fillStyle = g
    ctx.fillRect(0, 0, 512, 512)
  }
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  return texture
}

/**
 * Post-processing for the medical-illustration look: ambient occlusion in the folds of the
 * spiral, an outline in the key colour around the selected structure, a shallow depth of field
 * focused on the orbit target, and filmic tone mapping. Loaded lazily (see Viewer); the scene
 * looks complete without it.
 *
 * Distances are in scene units (millimetres).
 */
export default function Effects() {
  const { selected, showSection } = useExplorer()
  const scene = useThree((s) => s.scene)
  const controls = useThree((s) => s.controls) as CameraControls | null
  const dof = useRef<DepthOfFieldEffect>(null)
  const focus = useMemo(() => new Vector3(), [])

  useEffect(() => {
    const texture = backdrop()
    scene.background = texture
    // Filmic tone mapping darkens the dark gradient; brighten it back to the page's colours.
    scene.backgroundIntensity = 1.7
    return () => {
      scene.background = null
      scene.backgroundIntensity = 1
      texture.dispose()
    }
  }, [scene])

  // The outline pass ignores clipping planes: it would trace the half the section removes.
  // While the section is shown, the selected structure's cut face carries the emphasis instead.
  const selection = useMemo(() => {
    const mesh = selected && !showSection ? scene.getObjectByName(selected) : undefined
    return mesh ? [mesh] : []
  }, [scene, selected, showSection])

  // Keep the sharp zone on whatever the camera orbits around.
  useFrame(() => {
    if (!controls || !dof.current) return
    controls.getTarget(focus)
    dof.current.target = focus
  })

  return (
    // The stencil buffer keeps the section caps working inside the composer.
    <EffectComposer stencilBuffer autoClear={false} multisampling={0}>
      <N8AO aoRadius={0.9} distanceFalloff={0.6} intensity={2.2} quality="medium" />
      <Outline
        selection={selection}
        visibleEdgeColor={selected ? COCHLEA_STRUCTURES[selected].color : '#ffffff'}
        hiddenEdgeColor="#000000"
        edgeStrength={3}
        blur
      />
      <DepthOfField ref={dof} worldFocusRange={18} bokehScale={0.8} />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <SMAA />
    </EffectComposer>
  )
}
