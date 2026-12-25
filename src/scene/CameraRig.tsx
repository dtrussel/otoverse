import { CameraControls } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect, useEffectEvent, useRef } from 'react'
import { PerspectiveCamera, Spherical, Vector3 } from 'three'
import { useExplorer } from '../app/explorerStore'
import { structureOnSide } from '../content/manifest'
import { labelAnchor } from '../content/section'
import { cameraPose } from '../content/views'
import { focusDistance, focusTarget, viewDistanceScale, viewShift } from './framing'
import { onSide } from '../domain/earSide'
import { cameraTransition } from './motionPolicy'
import type { SceneProps } from './sceneProps'
import { usePrefersReducedMotion } from './usePrefersReducedMotion'

/** Furthest (mm) the camera can go, where a view stands at its own distance. */
const MAX_DISTANCE = 60

/** Orbit / pan / zoom with smooth transitions to predefined views (jumps under reduced motion). */
export function CameraRig({ layout, insets }: Pick<SceneProps, 'layout' | 'insets'>) {
  const controls = useRef<CameraControls>(null)
  const { viewRequest, focusRequest, showSection, side } = useExplorer()
  const { width, height } = useThree((s) => s.size)
  const camera = useThree((s) => s.camera)
  const invalidate = useThree((s) => s.invalidate)
  const reducedMotion = usePrefersReducedMotion()
  // Flight or jump (motionPolicy); an effect event, so a change of preference moves nothing.
  const animate = useEffectEvent(
    (initial: boolean) => cameraTransition({ reducedMotion, initial }) === 'animate',
  )
  const zoomOut = viewDistanceScale({ width, height, layout })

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

  // A resized or rotated window keeps the framing: only the distance follows, not the direction
  // or the target, so the user's own orbit stays. Before the views' effect, which then wins.
  const framedFor = useRef(zoomOut)
  useEffect(() => {
    const ratio = zoomOut / framedFor.current
    framedFor.current = zoomOut
    if (ratio === 1 || !controls.current) return
    // Where a flight under way is heading, not where it is.
    const { radius } = controls.current.getSpherical(new Spherical(), true)
    void controls.current.dollyTo(radius * ratio, false)
    invalidate()
  }, [zoomOut, invalidate])

  // The other ear is the mirror image, so the camera is mirrored with it, at once: the user's own
  // orbit then shows the same part of the model. Before the views' effect, which then wins.
  const shownSide = useRef(side)
  useEffect(() => {
    if (shownSide.current === side || !controls.current) return
    shownSide.current = side
    const c = controls.current
    // Mirroring is its own inverse: 'left' stands for "to the other side" both ways.
    const [px, py, pz] = onSide(c.getPosition(new Vector3(), true).toArray(), 'left')
    const [tx, ty, tz] = onSide(c.getTarget(new Vector3(), true).toArray(), 'left')
    void c.setLookAt(px, py, pz, tx, ty, tz, false)
    invalidate()
  }, [side, invalidate])

  // An effect event reads the latest scale without re-running on resize.
  const goToView = useEffectEvent((request: typeof viewRequest) => {
    const { position, target } = cameraPose(request.view, side)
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

  const focusOn = useEffectEvent((id: string) => {
    const { bounds } = structureOnSide(id, side)
    const { min, max } = bounds
    const span = Math.max(max[0] - min[0], max[1] - min[1], max[2] - min[2])
    const target = focusTarget({ bounds, anchor: labelAnchor(id, showSection, side), layout })
    void controls.current?.moveTo(...target, animate(false))
    void controls.current?.dollyTo(
      focusDistance(span, { width, height, layout, insets }),
      animate(false),
    )
  })

  useEffect(() => {
    if (focusRequest) focusOn(focusRequest.id)
  }, [focusRequest])

  return (
    <CameraControls
      ref={controls}
      makeDefault
      minDistance={1.5}
      // Scaled like the distance itself, so that resizing there and back ends where it began.
      maxDistance={MAX_DISTANCE * zoomOut}
      smoothTime={0.45}
      draggingSmoothTime={0.12}
    />
  )
}
