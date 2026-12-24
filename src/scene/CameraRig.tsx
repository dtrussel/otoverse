import { CameraControls } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect, useEffectEvent, useRef } from 'react'
import { PerspectiveCamera } from 'three'
import { useExplorer } from '../app/explorerStore'
import { manifestStructure } from '../content/manifest'
import { labelAnchor } from '../content/section'
import { CAMERA_VIEWS } from '../content/views'
import { viewDistanceScale, viewShift, type Insets } from './framing'
import { cameraTransition } from './motionPolicy'
import { usePrefersReducedMotion } from './usePrefersReducedMotion'

/** Orbit / pan / zoom with smooth transitions to predefined views (jumps under reduced motion). */
export function CameraRig({ insets }: { insets: Insets | null }) {
  const controls = useRef<CameraControls>(null)
  const { viewRequest, focusRequest, showSection } = useExplorer()
  const { width, height } = useThree((s) => s.size)
  const camera = useThree((s) => s.camera)
  const invalidate = useThree((s) => s.invalidate)
  const reducedMotion = usePrefersReducedMotion()
  // Flight or jump (motionPolicy); an effect event, so a change of preference moves nothing.
  const animate = useEffectEvent(
    (initial: boolean) => cameraTransition({ reducedMotion, initial }) === 'animate',
  )
  const zoomOut = viewDistanceScale({ width, height })

  // Shifts the picture rather than the camera: orbiting still turns around the target, and the
  // views keep their meaning.
  const shift = viewShift(insets)
  useEffect(() => {
    if (!(camera instanceof PerspectiveCamera)) return
    if (shift === 0) {
      if (!camera.view) return
      camera.clearViewOffset()
    } else camera.setViewOffset(width, height, 0, shift, width, height)
    invalidate()
  }, [camera, width, height, shift, invalidate])

  // An effect event reads the latest width without re-running on resize,
  // so resizing the window never discards the user's own orbit.
  const goToView = useEffectEvent((request: typeof viewRequest) => {
    const { position, target } = CAMERA_VIEWS[request.view]
    const [px, py, pz] = position
    const [tx, ty, tz] = target
    const k = zoomOut
    void controls.current?.setLookAt(
      tx + (px - tx) * k,
      ty + (py - ty) * k,
      tz + (pz - tz) * k,
      tx,
      ty,
      tz,
      animate(request.nonce === 0),
    )
  })

  useEffect(() => goToView(viewRequest), [viewRequest])

  const anchorOf = useEffectEvent((id: string) => labelAnchor(id, showSection))

  useEffect(() => {
    if (!focusRequest || !controls.current) return
    const { min, max } = manifestStructure(focusRequest.id).bounds
    const c = controls.current
    const span = Math.max(max[0] - min[0], max[1] - min[1], max[2] - min[2])
    const anchor = anchorOf(focusRequest.id)
    void c.moveTo(...anchor, animate(false))
    void c.dollyTo(Math.min(22, Math.max(6, span * 1.6)), animate(false))
  }, [focusRequest])

  return (
    <CameraControls
      ref={controls}
      makeDefault
      minDistance={1.5}
      maxDistance={60}
      smoothTime={0.45}
      draggingSmoothTime={0.12}
    />
  )
}
