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
import { CanvasTexture, Color, SRGBColorSpace, Vector3 } from 'three'
import { useExplorer } from '../app/explorerStore'
import { isArrayId, partContent } from '../content/arrays'
import { arrayContact } from '../content/manifest'
import { BACKDROP } from './backdrop'
import { SINGLED_OUT_COLOR } from './structureLook'
import { displayOf, isProminent } from './structureStyle'
import { meshesIn, useArrayScene, useCochleaScene } from './modelScenes'
import { beforeAcesFilmic } from './toneMapping'

/** Colour stops of the in-canvas gradient: enough that it follows the CSS gradient closely. */
const BACKDROP_STOPS = 8

/**
 * The page's radial gradient, drawn inside the canvas: the composer's output is opaque, so the
 * CSS background behind the canvas no longer shows through. The colours are those that the
 * tone mapping pass maps onto the page's, so the background does not change when the effects
 * are dropped.
 */
function backdropTexture(): CanvasTexture {
  const size = 512
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const ctx = canvas.getContext('2d')
  if (ctx) {
    const cx = size / 2
    const cy = BACKDROP.centerY * size
    // Distance from the centre to the farthest corner, as CSS sizes a default radial gradient.
    const farthestCorner = Math.hypot(cx, size - cy)
    const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, BACKDROP.extent * farthestCorner)
    // CSS interpolates gradients between the sRGB-encoded values: so do the stops here.
    const inner = new Color()
    const outer = new Color()
    new Color(BACKDROP.inner).getRGB(inner, SRGBColorSpace)
    new Color(BACKDROP.outer).getRGB(outer, SRGBColorSpace)
    for (let i = 0; i <= BACKDROP_STOPS; i++) {
      const t = i / BACKDROP_STOPS
      const encoded = new Color().lerpColors(inner, outer, t)
      const target = new Color().setRGB(encoded.r, encoded.g, encoded.b, SRGBColorSpace)
      g.addColorStop(t, `#${beforeAcesFilmic(target).getHexString()}`)
    }
    ctx.fillStyle = g
    ctx.fillRect(0, 0, size, size)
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
  const { selected, contact, showSection, display, side } = useExplorer()
  const scene = useThree((s) => s.scene)
  // Suspends until the model has loaded: a structure selected by a link is then there to outline.
  const model = useCochleaScene(side)
  const arrayScene = useArrayScene(side)
  const canvas = useThree((s) => s.gl.domElement)
  // CameraRig registers its CameraControls as the default controls (`makeDefault`).
  const controls = useThree((s) => s.controls) as CameraControls | null
  const dof = useRef<DepthOfFieldEffect>(null)
  const focus = useMemo(() => new Vector3(), [])

  // Tells the E2E tests (and anyone inspecting the page) that the effects are mounted.
  useEffect(() => {
    canvas.dataset.effects = 'on'
    return () => {
      delete canvas.dataset.effects
    }
  }, [canvas])

  useEffect(() => {
    const texture = backdropTexture()
    scene.background = texture
    return () => {
      scene.background = null
      texture.dispose()
    }
  }, [scene])

  // The outline pass ignores clipping planes: it would trace the half the section removes.
  // While the section is shown, the selected structure's cut face carries the emphasis instead.
  // Hidden and faint structures get no outline either, as they get no cut face.
  const outlined =
    selected && !showSection && isProminent(displayOf(display, selected)) ? selected : null
  const selection = useMemo(() => {
    if (!outlined) return []
    if (isArrayId(outlined)) {
      // An array is outlined as a whole, body and contacts, unless one contact is selected.
      const only = contact === null ? null : arrayContact(outlined, contact)?.meshName
      const meshes = arrayScene ? meshesIn(arrayScene) : []
      return only ? meshes.filter((mesh) => mesh.name === only) : meshes
    }
    const mesh = model.getObjectByName(outlined)
    return mesh ? [mesh] : []
  }, [model, arrayScene, outlined, contact])

  // Keep the sharp zone on whatever the camera orbits around.
  useFrame(() => {
    if (!controls || !dof.current) return
    controls.getTarget(focus)
    dof.current.target = focus
  })

  const outlineColor =
    contact !== null ? SINGLED_OUT_COLOR : selected ? partContent(selected).color : '#ffffff'

  return (
    // The stencil buffer keeps the section caps working inside the composer.
    <EffectComposer stencilBuffer autoClear={false} multisampling={0}>
      <N8AO aoRadius={0.9} distanceFalloff={0.6} intensity={2.2} quality="medium" />
      <Outline
        selection={selection}
        visibleEdgeColor={outlineColor}
        // The outline's depth test takes every mesh for opaque, the see-through shells and the
        // plane of the ground shadow too, so "hidden" edges are often in plain sight.
        hiddenEdgeColor={outlineColor}
        edgeStrength={3}
        blur
      />
      <DepthOfField ref={dof} worldFocusRange={18} bokehScale={0.8} />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <SMAA />
    </EffectComposer>
  )
}
