import { ContactShadows, Environment, Lightformer } from '@react-three/drei'
import { addAfterEffect, Canvas, useFrame, useThree } from '@react-three/fiber'
import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { COCHLEA_STRUCTURE_IDS } from '../content/cochleaStructures'
import { onSide } from '../domain/earSide'
import { CameraRig } from './CameraRig'
import { CochleaModel } from './CochleaModel'
import { effectsEnabled, effectsForced } from './effectsPolicy'
import { createFrameBudget, isSoftwareRenderer } from './frameBudget'
import { createFramePacer } from './framePacer'
import { useArrayLoader } from './modelScenes'
import type { SceneProps } from './sceneProps'
import { StructureLabels } from './StructureLabels'
import { usePrefersReducedMotion } from './usePrefersReducedMotion'
import { isDrawn } from './structureStyle'

/**
 * Procedural studio lighting: no HDR download, works offline. Mirrored with the model and the
 * camera, so both ears are lit alike.
 */
function Studio() {
  const { side } = useExplorer()
  return (
    <>
      <ambientLight intensity={0.18} />
      {/* Warm key light from above, casting the shadows. */}
      <directionalLight
        position={onSide([8, 16, 10], side)}
        intensity={1.8}
        color="#fff4e6"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-camera-left={-8}
        shadow-camera-right={8}
        shadow-camera-top={8}
        shadow-camera-bottom={-8}
      />
      {/* Cool rim light from behind: separates the spiral from the dark background. */}
      <directionalLight position={onSide([-10, 6, -12], side)} intensity={1} color="#e3ecff" />
      {/* Drawn once, so anew for the other side. */}
      <Environment key={side} resolution={256} frames={1}>
        <Lightformer
          form="rect"
          intensity={2.2}
          position={onSide([0, 6, -8], side)}
          scale={[12, 6, 1]}
        />
        <Lightformer
          form="rect"
          intensity={1.2}
          position={onSide([-8, 2, 4], side)}
          scale={[6, 8, 1]}
          color="#cfe0ff"
        />
        <Lightformer
          form="rect"
          intensity={0.9}
          position={onSide([8, -2, 4], side)}
          scale={[6, 8, 1]}
          color="#ffe2cc"
        />
        <Lightformer form="ring" intensity={1.5} position={[0, 10, 0]} scale={4} />
      </Environment>
    </>
  )
}

/**
 * The soft shadow on the ground. Its own camera looks up from the ground, so the camera moving
 * does not change it: it is drawn once, and again when the structures shown change (each
 * re-render of drei's ContactShadows draws `frames` more). Drawn every frame, it cost as much
 * as the model itself under a software renderer.
 */
function GroundShadow() {
  const { display, array, arrayLoad, showSection, side } = useExplorer()
  const drawn = [
    ...COCHLEA_STRUCTURE_IDS.filter((id) => isDrawn(display[id])),
    ...(array && arrayLoad === 'ready' ? [array] : []),
  ].join()
  // The same element while nothing it shows changes: React then skips re-rendering it. A new
  // one, with the same props, re-renders it and so redraws the shadow.
  return useMemo(
    () => (
      <ContactShadows
        frames={1}
        position={[0, -1.6, 0]}
        opacity={0.35}
        scale={24}
        blur={2.6}
        far={8}
        resolution={512}
        color="#05070d"
        // What the shadow was drawn for (handy when inspecting the scene).
        userData={{ drawn, showSection, side }}
      />
    ),
    [drawn, showSection, side],
  )
}

/** Post-processing is a separate chunk: the model shows before the effects have loaded. */
const Effects = lazy(() => import('./Effects'))

/**
 * Whether the browser renders WebGL in software, asked of a throwaway context: the answer
 * decides how the real one is created.
 */
function rendersInSoftware(): boolean {
  const context = document.createElement('canvas').getContext('webgl2')
  if (!context) return false
  const info = context.getExtension('WEBGL_debug_renderer_info')
  const name = String(context.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : context.RENDERER))
  context.getExtension('WEBGL_lose_context')?.loseContext()
  return isSoftwareRenderer(name)
}

/**
 * Draws the scene in place of R3F's default render (a frame callback with a priority takes it
 * over), but only once the GPU has finished the previous frame (framePacer); until then the
 * frame is asked for again. The effect composer draws the frames instead while it is shown.
 */
function PacedFrames() {
  const gl = useThree((s) => s.gl)
  const [pacer] = useState(() => createFramePacer(gl.getContext() as WebGL2RenderingContext))
  useFrame(({ scene, camera, invalidate }) => {
    if (!pacer.ready()) {
      invalidate()
      return
    }
    gl.render(scene, camera)
    pacer.submitted()
  }, 1)
  return null
}

/**
 * Post-processing, unless the user prefers reduced motion, the browser renders in software, or
 * the device cannot keep up with it (then it is dropped for the rest of the session, see
 * frameBudget). A test can force it on (effectsPolicy).
 */
function OptionalEffects({ software }: { software: boolean }) {
  const reducedMotion = usePrefersReducedMotion()
  const get = useThree((s) => s.get)
  const [budget] = useState(createFrameBudget)
  const [overBudget, setOverBudget] = useState(false)
  const [forced] = useState(effectsForced)
  // Whether the frame just rendered had already requested the next one (frameloop="demand"):
  // then the next frame follows without an idle gap, and its interval is the cost of a frame.
  const continued = useRef(false)
  useEffect(
    () =>
      addAfterEffect(() => {
        continued.current = get().internal.frames > 0
      }),
    [get],
  )
  useFrame(() => {
    budget.frame(performance.now(), continued.current)
    if (budget.overBudget && !overBudget) setOverBudget(true)
  })
  if (!effectsEnabled({ reducedMotion, software, overBudget, forced })) return <PacedFrames />
  return (
    <Suspense fallback={null}>
      <Effects />
    </Suspense>
  )
}

/** Mounted beside the model, so it reports once the model has loaded. */
function Ready({ onReady }: Pick<SceneProps, 'onReady'>) {
  useEffect(onReady, [onReady])
  return null
}

export function Viewer({ onReady, layout, insets }: SceneProps) {
  const dispatch = useExplorerDispatch()
  const { side } = useExplorer()
  useArrayLoader()
  // A software rasterizer spends seconds on a frame: no multisampling and no post-processing
  // there, the costliest parts of a frame after the model itself. A deliberate plainer look on
  // such devices, not a stopgap (docs/architecture.md, Rendering).
  const [software] = useState(rendersInSoftware)
  return (
    <Canvas
      shadows
      // Render only when something changes: a static scene must not keep the CPU/GPU busy.
      frameloop="demand"
      dpr={[1, 2]}
      camera={{ fov: 35, near: 0.1, far: 500, position: [13, 11, 15] }}
      // The stencil buffer draws the solid cut faces of the section (SectionCaps).
      gl={{ antialias: !software, preserveDrawingBuffer: false, stencil: true }}
      // Materials clip themselves with the mid-modiolar section plane.
      onCreated={({ gl }) => {
        gl.localClippingEnabled = true
        // The lights and the model stay put while the camera moves, so the shadow map is
        // redrawn only when what casts the shadows changes (CochleaModel), not every frame.
        gl.shadowMap.autoUpdate = false
      }}
      onPointerMissed={() => dispatch({ type: 'select', id: null })}
      data-testid="viewer"
    >
      <Studio />
      <Suspense fallback={null}>
        <CochleaModel key={side} side={side} />
        <StructureLabels />
        {/* Mounted with the model, so that its first frame already holds it. */}
        <GroundShadow />
        <Ready onReady={onReady} />
      </Suspense>
      <CameraRig layout={layout} insets={insets} />
      <OptionalEffects software={software} />
    </Canvas>
  )
}
