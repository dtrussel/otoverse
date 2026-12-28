import { Html } from '@react-three/drei'
import { useThree } from '@react-three/fiber'
import { useEffect } from 'react'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { partContent, type PartId } from '../content/arrays'
import { COCHLEA_STRUCTURE_IDS } from '../content/cochleaStructures'
import { labelAnchor } from '../content/section'
import { CLOSE_UP_VIEWS } from '../domain/views'
import { displayOf, isEmphasised, isLabelled } from './structureStyle'

/** A label on every structure shown, and on the electrode array. */
export function StructureLabels() {
  const { display, selected, hovered, showLabels, showSection, side, viewRequest } = useExplorer()
  const { array, arrayLoad, contact } = useExplorer()
  // The selected contact's tag stands in for the label of its array, which it would run into.
  const shownArray = arrayLoad === 'ready' && contact === null ? array : null
  const dispatch = useExplorerDispatch()
  const invalidate = useThree((s) => s.invalidate)
  // drei's Html mounts into `events.connected` once it exists; a label mounted before that
  // moves to it with an empty root and stays blank (seen on fast loads), so wait for it.
  const connected = useThree((s) => s.events.connected != null)
  // Html labels are positioned during a frame; render one after they change.
  useEffect(
    () => invalidate(),
    [display, shownArray, showLabels, showSection, side, viewRequest, invalidate],
  )
  if (!showLabels || !connected) return null
  const ids: PartId[] = shownArray
    ? [...COCHLEA_STRUCTURE_IDS, shownArray]
    : [...COCHLEA_STRUCTURE_IDS]
  const closeUp = CLOSE_UP_VIEWS.has(viewRequest.view)

  return (
    <>
      {ids
        .filter((id) =>
          isLabelled(id, { visible: displayOf(display, id).visible, closeUp, selected, hovered }),
        )
        .map((id) => {
          const { name, color } = partContent(id)
          const active = isEmphasised(id, { selected, hovered })
          const dimmed = selected !== null && !active
          return (
            <Html
              key={id}
              position={labelAnchor(id, showSection, side)}
              zIndexRange={[20, 0]}
              // Its box lies a few pixels beside the button and would catch clicks on the model.
              style={{ pointerEvents: 'none' }}
            >
              <button
                type="button"
                onClick={(e) => {
                  // Keep the click from reaching the canvas, which would deselect.
                  e.stopPropagation()
                  dispatch({ type: 'select', id })
                }}
                onPointerEnter={() => dispatch({ type: 'hover', id })}
                onPointerLeave={() => dispatch({ type: 'hover', id: null })}
                aria-label={`Select ${name}`}
                className="group pointer-events-auto flex -translate-x-[5px] -translate-y-[5px] items-center gap-1.5 text-left whitespace-nowrap"
              >
                {/* Labels other than the selected one recede by their dot and a dimmer text, never
                  by fading the plate: its text keeps 4.5:1 over any scene (docs/architecture.md). */}
                <span
                  className={`size-2.5 shrink-0 rounded-full ring-2 ring-white/80 transition-opacity ${
                    dimmed ? 'opacity-45' : 'opacity-100'
                  }`}
                  style={{ background: color }}
                />
                <span
                  className={`rounded-full px-2 py-0.5 text-[11px] font-medium tracking-wide shadow-sm backdrop-blur-md transition-colors ${
                    active
                      ? 'bg-white text-ink-950'
                      : `bg-ink-950/80 group-hover:bg-ink-950/90 ${dimmed ? 'text-ink-300' : 'text-white/90'}`
                  }`}
                >
                  {name.replace(/ \(.*\)$/, '')}
                </span>
              </button>
            </Html>
          )
        })}
    </>
  )
}
