import { CameraControls } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect, useEffectEvent, useRef } from 'react'
import { useExplorer } from '../app/explorerStore'
import { manifestStructure } from '../content/manifest'
import { labelAnchor } from '../content/section'
import { CAMERA_VIEWS } from '../content/views'

/** Orbit / pan / zoom with smooth transitions to predefined views. */
export function CameraRig() {
  const controls = useRef<CameraControls>(null)
  const { viewRequest, focusRequest, showSection } = useExplorer()
  const width = useThree((s) => s.size.width)
  // Side panels take a fixed width, so narrow viewports need the camera further away.
  const zoomOut = Math.max(1, 1440 / Math.max(width, 1))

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
      request.nonce > 0,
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
    void c.moveTo(...anchor, true)
    void c.dollyTo(Math.min(22, Math.max(6, span * 1.6)), true)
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
