import { ContactShadows, Environment, Lightformer } from '@react-three/drei'
import { Canvas } from '@react-three/fiber'
import { Suspense } from 'react'
import { useExplorerDispatch } from '../app/explorerStore'
import { CameraRig } from './CameraRig'
import { CochleaModel } from './CochleaModel'
import { StructureLabels } from './StructureLabels'

/** Procedural studio lighting: no HDR download, works offline. */
function Studio() {
  return (
    <>
      <ambientLight intensity={0.25} />
      <directionalLight
        position={[8, 16, 10]}
        intensity={1.6}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-camera-left={-8}
        shadow-camera-right={8}
        shadow-camera-top={8}
        shadow-camera-bottom={-8}
      />
      <Environment resolution={256} frames={1}>
        <Lightformer form="rect" intensity={2.2} position={[0, 6, -8]} scale={[12, 6, 1]} />
        <Lightformer
          form="rect"
          intensity={1.2}
          position={[-8, 2, 4]}
          scale={[6, 8, 1]}
          color="#cfe0ff"
        />
        <Lightformer
          form="rect"
          intensity={0.9}
          position={[8, -2, 4]}
          scale={[6, 8, 1]}
          color="#ffe2cc"
        />
        <Lightformer form="ring" intensity={1.5} position={[0, 10, 0]} scale={4} />
      </Environment>
    </>
  )
}

export function Viewer() {
  const dispatch = useExplorerDispatch()
  return (
    <Canvas
      shadows
      // Render only when something changes: a static scene must not keep the CPU/GPU busy.
      frameloop="demand"
      dpr={[1, 2]}
      camera={{ fov: 35, near: 0.1, far: 500, position: [13, 11, 15] }}
      // The stencil buffer draws the solid cut faces of the section (SectionCaps).
      gl={{ antialias: true, preserveDrawingBuffer: false, stencil: true }}
      // Materials clip themselves with the mid-modiolar section plane.
      onCreated={({ gl }) => {
        gl.localClippingEnabled = true
      }}
      onPointerMissed={() => dispatch({ type: 'select', id: null })}
      aria-label="Interactive 3D model of the cochlea"
      data-testid="viewer"
    >
      <Studio />
      <Suspense fallback={null}>
        <CochleaModel />
        <StructureLabels />
      </Suspense>
      <ContactShadows
        position={[0, -1.6, 0]}
        opacity={0.35}
        scale={24}
        blur={2.6}
        far={8}
        resolution={512}
        color="#05070d"
      />
      <CameraRig />
    </Canvas>
  )
}
